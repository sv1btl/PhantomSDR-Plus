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
  /** Called with "NORA2"/"RADE2"/"RADEL"/"RADEU" — one-touch digital voice decoder launch. */
  export let onRade = () => {};
  /** The decoder currently running: "nora2", "rade2", "radel", "radeu", "ft8" … or "none". */
  export let activeDecoder = "none";
  /** [label, decoder key, mode passed to onRade, hover text] */
  const DV_BUTTONS = [
    ["NORA", "nora2", "NORA2", "Start the NORA V2 decoder — USB (decoded in your browser)"],
    ["MOND", "mondrian", "MOND", "Start the Mondrian decoder — USB (decoded in your browser)"],
    ["RADE2", "rade2", "RADE2", "Start the RADE V2 decoder — USB"],
    ["RADE1L", "radel", "RADEL", "Start the RADE v1 decoder — LSB"],
    ["RADE1U", "radeu", "RADEU", "Start the RADE v1 decoder — USB"],
  ];
</script>

                  <!-- Begin Modes Selection -->
                  <div
                    class="flex items-center justify-between gap-2 mb-2 w-full max-w-md"
                  >
                    <h3 class="text-white text-base font-semibold shrink-0">
                      Mode
                    </h3>
                    <!-- One-touch digital voice decoders: NORA (V2, USB), MOND (Mondrian, USB), RADE2 (V2, USB),
                         then RADE v1 LSB/USB — stretched to fill the line -->
                    <div class="grid grid-cols-5 gap-1 flex-1 min-w-0">
                      {#each DV_BUTTONS as [label, key, mode, title]}
                        <button
                          class="retro-button text-xs font-bold text-white h-7 px-1 min-w-0 whitespace-nowrap rounded-md flex items-center justify-center border border-gray-600 shadow-inner transition-all duration-200 ease-in-out {activeDecoder ===
                          key
                            ? 'bg-blue-600 pressed scale-95'
                            : 'bg-gray-700 hover:bg-gray-600'}"
                          {title}
                          aria-pressed={activeDecoder === key}
                          on:click={() => onRade(mode)}
                        >
                          {label}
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
