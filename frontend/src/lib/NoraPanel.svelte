<script>
  /**
   * NoraPanel.svelte — status window of the NORA V2, Mondrian and PACE V1 decoders.
   *
   * NORA V2 is neural digital voice by Pieter Ibelings (N4IP), MIT licence,
   * https://github.com/ibelinp/nora-vocoder; Mondrian (Lite weights) is his
   * wider mode, https://github.com/ibelinp/mondrian-vocoder, PACE V1 his 600 Hz
   * weak-signal mode, https://github.com/ibelinp/pace-vocoder. Their receivers
   * run in this browser (nora2.worker.js, mondrian.worker.js, pace.worker.js);
   * App.svelte owns the state and passes it in, with kind = "nora2",
   * "mondrian" or "pace".
   */
  export let ready = false;
  export let loading = false;
  export let error = "";
  export let synced = false;
  export let snr = null;
  export let offset = null;
  /** [{ call, grid, snr, utc }], newest first */
  export let heard = [];
  /** Dial in Hz and the tune handler, for the NORA Map list. */
  export let dialHz = 0;
  export let onTune = null;
  /** The station's callsign while it reports what NORA hears to the NORA map, else "". */
  export let reportedAs = "";
  /** "nora2" (NORA V2), "mondrian" (Mondrian) or "pace" (PACE V1). */
  export let kind = "nora2";
  $: mond = kind === "mondrian";
  $: pace = kind === "pace";
  $: name = mond ? "Mondrian" : pace ? "PACE V1" : "NORA V2";

  import NoraMap from "./NoraMap.svelte";
  let mapOpen = false;

  $: dot = error ? "bg-red-500" : synced ? "bg-green-400 animate-pulse" : "bg-yellow-400 animate-pulse";
  $: text = error
    ? "Not available"
    : loading && !ready
      ? `Loading the decoder (${mond ? "3.2" : "6.9"} MB, once)…`
      : synced
        ? "Synced" + (snr !== null ? " · SNR " + snr.toFixed(1) + " dB" : "") +
          (offset !== null ? " · " + (offset > 0 ? "+" : "") + offset + " Hz" : "")
        : "Searching for signal…";
</script>

<div class="w-full rounded-lg p-4 mt-6 text-left decoder-window decoder-panel" role="region" aria-label="{name} decoder">
  <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
    <h4 class="text-white font-semibold flex items-center gap-2 text-sm">
      <span class="inline-block w-2 h-2 rounded-full {dot}" aria-hidden="true"></span>
      {name} &nbsp;·&nbsp; USB
      <span class="text-xs font-mono font-normal {error ? 'text-red-400' : synced ? 'text-green-300' : 'text-yellow-300'}"
        role="status">{text}</span>
    </h4>
  </div>

  <div class="flex items-center gap-3 mb-3 text-xs">
    <span class="px-2 py-0.5 rounded font-semibold {ready ? 'bg-green-800 text-green-200' : 'bg-gray-800 text-gray-400'}"
      class:rade-badge-on={ready}>
      {ready ? "Decoder OK" : error ? "No decoder" : "Loading…"}
    </span>
    <span class="px-2 py-0.5 rounded font-semibold {synced ? 'bg-blue-800 text-blue-200' : 'bg-gray-800 text-gray-500'}"
      class:rade-badge-on={synced}>
      {synced ? "Frame Sync" : "Acquiring…"}
    </span>
    <span class="text-gray-500 font-mono">{mond ? "2.3 kHz" : pace ? "600 Hz" : "800 Hz"} BW · neural vocoder</span>
  </div>

  {#if heard.length}
    <div class="rade-heard flex flex-wrap items-baseline gap-x-3 gap-y-1 mb-3 text-xs font-mono" role="group" aria-label="{mond ? 'Mondrian' : pace ? 'PACE' : 'NORA'} callsigns heard">
      <span class="text-gray-400 font-sans">Heard</span>
      {#each heard as h, i (h.call)}
        <span class={i === 0 ? "text-green-300 font-semibold" : "text-gray-400"}
          title="Callsign sent in a pause of the voice or at the end of the over, decoded at {h.utc} UTC"
          >{h.call}{h.grid ? " " + h.grid : ""}{h.snr !== null ? " · " + h.snr + " dB" : ""} · {h.utc} UTC</span>
      {/each}
    </div>
  {/if}

  {#if error}
    <div class="rounded bg-yellow-900/30 border border-yellow-700 px-3 py-2 text-xs text-yellow-200 mb-3">{error}</div>
  {/if}

  <p class="text-gray-500 text-xs mt-2 leading-relaxed">
    {#if mond}
    Mondrian by Pieter Ibelings, N4IP · decoded in your browser (WebAssembly,
    Mondrian Lite weights) · USB, signal at 350–2650 Hz, found up to 200 Hz off
    tune. It cannot decode NORA, PACE or RADE. See
    <a href="https://github.com/ibelinp/mondrian-vocoder" target="_blank" rel="noopener noreferrer"
      style="color:cyan;">github.com/ibelinp/mondrian-vocoder</a>
    {:else if pace}
    PACE V1 by Pieter Ibelings, N4IP · decoded in your browser (WebAssembly) ·
    USB, one carrier at 1200–1800 Hz, found up to 50 Hz off tune; made for
    weak signals. It cannot decode NORA, Mondrian or RADE. See
    <a href="https://github.com/ibelinp/pace-vocoder" target="_blank" rel="noopener noreferrer"
      style="color:cyan;">github.com/ibelinp/pace-vocoder</a>
    {:else}
    NORA V2 by Pieter Ibelings, N4IP · decoded in your browser (WebAssembly) ·
    USB, signal at 1100–1900 Hz, found up to 150 Hz off tune. It cannot decode
    NORA V1, Mondrian, PACE or RADE. See
    <a href="https://github.com/ibelinp/nora-vocoder" target="_blank" rel="noopener noreferrer"
      style="color:cyan;">github.com/ibelinp/nora-vocoder</a>
    {/if}
    · who is on the air:
    <a href="https://hamdv.rfcake.com" target="_blank" rel="noopener noreferrer"
      style="color:cyan;">hamdv.rfcake.com</a>.
  </p>

  {#if reportedAs}
    <p class="text-xs mt-2 nora-reported" style="color:#7dd3fc;">
      📡 What this decoder hears is shown on the NORA map as {reportedAs}, receive only
      (frequency, SNR and the callsigns decoded; nothing about you).
    </p>
  {/if}

  <!-- NORA Map toggle (hamdv.rfcake.com, relayed by the station's proxy) -->
  <div class="mt-3 flex items-center justify-end gap-2">
    <button title={"Live list of NORA, Mondrian and PACE stations\n(hamdv.rfcake.com)"}
      class="text-xs px-3 py-1 rounded {mapOpen ? 'bg-green-500 hover:bg-green-400' : 'bg-green-700 hover:bg-green-600'} text-white transition-colors whitespace-nowrap"
      aria-expanded={mapOpen}
      on:click={() => (mapOpen = !mapOpen)}
    >{mapOpen ? "▲ Hide Map" : "📡 NORA Map"}</button>
    {#if mapOpen}
      <a href="https://hamdv.rfcake.com/" target="_blank" rel="noopener noreferrer"
        class="text-xs text-gray-400 hover:text-gray-200 transition-colors">↗ open in tab</a>
    {/if}
  </div>
  {#if mapOpen}
    <div class="mt-2" role="region" aria-label="NORA Map">
      <NoraMap {dialHz} {onTune} />
    </div>
  {/if}
</div>
