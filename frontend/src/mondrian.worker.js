/**
 * mondrian.worker.js — Mondrian digital voice receiver (Mondrian Lite weights) off the main thread.
 *
 * Mondrian is by Pieter Ibelings (N4IP), MIT licence:
 * https://github.com/ibelinp/mondrian-vocoder. Its plain C receiver is compiled
 * to WebAssembly in jsdsp/mondrian_wasm. It gets the USB audio as the server
 * demodulates it, taken before the listening aids (NR/NB/NS/AN) like the other
 * decoders, resampled here continuously to 8000 Hz, and returns 16 kHz speech.
 * The level of the input does not matter to it.
 *
 * Main → worker (field `t`):
 *   { t: 'init',  sampleRate }
 *   { t: 'pcm',   pcm: Float32Array, sampleRate, at }   (buffer transferred;
 *                 at = Date.now() when it arrived: blocks older than LATE_MS are skipped)
 *   { t: 'reset' }                                   after a retune
 *   { t: 'destroy' }
 *
 * Worker → main (field `type`):
 *   { type: 'loading' }                weights being fetched (3.2 MB, once)
 *   { type: 'ready' }
 *   { type: 'speech', pcm }            16 kHz speech (buffer transferred)
 *   { type: 'status', sync, snr, offset, callsign, grid }   on change, and ~2/s while synced
 *   { type: 'error', message }
 */

import createMondrianModule from './modules/mondrian.mjs';

const WASM_URL = '/decoders/mondrian.wasm';
const WEIGHTS_URL = '/decoders/mondrian_lite.bin';
const OUT_RATE = 8000;

let M = null;
let loading = null;
let inPtr = 0, outPtr = 0, chunk = 0;
let lastKey = '';
let lastSent = 0;

// The search for a signal costs far more than following one: on band noise
// about half of real time, on a wide signal (Mondrian, SSB voice) more than
// all of it, in WebAssembly more still. Messages wait in line meanwhile, so
// without a limit the decoder fell seconds behind and a NORA over that came
// next was locked late (2026-12-29: 6.5 s after a Mondrian over). A block
// that waited longer than this is skipped: the decoder always works on the
// present audio. Once locked it runs at about a tenth of real time, so
// nothing of an over it follows is skipped.
const LATE_MS = 1000;

// ── Continuous resampler, any rate → 8000 Hz ────────────────────────────────
// Windowed-sinc, 64 phases, cut-off 3.6 kHz (the signal ends at 2.65 kHz). The
// fractional position carries over between blocks, so the stream has no gaps
// or jumps: Mondrian follows the signal across block edges.
const TAPS = 32, PHASES = 64;
let rsRate = 0, rsStep = 1, rsPos = 0, rsHist = new Float32Array(0), rsTable = null;

function rsSetup(rate) {
  rsRate = rate;
  rsStep = rate / OUT_RATE;
  rsPos = 0;
  rsHist = new Float32Array(TAPS);
  const fc = Math.min(0.45 * OUT_RATE, 3600) / rate;   // cycles per input sample
  rsTable = new Float32Array(PHASES * TAPS);
  for (let p = 0; p < PHASES; p++) {
    let sum = 0;
    for (let k = 0; k < TAPS; k++) {
      const d = k - (TAPS / 2 - 1) - p / PHASES;
      const x = 2 * fc * d;
      const sinc = x === 0 ? 1 : Math.sin(Math.PI * x) / (Math.PI * x);
      const w = 0.42 + 0.5 * Math.cos(2 * Math.PI * d / TAPS) + 0.08 * Math.cos(4 * Math.PI * d / TAPS);
      const v = sinc * w;
      rsTable[p * TAPS + k] = v;
      sum += v;
    }
    for (let k = 0; k < TAPS; k++) rsTable[p * TAPS + k] /= sum;
  }
}

function resample(x, rate) {
  if (rate !== rsRate) rsSetup(rate);
  const buf = new Float32Array(rsHist.length + x.length);
  buf.set(rsHist); buf.set(x, rsHist.length);
  const maxOut = Math.ceil((buf.length - TAPS) / rsStep) + 2;
  const out = new Float32Array(Math.max(0, maxOut));
  let n = 0, pos = rsPos;
  while (pos + TAPS <= buf.length) {
    const i = Math.floor(pos);
    const p = Math.min(PHASES - 1, Math.round((pos - i) * PHASES));
    let s = 0;
    const t = p * TAPS;
    for (let k = 0; k < TAPS; k++) s += buf[i + k] * rsTable[t + k];
    out[n++] = s;
    pos += rsStep;
  }
  const keep = Math.floor(pos);
  rsHist = buf.slice(keep);
  rsPos = pos - keep;
  return out.subarray(0, n);
}

