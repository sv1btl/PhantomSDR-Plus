/**
 * mondrianWorkerProxy.js — front for the Mondrian receiver in mondrian.worker.js.
 * Same idea as hfdlWorkerProxy.js: the worker (and its 3.2 MB of weights)
 * is only loaded when the listener starts Mondrian, and every PCM block is
 * copied before it is transferred.
 */

export class MondrianWorkerProxy {
  constructor(options = {}) {
    this._sampleRateFn = typeof options.sampleRate === 'function'
      ? options.sampleRate
      : (() => options.sampleRate || 12000);
    this._callback = typeof options.callback === 'function' ? options.callback : null;
    this._enabled = false;
    this._worker = null;
  }

  _ensureWorker() {
    if (this._worker) return;
    try {
      this._worker = new Worker(new URL('./mondrian.worker.js', import.meta.url), { type: 'module' });
    } catch (e) {
      console.error('[MONDRIAN] Worker unavailable:', e);
      if (this._callback) this._callback({ type: 'error', message: String(e && e.message || e) });
      return;
    }
    this._worker.onmessage = ({ data }) => {
      if (this._enabled && typeof this._callback === 'function') this._callback(data);
    };
    this._worker.onerror = (e) => {
      console.error('[MONDRIAN] Worker error:', e);
      if (this._callback) this._callback({ type: 'error', message: e.message || 'worker error' });
    };
    this._post({ t: 'init', sampleRate: this._sampleRateFn() || 12000 });
  }

  _post(msg, transfer) {
    if (!this._worker) return;
    try { this._worker.postMessage(msg, transfer || []); }
    catch (e) { console.error('[MONDRIAN] postMessage failed:', e); }
  }

  setEnabled(enabled) {
    this._enabled = !!enabled;
    if (this._enabled) {
      this._ensureWorker();
      this.reset();
    } else {
      // About 30 MB while it runs: give it back when Mondrian is switched off.
      // Starting again takes about a second (the weights come from the cache).
      this.destroy();
    }
  }

  reset() {
    this._post({ t: 'reset' });
  }

  feedPCM(pcm) {
    if (!this._enabled || !pcm || pcm.length === 0) return;
    this._ensureWorker();
    const copy = new Float32Array(pcm);
    // `at`: when the block arrived, so a worker that fell behind can skip old audio.
    this._post({ t: 'pcm', pcm: copy, sampleRate: this._sampleRateFn() || 12000, at: Date.now() }, [copy.buffer]);
  }

  destroy() {
    if (this._worker) {
      this._post({ t: 'destroy' });
      try { this._worker.terminate(); } catch (_) {}
      this._worker = null;
    }
  }
}
