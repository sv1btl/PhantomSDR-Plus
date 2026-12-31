<script>
  // NORA Map list — the stations of hamdv.rfcake.com, the live map of
  // digital voice by NORA V2's author (N4IP). The map does not let other
  // sites read it from a browser, so the station's proxy relays its list
  // (/nora-map.json, one fetch every 10 s for all listeners). Same look and
  // behaviour as the FreeDV Reporter list (FreeDVReporter.svelte).
  import { onMount, onDestroy } from "svelte";
  import { siteCallsign } from "../siteInfo.js";

  // dialHz: where the receiver is tuned; only the stations on that amateur
  // band are listed (all of them outside the bands). onTune(hz, station).
  export let dialHz = 0;
  export let onTune = null;

  const ONFREQ_HZ = 150;   // NORA V2 finds a signal up to 150 Hz off tune (Mondrian 200, PACE 50)
  const POLL_MS = 10000;

  let stations = [];
  let ok = null;          // null = first load, true = live, false = no list
  let note = "";
  let showRade = true;   // "RADE too" starts ticked
  let timer = null;
  let skew = 0;           // map clock - our clock, ms

  async function load() {
    try {
      const r = await fetch("/nora-map.json", { cache: "no-store" });
      if (!r.ok) throw new Error(r.status === 404 ? "not offered by this station" : "HTTP " + r.status);
      const d = await r.json();
      if (!d.ok) throw new Error(d.msg || "map unreachable");
      if (Number.isFinite(d.now)) skew = d.now - Date.now();
      stations = (d.stations || []).filter((s) => s && s.call);
      ok = true;
      note = "";
    } catch (e) {
      ok = false;
      note = String((e && e.message) || e);
    }
  }
  onMount(() => { load(); timer = setInterval(load, POLL_MS); });
  onDestroy(() => clearInterval(timer));

  // NORA, Mondrian and PACE are the modes this page decodes; the rest (RADE, …)
  // come with "RADE too".
  const OWN = /^(NORA|MONDRIAN|PACE)/;
  function isNora(s) { return OWN.test(s.mode || "") || OWN.test((s.rx && s.rx.mode) || ""); }
  function modeName(m) {
    m = String(m || "");
    if (m === "NORAV2") return "NORA V2";
    if (m === "NORAV1" || m === "NORA") return "NORA V1";
    if (/^MONDRIAN/.test(m)) return "Mondrian";
    if (m === "PACEV1") return "PACE V1";
    if (/^ESCHER/.test(m)) return "Escher";
    if (m === "RADEV2") return "RADE V2";
    if (m === "RADEV1") return "RADE V1";
    return m;
  }
  // This receiver's own rows (reported receive only as siteCallsign by
  // PhantomSDR-Plus); the software check keeps the sysop's own radio unmarked.
  function isThisRx(s) {
    return !!siteCallsign && s.call === siteCallsign && s.rxo &&
      /^PhantomSDR-Plus\b/.test(s.ver || "");
  }
  function rank(s) { return isThisRx(s) ? 0 : s.tx ? 1 : 2; }

  $: dialBand = band(dialHz);
  $: shown = stations
    .filter((s) => (showRade || isNora(s)) && (!dialBand || band(s.freq) === dialBand))
    .sort((a, b) => rank(a) - rank(b) || (b.act || 0) - (a.act || 0));
  $: count = shown.length;
  $: noraTotal = stations.filter(isNora).length;

  function tune(ev, s) {
    if (ev.button !== 0 || !s.freq || !onTune) return;
    ev.preventDefault();
    onTune(s.freq, s);
  }
  function tuneKey(ev, s) {
    if (ev.detail !== 0 || !s.freq || !onTune) return;
    onTune(s.freq, s);
  }
  function freqMHz(hz) { return hz == null ? "--" : (hz / 1e6).toFixed(4); }
  function band(hz) {
    if (hz == null) return "";
    const m = hz / 1e6;
    if (m >= 1.8 && m <= 2.0) return "160m";
    if (m >= 3.5 && m <= 4.0) return "80m";
    if (m >= 5.25 && m <= 5.45) return "60m";
    if (m >= 7.0 && m <= 7.3) return "40m";
    if (m >= 10.1 && m <= 10.15) return "30m";
    if (m >= 14.0 && m <= 14.35) return "20m";
    if (m >= 18.068 && m <= 18.168) return "17m";
    if (m >= 21.0 && m <= 21.45) return "15m";
    if (m >= 24.89 && m <= 24.99) return "12m";
    if (m >= 28.0 && m <= 29.7) return "10m";
    if (m >= 50.0 && m <= 54.0) return "6m";
    return "";
  }
  function hhmmss(ms) {
    if (!ms) return "--";
    const d = new Date(ms);
    const p = (n) => String(n).padStart(2, "0");
    return `${p(d.getUTCHours())}:${p(d.getUTCMinutes())}:${p(d.getUTCSeconds())}Z`;
  }
  function dash(s) { return s ? s : "--"; }
  const SR = "position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap;";
