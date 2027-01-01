// dvAuto.js — AUTO digital voice: which decoder to run, from the station lists.
//
// Layer 1 of digital voice recognition: nothing is measured here. The NORA
// map (hamdv.rfcake.com, relayed by the station's proxy as /nora-map.json —
// NORA V2, Mondrian, PACE V1 and RADE stations) and, where the page offers
// it, FreeDV Reporter say which mode the stations near the dial use. The
// station reported nearest to the dial, transmitting now or lately, wins.
//
// pickDvMode(dialHz, stations, nowMs) is pure (tested offline); createDvAuto()
// polls the map and calls onPick(result) whenever the answer changes.

// Within this distance of the dial a station counts as "here". The decoders
// themselves lock up to 50 Hz (PACE) … 200 Hz (Mondrian) off tune; 300 Hz
// also catches a station whose report is rounded to the kHz.
export const AUTO_WINDOW_HZ = 300;
const RECENT_MS = 15 * 60 * 1000;     // a transmission (or a map row) this recent still counts
const POLL_MS = 10000;                // the proxy refreshes the map every 10 s

// Map/Reporter mode names → this page's decoder key. LSB only for RADE V1.
export function decoderFor(mode, sideband = "") {
  const m = String(mode || "").toUpperCase().replace(/[\s_-]/g, "");
  if (m === "PACEV1") return "pace";
  if (m === "NORAV2") return "nora2";
  if (/^MONDRIAN/.test(m)) return "mondrian";
  if (m === "RADEV2") return "rade2";
  if (m === "RADEV1" || m === "RADE") return String(sideband).toUpperCase() === "LSB" ? "radel" : "radeu";
  return "";
}

export const DECODER_NAMES = {
  pace: "PACE V1", nora2: "NORA V2", mondrian: "Mondrian", rade2: "RADE V2",
  radeu: "RADE V1", radel: "RADE V1 LSB",
};

// stations: [{ call, freq (Hz), mode, sb, tx, lastTx (ms), act (ms), rxo,
//              rx: { mode, at }, src }] — the NORA map's own shape; the
// Reporter's rows are converted to it by fromReporter().
// Returns { key, name, call, freq, offsetHz, how, src, unsupported } or null.
export function pickDvMode(dialHz, stations, nowMs, ownCall = "") {
  if (!Number.isFinite(dialHz) || dialHz <= 0 || !Array.isArray(stations)) return null;
  let best = null;
  let bestRank = null;
  for (const s of stations) {
    if (!s || !Number.isFinite(s.freq)) continue;
    const off = s.freq - dialHz;
    if (Math.abs(off) > AUTO_WINDOW_HZ) continue;
    // This receiver's own receive-only row only repeats what we decode.
    if (ownCall && s.call === ownCall && s.rxo) continue;
    // The map keeps a station's row for hours after it went quiet: a row
    // not updated for RECENT_MS tells nothing about the frequency now.
    // (FreeDV Reporter rows carry no act: they are live connections.)
    if (s.act && nowMs - s.act > RECENT_MS) continue;
    const recentTx = s.lastTx && nowMs - s.lastTx < RECENT_MS;
    const rxRecent = s.rx && s.rx.mode && (!s.rx.at || nowMs - s.rx.at < RECENT_MS);
    // What the row tells about the mode on this frequency, strongest first:
    // the station transmitting now, lately, a station's radio set to it,
    // or what a listener there decodes.
    let mode = "", how = "", tier = 0, when = 0;
    if (s.tx && s.mode) { mode = s.mode; how = "transmitting"; tier = 4; }
    else if (recentTx && s.mode) { mode = s.mode; how = "transmitted lately"; tier = 3; when = s.lastTx; }
    // Among radios set to a mode, the row updated last: after the stations
    // change mode, the old row of the one that has not spoken yet is older.
    else if (!s.rxo && s.mode) { mode = s.mode; how = "radio set to it"; tier = 2; when = s.act || s.upd || 0; }
    else if (rxRecent) { mode = s.rx.mode; how = "decoded there"; tier = 1; when = s.rx.at || 0; }
    if (!mode) continue;
    // Compared in order: the kind of evidence, then the most recent
    // transmission (or decode) — after a handover the station that spoke
    // last wins — and only then the one nearest the dial.
    const rank = [tier, when, -Math.abs(off)];
    if (!bestRank || rank[0] > bestRank[0] || (rank[0] === bestRank[0] &&
        (rank[1] > bestRank[1] || (rank[1] === bestRank[1] && rank[2] > bestRank[2])))) {
      bestRank = rank;
      const key = decoderFor(mode, s.sb);
      best = {
        key, name: key ? DECODER_NAMES[key] : String(mode), call: s.call || "",
        freq: s.freq, offsetHz: Math.round(off), how, src: s.src || "NORA map",
        unsupported: !key,
      };
    }
  }
  return best;
}

// FreeDV Reporter rows (lib/freedv-reporter.js) → the map's shape.
export function fromReporter(list) {
  return (list || []).map((st) => ({
    call: st.callsign || "", freq: Number(st.freq), sb: st.sideband || "",
    mode: st.txMode && st.txMode !== "--" && st.txMode !== "N/A" ? st.txMode : "",
    tx: st.status === "Transmitting", lastTx: st.lastTx || 0, rxo: !!st.rxOnly,
    rx: st.rxMode ? { mode: st.rxMode, at: st.lastUpdate || 0 } : null,
    upd: st.lastUpdate || 0,
    src: "FreeDV Reporter",
  }));
}

// Polls /nora-map.json while started. extra() may add more rows (Reporter).
// onSame(res) is called on every check that finds the same station again.
export function createDvAuto({ getDialHz, onPick, onSame = () => {}, extra = () => [], ownCall = "" }) {
  let timer = null;
  let map = [];
  let skew = 0;
  let last = "";
  async function load() {
    try {
      const r = await fetch("/nora-map.json", { cache: "no-store" });
      if (r.ok) {
        const d = await r.json();
        if (d && d.ok) {
          if (Number.isFinite(d.now)) skew = d.now - Date.now();
          map = (d.stations || []).filter((s) => s && s.call);
        }
      }
    } catch (e) { /* keep the last list; FreeDV Reporter may still answer */ }
    check();
  }
  function check() {
    if (!timer) return;
    const res = pickDvMode(getDialHz(), map.concat(extra() || []), Date.now() + skew, ownCall);
    const sig = res ? `${res.key}|${res.name}|${res.call}` : "";
    if (sig === last) { if (res) onSame(res); return; }
    last = sig;
    onPick(res);
  }
  return {
    start() { if (timer) return; timer = setInterval(load, POLL_MS); last = "-"; load(); },
    stop() { clearInterval(timer); timer = null; last = ""; },
    check,                              // call after a retune or a Reporter update
    get running() { return !!timer; },
  };
}