// ── Weights, kept in IndexedDB ──────────────────────────────────────────────
// The station's web server sends no validator (Cache-Control: no-cache, no
// ETag), so the browser would fetch the 6.9 MB again at every start. IndexedDB
// works on plain http too (the Cache API needs https). The key names the
// upstream version: new weights get a new key, and the old entry is dropped.
const IDB_NAME = 'phantomsdr-mondrian';
const WEIGHTS_KEY = 'mondrian_lite.bin@e99a173:3180484';

function idb() {
  return new Promise((resolve, reject) => {
    const rq = indexedDB.open(IDB_NAME, 1);
    rq.onupgradeneeded = () => rq.result.createObjectStore('files');
    rq.onsuccess = () => resolve(rq.result);
    rq.onerror = () => reject(rq.error);
  });
}

async function cachedWeights(get) {
  let db = null;
  try {
    db = await idb();
    const hit = await new Promise((resolve) => {
      const rq = db.transaction('files').objectStore('files').get(WEIGHTS_KEY);
      rq.onsuccess = () => resolve(rq.result || null);
      rq.onerror = () => resolve(null);
    });
    if (hit && hit.byteLength === 6948912) return hit;
  } catch (_) { db = null; }
  const buf = await get(WEIGHTS_URL);
  if (db) {
    try {
      const tx = db.transaction('files', 'readwrite');
      const st = tx.objectStore('files');
      st.clear();
      st.put(buf, WEIGHTS_KEY);
    } catch (_) {}
  }
  return buf;
}

// ── Engine ──────────────────────────────────────────────────────────────────
async function load() {
  if (M) return M;
  if (loading) return loading;
  postMessage({ type: 'loading' });
  loading = (async () => {
    const get = (url) => fetch(url).then((r) => {
      if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
      return r.arrayBuffer();
    });
    const [wasm, weights] = await Promise.all([get(WASM_URL), cachedWeights(get)]);
    const mod = await createMondrianModule({
      wasmBinary: new Uint8Array(wasm),
      print: () => {},
      printErr: () => {},
    });
    mod.FS.writeFile('/mond.bin', new Uint8Array(weights));
    const path = mod._malloc(16);
    mod.stringToUTF8('/mond.bin', path, 16);
    const ok = mod._mw_open(path);
    mod._free(path);
    try { mod.FS.unlink('/mond.bin'); } catch (_) {}   // the weights are in memory now
    if (!ok) throw new Error('Mondrian weights refused');
    chunk = mod._mw_chunk();
    inPtr = mod._mw_in_ptr();
    outPtr = mod._mw_out_ptr();
    M = mod;
    postMessage({ type: 'ready' });
    return M;
  })().catch((e) => {
    loading = null;
    postMessage({ type: 'error', message: String((e && e.message) || e) });
    throw e;
  });
  return loading;
}

function sendStatus(force) {
  const sync = M._mw_sync() ? 1 : 0;
  const snr = Math.round(M._mw_snr() * 10) / 10;
  const offset = Math.round(M._mw_offset());
  const callsign = M.UTF8ToString(M._mw_callsign());
  const grid = M.UTF8ToString(M._mw_grid());
  const key = `${sync}|${callsign}|${grid}`;
  const now = Date.now();
  if (!force && key === lastKey && !(sync && now - lastSent > 500)) return;
  lastKey = key;
  lastSent = now;
  postMessage({ type: 'status', sync: !!sync, snr: sync ? snr : null, offset: sync ? offset : null, callsign, grid });
}

function feed(pcm, rate) {
  if (!M) return;
  const x = resample(pcm, rate || 12000);
  const parts = [];
  let total = 0;
  for (let i = 0; i < x.length; i += chunk) {
    const n = Math.min(chunk, x.length - i);
    M.HEAPF32.set(x.subarray(i, i + n), inPtr >> 2);
    const k = M._mw_rx(n);
    if (k > 0) {
      parts.push(M.HEAPF32.slice(outPtr >> 2, (outPtr >> 2) + k));
      total += k;
    }
    // The callsign can arrive at the end of an over, then sync drops: read
    // the status after every call so it is not missed.
    sendStatus(false);
  }
  if (total) {
    const y = new Float32Array(total);
    let o = 0;
    for (const p of parts) { y.set(p, o); o += p.length; }
    postMessage({ type: 'speech', pcm: y }, [y.buffer]);
  }
}

self.onmessage = async ({ data }) => {
  const m = data || {};
  try {
    if (m.t === 'init') {
      if (m.sampleRate) rsSetup(m.sampleRate);
      await load();
    } else if (m.t === 'pcm') {
      if (!M) { load().catch(() => {}); return; }
      if (m.at && Date.now() - m.at > LATE_MS) return;
      feed(m.pcm, m.sampleRate);
    } else if (m.t === 'reset') {
      if (M) { M._mw_reset(); sendStatus(true); }
      rsRate = 0;
    } else if (m.t === 'destroy') {
      M = null;
      self.close();
    }
  } catch (e) {
    postMessage({ type: 'error', message: String((e && e.message) || e) });
  }
};