</script>

<div class="nm-reporter">
  <div class="nm-head">
    <span class="nm-dot" class:on={ok === true}></span>
    <span>{ok === true ? "Live" : ok === false ? "Not available" : "Loading…"}</span>
    <span class="nm-band">— {dialBand || "all bands"}</span>
    <label class="nm-rade" title="Also list the RADE stations the map shows">
      <input type="checkbox" bind:checked={showRade} /> RADE too
    </label>
    <span class="nm-count">{count} station{count === 1 ? "" : "s"}{ok ? ` · NORA, Mondrian and PACE on the map: ${noraTotal}` : ""}</span>
  </div>

  <div class="nm-scroll">
    <table class="nm-table" aria-label="NORA Map stations">
      <thead>
        <tr>
          <th scope="col">Callsign</th>
          <th scope="col">Locator</th>
          <th scope="col">Freq</th>
          <th scope="col">Status</th>
          <th scope="col">Mode</th>
          <th scope="col">Message</th>
          <th scope="col">Last TX</th>
          <th scope="col">RX Callsign</th>
          <th scope="col">SNR</th>
          <th scope="col">Updated</th>
        </tr>
      </thead>
      <tbody>
        {#each shown as s (s.call + "|" + s.freq + "|" + s.ver)}
          <tr class:tx={s.tx} class:me={isThisRx(s)}>
            <td class="call">{s.call}{#if isThisRx(s)}<span class="me-tag"
                  title="This receiver, listed on the NORA map while listeners run the NORA V2, Mondrian or PACE V1 decoder"
                  ><span aria-hidden="true">this receiver</span><span style={SR}>, this receiver</span></span>{/if}</td>
            <td class="mono">{dash(s.grid)}</td>
            <td class="mono">
              {#if s.freq}
                <button type="button" class="qsy"
                  title="Tune to {freqMHz(s.freq)} MHz"
                  aria-label="Tune to {freqMHz(s.freq)} megahertz, {s.call}, {modeName(s.mode) || 'mode unknown'}"
                  on:mousedown={(ev) => tune(ev, s)}
                  on:click={(ev) => tuneKey(ev, s)}
                  >{freqMHz(s.freq)}<span class="unit"> MHz</span></button
                >{#if s.sb}<span class="sb" title="The station's radio is on {s.sb}">{s.sb}</span>{/if}{#if Math.abs(s.freq - dialHz) <= ONFREQ_HZ}<span
                    class="onfreq" title="Tuned here"><span aria-hidden="true"> ●</span><span style={SR}>, tuned here</span></span>{/if}
              {:else}--{/if}
              {#if !dialBand && band(s.freq)}<span class="band">{band(s.freq)}</span>{/if}
            </td>
            <td><span class="status" class:s-tx={s.tx} class:s-ro={s.rxo && !s.tx}>{s.tx ? "Transmitting" : s.rxo ? "Receive Only" : "Listening"}</span></td>
            <td class:nora={OWN.test(s.mode || "")}>{dash(modeName(s.mode))}</td>
            <td class="msg" title={s.msg}>{dash(s.msg)}</td>
            <td class="mono">{hhmmss(s.lastTx)}</td>
            <td class="call rx">{dash(s.rx && s.rx.call)}</td>
            <td class="mono">{s.rx && s.rx.snr != null ? Number(s.rx.snr).toFixed(0) : "--"}</td>
            <td class="mono upd">{hhmmss(s.act)}</td>
          </tr>
        {:else}
          <tr>
            <td colspan="10" class="empty">{ok === false
                ? `The NORA map list is not available (${note}).`
                : ok === null
                  ? "Loading the NORA map…"
                  : `No ${showRade ? "NORA, Mondrian, PACE or RADE" : "NORA, Mondrian or PACE"} stations${dialBand ? " on " + dialBand : ""} right now.`}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
</div>

<style>
  .nm-reporter {
    /* Fixed-size box that fills the column width. Its children are taken
       out of flow (absolute) so the wide table contributes ZERO intrinsic
       width — the containing column can never be forced wider by it; the
       table scrolls horizontally inside .nm-scroll instead. */
    position: relative;
    width: 100%;
    max-width: 100%;
    min-width: 0;
    height: 424px;
    box-sizing: border-box;
    background: #1f2937;
    border: 1px solid #4b5563;
    border-radius: 0.5rem;
    overflow: hidden;
    font-size: 11px;
    color: #d1d5db;
  }
  .nm-head {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 24px;
    box-sizing: border-box;
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 8px;
    background: #111827;
    border-bottom: 1px solid #374151;
    font-size: 11px;
    white-space: nowrap;
  }
  .nm-band {
    color: #93c5fd;
  }
  .qsy {
    padding: 0;
    border: 0;
    background: none;
    color: #93c5fd;
    font: inherit;
    cursor: pointer;
    text-decoration: underline dotted;
    text-underline-offset: 2px;
  }
  .qsy:hover {
    color: #bfdbfe;
    text-decoration-style: solid;
  }
  .onfreq {
    color: #34d399;
  }
  .nm-rade {
    display: inline-flex;
    align-items: center;
    gap: 3px;
    color: #9ca3af;
    cursor: pointer;
  }
  .nm-rade input {
    margin: 0;
  }
  td.nora {
    color: #fbbf24;
    font-weight: 600;
  }
  .nm-count {
    margin-left: auto;
    color: #9ca3af;
  }
  .nm-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #6b7280;
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.5);
  }
  .nm-dot.on {
    background: #22c55e;
  }
  .nm-scroll {
    position: absolute;
    top: 24px;
    left: 0;
    right: 0;
    bottom: 0;
    overflow: auto;
  }
  /* The list stays dark in the light theme too: its scroll bars stay light
     on dark (the light theme's dark-grey ones could not be seen). */
  :global(html[data-theme="light"]) .nm-scroll {
    scrollbar-color: rgba(255, 255, 255, 0.4) rgba(255, 255, 255, 0.08);
  }
  :global(html[data-theme="light"]) .nm-scroll::-webkit-scrollbar {
    width: 10px;
    height: 10px;
    background: rgba(255, 255, 255, 0.08);
  }
  :global(html[data-theme="light"]) .nm-scroll::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.4);
    border-radius: 5px;
  }
  .nm-table {
    width: 100%;
    border-collapse: collapse;
    white-space: nowrap;
  }
  .nm-table th,
  .nm-table td {
    padding: 3px 8px;
    text-align: left;
    border-bottom: 1px solid #374151;
  }
  .nm-table thead th {
    position: sticky;
    top: 0;
    background: #111827;
    color: #9ca3af;
    font-weight: 600;
    z-index: 1;
  }
  .nm-table tbody tr:hover {
    background: #273449;
  }
  .nm-table tbody tr.tx {
    background: rgba(34, 197, 94, 0.12);
  }
  .nm-table tbody tr.tx:hover {
    background: rgba(34, 197, 94, 0.2);
  }
  /* This receiver's own rows: a sky-blue tint and edge. */
  .nm-table tbody tr.me {
    background: rgba(56, 189, 248, 0.14);
    box-shadow: inset 3px 0 0 #38bdf8;
  }
  .nm-table tbody tr.me:hover {
    background: rgba(56, 189, 248, 0.22);
  }
  .me-tag {
    margin-left: 6px;
    padding: 0 5px;
    border-radius: 3px;
    background: #0c4a6e;
    color: #7dd3fc;
    font-size: 0.85em;
    font-weight: 500;
  }
  .mono {
    font-variant-numeric: tabular-nums;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  }
  .call {
    font-weight: 600;
    color: #e5e7eb;
  }
  .call.rx {
    font-weight: 500;
    color: #cbd5e1;
  }
  .unit {
    color: #6b7280;
  }
  .sb {
    margin-left: 4px;
    padding: 0 4px;
    border-radius: 3px;
    background: #1f3a2e;
    color: #86efac;
    font-size: 9px;
  }
  .band {
    margin-left: 4px;
    padding: 0 4px;
    border-radius: 3px;
    background: #374151;
    color: #93c5fd;
    font-size: 9px;
  }
  .status {
    color: #9ca3af;
  }
  .status.s-tx {
    color: #34d399;
    font-weight: 700;
  }
  .status.s-ro {
    color: #6b7280;
  }
  .msg {
    max-width: 220px;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .upd {
    color: #9ca3af;
  }
  .empty {
    text-align: center;
    color: #6b7280;
    padding: 24px 8px;
  }
</style>
