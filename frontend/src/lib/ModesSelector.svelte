<script>
  /**
   * ModesSelector.svelte — the USB/LSB/CW/AM/QUAM/FM button row.
   *
   * Extracted from the App variants so the v1 and v2 layouts, which place this
   * block in a different position inside the same panel, can each render it with
   * one tag instead of carrying a copy of the markup.
   *
   * The markup is unchanged.  `onSelect` replaces the direct SetMode() call so
   * the component does not need to know about the parent's demodulation plumbing.
   */

  /** Currently selected demodulation, e.g. "USB". */
  export let demodulation = "USB";
  /** C-QUAM pilot detected — turns the QUAM label green. */
  export let cquamPilotDetected = false;
  /** SAM locked onto the AM carrier — turns the AM label yellow. */
  export let samLocked = false;
  /** SAM active — relabels the AM button "SAM". */
  export let samEnabled = false;
  /** The server offers IQ ([server] iq) — adds the IQ button. */
  export let iqAvailable = false;
  const MODES = ["USB", "LSB", "CW", "AM", "QUAM", "FM"];
  // Hover texts, the same as the mode popup in App.svelte.
  const MODE_TITLES = {
    USB: "Upper sideband", LSB: "Lower sideband", CW: "Morse",
    AM: "AM (click again for\nsynchronous AM)", QUAM: "C-QUAM AM stereo",
    FM: "Narrow FM", IQ: "Raw IQ output",
  };
  /** Called with the chosen mode string. */
  export let onSelect = () => {};
  /** Called with "PACE"/"NORA2"/"MOND"/"RADE2"/"RADE1" — one-touch digital voice decoder launch. */
  export let onRade = () => {};
  /** The decoder currently running: "pace", "nora2", "rade2", "radel", "radeu", "ft8" … or "none". */
  export let activeDecoder = "none";
  /** AUTO digital voice (lib/dvAuto.js in App.svelte): on, a mode found, texts, toggle. */
  export let autoOn = false;
  export let autoFound = false;
  export let autoTitle = "";
  export let autoSpoken = "";
  export let onAuto = () => {};
  /** [label, decoder key, mode passed to onRade, hover text] */
  // RADE1 is one button for RADE v1: USB, pressed again LSB, a third time off.
  const DV_BUTTONS = [
    ["PACE", "pace", "PACE", "Start the PACE V1 decoder — USB, for weak signals (decoded in your browser)"],
    ["NORA", "nora2", "NORA2", "Start the NORA V2 decoder — USB (decoded in your browser)"],
    ["MOND", "mondrian", "MOND", "Start the Mondrian decoder — USB (decoded in your browser)"],
    ["RADE2", "rade2", "RADE2", "Start the RADE V2 decoder — USB"],
    ["RADE1", "rade1", "RADE1", "RADE v1 decoder — click: USB, click again: LSB, a third click: off"],
  ];
  const dvOn = (key, active) => key === "rade1" ? active === "radeu" || active === "radel" : active === key;
  const dvLabel = (label, key, active) =>
    key !== "rade1" ? label : active === "radel" ? "RADE1 L" : active === "radeu" ? "RADE1 U" : label;
  // What a screen reader says for each button (the short visible labels read badly).
  const DV_SPOKEN = { pace: "PACE V1", nora2: "NORA V2", mondrian: "Mondrian", rade2: "RADE V2" };
  const dvSpoken = (key, active) => key !== "rade1" ? `${DV_SPOKEN[key]} decoder`
    : active === "radel" ? "RADE V1 decoder, lower sideband. Press to switch off"
    : active === "radeu" ? "RADE V1 decoder, upper sideband. Press for lower sideband"
    : "RADE V1 decoder, upper sideband";
</script>

                  <!-- Begin Modes Selection -->
                  <div
                    class="flex items-center justify-between gap-2 mb-2 w-full max-w-md"
                  >
                    <h3 class="text-white text-base font-semibold shrink-0">
                      Mode
                    </h3>
                    <!-- One-touch digital voice decoders: PACE (V1, USB), NORA (V2, USB), MOND (Mondrian, USB),
                         RADE2 (V2, USB), then RADE1 (v1, USB then LSB) — stretched to fill the line -->
                    <div class="grid grid-cols-6 gap-1 flex-1 min-w-0">
                      <button
                        class="retro-button text-[10px] leading-none tracking-tight font-bold text-white h-7 px-0.5 min-w-0 whitespace-nowrap rounded-md flex items-center justify-center border border-gray-600 shadow-inner transition-all duration-200 ease-in-out {autoOn
                          ? (autoFound ? 'bg-green-700 pressed scale-95' : 'bg-amber-700 pressed scale-95')
                          : 'bg-gray-700 hover:bg-gray-600'}"
                        title={autoTitle}
                        aria-pressed={autoOn}
                        aria-label={autoSpoken}
                        on:click={onAuto}
                      >AUTO</button>
                      {#each DV_BUTTONS as [label, key, mode, title]}
                        <button
                          class="retro-button text-[10px] leading-none tracking-tight font-bold text-white h-7 px-0.5 min-w-0 whitespace-nowrap rounded-md flex items-center justify-center border border-gray-600 shadow-inner transition-all duration-200 ease-in-out {dvOn(key, activeDecoder)
                            ? 'bg-blue-600 pressed scale-95'
                            : 'bg-gray-700 hover:bg-gray-600'}"
                          {title}
                          aria-pressed={dvOn(key, activeDecoder)}
                          aria-label={dvSpoken(key, activeDecoder)}
                          on:click={() => onRade(mode)}
                        >
                          {dvLabel(label, key, activeDecoder)}
                        </button>
                      {/each}
                    </div>
                  </div>
                  <div
                    id="demodulationModes"
                    class="grid {iqAvailable
                      ? 'grid-cols-4 sm:grid-cols-7'
                      : 'grid-cols-3 sm:grid-cols-6'} gap-2 w-full max-w-md"
                  >
                    {#each iqAvailable ? [...MODES, "IQ"] : MODES as mode}
                      <button title={MODE_TITLES[mode]} aria-pressed={demodulation === mode}
                        aria-label={mode === "QUAM" && cquamPilotDetected
                          ? "QUAM, stereo pilot detected"
                          : mode === "AM" && demodulation === "AM" && samEnabled
                            ? (samLocked ? "SAM, locked" : "SAM")
                            : undefined}
                        on:click={() => onSelect(mode)}
                        class="retro-button text-xs font-bold {mode === 'QUAM' &&
                        cquamPilotDetected
                          ? 'text-green-400 font-bold mode-quam-lit'
                          : mode === 'AM' && samLocked
                            ? 'text-yellow-400 font-bold mode-sam-lit'
                            : 'text-white'} h-7 rounded-md flex items-center justify-center border border-gray-600 shadow-inner transition-all duration-200 ease-in-out {demodulation ===
                        mode
                          ? 'bg-blue-600 pressed scale-95'
                          : 'bg-gray-700 hover:bg-gray-600'}"
                      >
                        {mode === "AM" && demodulation === "AM" && samEnabled
                          ? "SAM"
                          : mode}
                      </button>
                    {/each}
                  </div>
                  <!-- End of Mode Content -->
