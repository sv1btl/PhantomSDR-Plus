<script>
  import { onMount, onDestroy, tick } from 'svelte'
  import { audio, init as initBackend, resumeAudio } from './backend.js'
  import { MODES, tune, coverage } from './tuning.js'
  import { bands as ALL_BANDS } from '../bands-config.js'
  import * as BM from './bookmarks.js'
  import { rx, withRx } from '../lib/rx'
  import { loadReceivers, mobileUrl } from '../lib/receivers'
  import { sUnitLiftDb, meterGated, barSegments, createPeakHold, loadPeakOn, savePeakOn, peakText, peakSpoken, peakColour } from '../lib/sUnits.js'
  import siteInfo from '../siteInfo.js'
  import { createDvAuto } from '../lib/dvAuto.js'
  import { VERSION, ORIGIN_URL } from '../lib/version.js'
  import copy from 'copy-to-clipboard'
  import {
    parseChatLine, replyMarker, replySnippet, splitReply, stripReplyMarker, threadMessages,
  } from '../lib/chatReply.js'
  import {
    LS_URL as DIV_LS_URL,
    LS_TYPE as DIV_LS_TYPE,
    LS_CAL as DIV_LS_CAL,
    TYPES as DIV_TYPES,
    typeLabel as divTypeLabel,
    hintFor as divHint,
    emptyHistory,
    loadHistory,
    saveHistory as persistDivHistory,
    remembered,
    normalise as divNormalise,
    exportBlob as divExportBlob,
    parseBlob as divParseBlob,
    mergeHistories as divMergeHistories,
    qrTooLarge as divQrTooLarge,
    qrDataUrl as divQrDataUrl,
    browseUrl as divBrowseUrl
  } from '../diversityList.js'
  import { volumeToGain, initialVolume, saveVolume } from '../lib/volume.js'
  import { srFeed, announce, describeSignal } from '../lib/a11y.js'
  import WfTicker from '../lib/WfTicker.svelte'
  import { startIdleWatch } from '../lib/idleWatch.js'
  import { createSleepTimer, leaveReceiver, sleepLeftSpoken, SLEEP_CHOICES } from '../lib/sleepTimer.js'

  // ── Header ───────────────────────────────────────────────────────────────
  // Plain text, no links — same source the desktop App.svelte imports.
  const siteTitle = [
    `WebSDR ${siteInfo.siteSysop || ''}`.trim(),
    siteInfo.siteCity || '',
    siteInfo.siteGridSquare || ''
  ].filter(Boolean).join(', ')
  // Directory links, same three the desktop app offers.
  const SDR_LIST_XYZ_URL = 'https://sdr-list.xyz/'
  const SHBRG_URL        = 'https://sdr.shbrg.nl/sdr/'
  const SDR_MAP_URL      = 'https://map-sdr.p00lack.cc/'

  // ── Connection ───────────────────────────────────────────────────────────
  let status = 'connecting'    // connecting | needs-gesture | running | error
  let errorMsg = ''
  let settings = null

  // ── Tuning ───────────────────────────────────────────────────────────────
  let frequency = 0            // Hz
  let mode = 'USB'
  let tuneStep = 1000
  const TUNE_STEPS = [10, 100, 1000, 5000, 9000, 10000]
  let freqEditing = false
  let freqEditValue = ''

  // ── Audio controls ───────────────────────────────────────────────────────
  let volume = 50
  let muted = false
  let squelchEnable = false
  let squelch = -50
  // AI noise reduction (RNNoise, see lib/rnnoise.js) — same control as the
  // desktop's AI row: off by default, strength 50%, voice modes only.
  let aiEnabled = false
  let aiLoading = false          // first enable downloads RNNoise (~1.3 MB)
  let aiStrength = 50
  const AI_MODES = ['USB', 'LSB', 'AM', 'SAM']
  $: aiActive = aiEnabled && AI_MODES.includes(mode)
  // The desktop's six buffer presets, exactly — same values, same order. See
  // handleAudioBufferDelayMove() in App.svelte, which is now the same ladder
  // starting at audio.js's own constructor defaults so that x1 means what the
  // engine already does.
  //
  // Index here is the desktop's step minus one, which is what lets a bookmark
  // saved on either page restore the same setting on the other.
  //
  // The default is index 1, not 0: the second number is the cushion, the whole
  // margin the playback path has against a late packet, and index 0's 0.01 s
  // clamps up to 0.02 s. Twenty milliseconds is fine on a cable and far too
  // little on a phone. It stays on the ladder because the two pages offer the
  // same choices, but it is not what a handset starts on.
  //
  // (bufferLimit, bufferThreshold) pairs. Both halves reach the playback path
  // live — the worklet's ring buffer via _workletBufferOptions(), and the
  // scheduled-buffer path's cushion directly — so moving this is heard at
  // once, mid-session.
  const BUFFER_PRESETS = [
    [0.25, 0.01], [0.5, 0.05], [1.0, 0.2], [1.5, 0.3], [2.0, 0.4], [2.5, 0.5]
  ]
  let bufferStep = 1        // the desktop's x2 — the handset default (50 ms margin
                            // since the cushion drain; see App.svelte case 2)

  // ── Recording ────────────────────────────────────────────────────────────
  let isRecording = false
  let recordError = ''

  // ── RADE ─────────────────────────────────────────────────────────────────
  let radeEnabled = false
  let radeConnected = false
  let radeSynced = false
  let radeSnr = null
  // RADE V2 tuning hint (see App.svelte radeMistune): +1 tune up, -1 down.
  const RADE_CARRIER_STEP_HZ = 62
  let radeMistune = 0
  let radeMistuneHoldUntil = 0
  function radeTuneByHint () {
    if (!radeMistune) return
    setFrequency(frequency + radeMistune * RADE_CARRIER_STEP_HZ, mode)
    if (dvAutoOn) dvAutoDial = Math.round(frequency)   // AUTO keeps this spot
    radeMistune = 0
    radeMistuneHoldUntil = Date.now() + 3000
  }
  let radeVersion = 1   // 2 while the RADE2 chip (RADE V2, USB) runs

  // ── NORA V2, Mondrian and PACE V1 (N4IP) — decoded in this browser
  // (nora2.worker.js, mondrian.worker.js, pace.worker.js); noraKind says which
  // one runs ────────────────────────────────────────────────────────────────
  let noraEnabled = false
  let noraKind = 'nora2'
  $: noraName = noraKind === 'mondrian' ? 'Mondrian' : noraKind === 'pace' ? 'PACE V1' : 'NORA V2'
  let noraReady = false
  let noraError = ''
  let noraSynced = false
  let noraSnr = null
  let noraCall = ''
  function startNora (kind = 'nora2') {
    noraKind = kind
    noraEnabled = true
    noraReady = false
    noraError = ''
    noraSynced = false
    noraSnr = null
    noraCall = ''
    audio.setNORACallback((event) => {
      if (!event) return
      if (event.type === 'ready') { noraReady = true; noraError = '' }
      else if (event.type === 'error') { noraReady = false; noraError = String(event.message || 'error') }
      else if (event.type === 'status') {
        noraSynced = !!event.sync
        noraSnr = Number.isFinite(event.snr) ? event.snr : null
        dvAutoFineNora(event)
        if (event.callsign) noraCall = event.callsign + (event.grid ? ' ' + event.grid : '')
      }
    })
    audio.setNORADecoding(true, noraKind)
  }
  function stopNora () {
    noraEnabled = false
    noraReady = false
    noraSynced = false
    noraSnr = null
    try { audio.setNORADecoding(false) } catch (e) {}
    try { audio.setNORACallback(null) } catch (e) {}
  }
  // Chip labels where the mode name is not what the button should say.
  const MODE_LABELS = { NORA2: 'NORA' }   // MOND is the Mondrian chip, PACE PACE V1
  // RADE v1 has one chip, as on the desktop page: USB first, tapped again LSB,
  // and again USB. RADEL and RADEU stay modes of their own (links, Follow).
  const CHIP_MODES = MODES.filter((x) => x !== 'CW-L' && x !== 'RADEL')
  const chipOn = (m, cur) => m === 'RADEU' ? cur === 'RADEU' || cur === 'RADEL' : cur === m
  const chipLabel = (m, cur) => m === 'RADEU' ? (cur === 'RADEL' ? 'RADE1 L' : cur === 'RADEU' ? 'RADE1 U' : 'RADE1') : (MODE_LABELS[m] || m)
  // ── AUTO digital voice (lib/dvAuto.js) — the chip before PACE. The NORA
  // map (which lists the RADE stations too) says which mode the station at
  // the dial uses; that mode is set. A tap on a mode chip switches AUTO off.
  const AUTO_MODE = { pace: 'PACE', nora2: 'NORA2', mondrian: 'MOND', rade2: 'RADE2', radeu: 'RADEU', radel: 'RADEL' }
  let dvAutoOn = false
  let dvAutoPick = null
  let _dvAutoTimer = null
  const dvAuto = createDvAuto({
    getDialHz: () => Number(frequency),
    ownCall: siteInfo.siteCallsign || '',
    onSame: (res) => dvAutoHold(res),
    onPick: (res) => {
      dvAutoPick = res
      if (!dvAutoOn) return
      if (!res) { dvAutoUsb(); announce('AUTO: no digital voice station reported here'); return }
      if (res.unsupported) { announce(`AUTO: ${res.name} reported here, not decoded by this page`); return }
      const m = AUTO_MODE[res.key]
      if (m && mode !== m) setMode(m)
      // Tune to the station's reported frequency, once per newly picked
      // station (see App.svelte dvAutoPicked).
      dvFine = { done: false, seen: null }
      dvRadeHint = { sign: 0, since: 0, shiftAt: 0, locked: false, lostAt: 0 }
      dvShift(0)
      const d = Math.round(res.offsetHz || 0)
      const moving = Date.now() - dvDialMovedAt < 700   // see App.svelte dvAutoPicked
      const tuned = !moving && Math.abs(d) >= 5
      if (tuned) setFrequency(frequency + d)
      dvAutoDial = moving ? null : Math.round(frequency)
      announce(`AUTO: ${res.name}${res.call ? ' from ' + res.call.split('').join(' ') : ''}` +
        (tuned ? `, tuned ${d > 0 ? 'up' : 'down'} ${Math.abs(d)} hertz to the station` : ''))
    },
  })
  // Nothing reported: listen on USB, the sideband of every digital voice
  // mode; AUTO off gives the band's mode back (see App.svelte _dvAutoUsb).
  let dvAutoSetUsb = false
  function dvAutoUsb () {
    if (!dvAutoOn || (dvAutoPick && dvAutoPick.key) || noraEnabled || radeEnabled) return
    if (mode === 'USB') return
    setMode('USB')
    dvAutoSetUsb = true
    announce('AUTO: USB, the sideband of digital voice')
  }
  function dvAutoUsbBack () {
    const was = dvAutoSetUsb
    dvAutoSetUsb = false
    if (!was || noraEnabled || radeEnabled || mode !== 'USB') return
    const m = bandDefaultModeFor(frequency)
    if (m && m !== 'USB') setMode(m)
  }
  // A hand retune near the same station is pulled back (see App.svelte dvAutoHold).
  let dvAutoDial = null
  function dvAutoHold (res) {
    if (!dvAutoOn || !res || !res.key || res.unsupported) return
    if (Date.now() - dvDialMovedAt < 700) return   // still being turned
    const dial = Math.round(frequency)
    if (dvAutoDial !== null && Math.abs(dial - dvAutoDial) <= 2) return
    const d = Math.round(res.freq - dial)
    if (Math.abs(d) < 5) { dvAutoDial = dial; return }
    setFrequency(frequency + d)
    dvAutoDial = Math.round(frequency)
    dvFine = { done: false, seen: null }
    dvRadeHint = { sign: 0, since: 0, shiftAt: 0, locked: false, lostAt: 0 }
    announce(`AUTO: tuned ${d > 0 ? 'up' : 'down'} ${Math.abs(d)} hertz to ${res.call ? res.call.split('').join(' ') : res.name}`)
  }
  // Receive correction while AUTO is on: only the demodulator is shifted,
  // the dial stays; back to 0 when the over ends (see App.svelte _dvShift).
  let dvAutoShiftHz = 0
  function dvShift (hz) {
    hz = Math.round(hz || 0)
    if (hz === dvAutoShiftHz) return
    dvAutoShiftHz = hz
    if (audio && typeof audio.setRxShift === 'function') audio.setRxShift(hz)
  }
  let dvFine = { done: false, seen: null }
  function dvAutoFineNora (ev) {
    if (!ev.sync) {
      dvFine = { done: false, seen: null }
      if (dvAutoShiftHz) { dvShift(0); announce('AUTO: over ended, receiving on the dial again') }
      return
    }
    if (!dvAutoOn || dvFine.done) return
    const off = Math.round(Number(ev.offset))
    if (!Number.isFinite(off)) return
    if (dvFine.seen === null || Math.abs(off - dvFine.seen) > 3) { dvFine.seen = off; return }
    dvFine.done = true
    if (Math.abs(off) < 20) return
    dvShift(dvAutoShiftHz + off)
    announce(`AUTO: station ${Math.abs(off)} hertz ${off > 0 ? 'high' : 'low'}, received there`)
  }
  let dvRadeHint = { sign: 0, since: 0, shiftAt: 0, locked: false, lostAt: 0 }
  function dvAutoRadeHint (sign, synced) {
    if (!dvAutoOn) return
    const now = Date.now()
    if (dvAutoShiftHz && dvRadeHint.shiftAt) {
      // One unsynced frame inside an over is not its end: 1 s without sync is.
      if (synced) { dvRadeHint.locked = true; dvRadeHint.lostAt = 0; return }
      if (dvRadeHint.locked && !dvRadeHint.lostAt) { dvRadeHint.lostAt = now; return }
      if ((dvRadeHint.locked && now - dvRadeHint.lostAt >= 1000) || (!dvRadeHint.locked && now - dvRadeHint.shiftAt > 6000)) {
        dvShift(0)
        dvRadeHint = { sign: 0, since: 0, shiftAt: 0, locked: false, lostAt: 0 }
        announce('AUTO: receiving on the dial again')
      }
      return
    }
    if (!sign) { dvRadeHint.sign = 0; return }
    if (sign !== dvRadeHint.sign) { dvRadeHint.sign = sign; dvRadeHint.since = now; return }
    if (now - dvRadeHint.since < 1000) return
    dvShift(sign * RADE_CARRIER_STEP_HZ)
    dvRadeHint = { sign: 0, since: 0, shiftAt: now, locked: false, lostAt: 0 }
    announce(`AUTO: RADE V2 one carrier ${sign > 0 ? 'high' : 'low'}, received there`)
  }
  function toggleDvAuto () {
    if (dvAutoOn) dvAutoUsbBack()
    dvShift(0)
    dvAutoOn = !dvAutoOn
    dvAutoPick = null
    dvAutoDial = null
    if (dvAutoOn) { dvAuto.start(); announce('AUTO on: the mode follows the digital voice station reported near this frequency, and AUTO tunes to it') }
    else { dvAuto.stop(); announce('AUTO off') }
  }
  let dvDialMovedAt = 0
  $: if (dvAutoOn && frequency) {
    dvDialMovedAt = Date.now()
    dvShift(0)                   // a retune: receive on the new dial
    clearTimeout(_dvAutoTimer)
    _dvAutoTimer = setTimeout(() => { dvAuto.check(); dvAutoUsb() }, 800)
  }
  onDestroy(() => { clearTimeout(_dvAutoTimer); dvAuto.stop() })
  $: dvAutoSpoken = !dvAutoOn ? 'AUTO digital voice: set the mode of the station reported at this frequency'
    : !dvAutoPick ? 'AUTO digital voice, on, no station reported here. Tap to switch off'
    : `AUTO digital voice, on, ${dvAutoPick.name}${dvAutoPick.unsupported ? ', not decoded here' : ''}. Tap to switch off`
  $: dvAutoTitle = !dvAutoOn ? 'AUTO: set the digital voice mode the NORA map reports near this frequency, tune to the station and correct the receive for a station slightly off'
    : !dvAutoPick ? 'AUTO is on — no digital voice station reported here yet' +
      (dvAutoShiftHz ? `; receiving ${dvAutoShiftHz > 0 ? '+' : ''}${dvAutoShiftHz} Hz from the dial for this over` : '')
    : `AUTO is on — ${dvAutoPick.name}: ${dvAutoPick.call}${Math.round(dvAutoPick.freq - frequency) ? ` (${dvAutoPick.freq > frequency ? '+' : ''}${Math.round(dvAutoPick.freq - frequency)} Hz)` : ''}, ${dvAutoPick.how}` +
      (dvAutoShiftHz ? `; receiving ${dvAutoShiftHz > 0 ? '+' : ''}${dvAutoShiftHz} Hz from the dial for this over` : '')

  const chipTap = (m) => {
    if (dvAutoOn) { dvShift(0); dvAutoOn = false; dvAutoPick = null; dvAuto.stop(); announce('AUTO off') }
    const next = m === 'RADEU' && mode === 'RADEU' ? 'RADEL' : m
    setMode(next)
    // The RADE1 chip changes its own label, so say which sideband it is now.
    if (m === 'RADEU') announce(modeSpoken(next))
  }
  // What a screen reader says for a mode chip (short labels such as MOND read badly).
  const chipSpoken = (m, cur) => m !== 'RADEU' ? (['PACE', 'NORA2', 'MOND', 'RADE2'].includes(m) ? modeSpoken(m) : undefined)
    : cur === 'RADEU' ? 'RADE V1, upper sideband. Tap for lower sideband'
    : cur === 'RADEL' ? 'RADE V1, lower sideband' : 'RADE V1, upper sideband'
  let radeError = ''    // the helper's own refusal (e.g. V2 not installed)

  // ── Receive diversity ────────────────────────────────────────────────────
  // The engine is already in this bundle — audio.js imports the combiner and
  // all four source adapters — and tuning.js already goes through
  // audio.setAudioRange/setAudioDemodulation, both of which retune the remote.
  // So only the controls were missing, and nothing here needs the waterfall
  // (this page has none): the combiner measures both SNRs from audio alone.
  //
  // The saved list is the SAME localStorage list the desktop page keeps, in
  // the same format — see diversityList.js. A receiver added on the desktop
  // is offered here, and the other way round.
  let divType = 'phantom'
  let divEndpoint = ''
  let divCalib = 0
  let divRunning = false
  let divStatus = { active: false, state: 'idle', locked: false }
  let divHistory = emptyHistory()
  let divPoller = null

  try {
    divEndpoint = localStorage.getItem(DIV_LS_URL) || ''
    divType = localStorage.getItem(DIV_LS_TYPE) || 'phantom'
    divCalib = Number(localStorage.getItem(DIV_LS_CAL) || 0) || 0
  } catch (e) {}
  divHistory = loadHistory()

  $: divSaved = divHistory[divType] || []
  $: divAnySaved = DIV_TYPES.some((t) => (divHistory[t] || []).length > 0)
  // The entry actually on air, matched on the address: neither the box nor
  // the type selector can move while a session is up, so it cannot go stale.
  $: divLiveAddr = divRunning ? (divEndpoint || '').trim() : ''
  // Two states are what matters at a glance — still working on it, or good.
  // Unaligned still counts: the remote is selectable before (or without) a lock.
  $: divCombining = divStatus.locked || divStatus.unaligned
  $: divWaiting = divRunning && (divStatus.state !== 'ready' || !divCombining)

  function divStartPoll () {
    if (divPoller) return
    // The combiner reports in stream time and updates a few times a second;
    // 500 ms is plenty, and it only runs while a session is up so an idle
    // phone is not woken for nothing.
    divPoller = setInterval(() => {
      try {
        divStatus = audio.getDiversityStatus()
        divRunning = !!divStatus.active
      } catch (e) {}
    }, 500)
  }

  function divStopPoll () {
    if (divPoller) clearInterval(divPoller)
    divPoller = null
  }

  function divToggle () {
    if (divRunning) {
      try { audio.stopDiversity() } catch (e) {}
      divStopPoll()
      divRunning = false
      divStatus = { active: false, state: 'idle', locked: false }
      return
    }
    const url = divNormalise(divEndpoint, divType)
    if (!url) return
    try {
      localStorage.setItem(DIV_LS_URL, divEndpoint)
      localStorage.setItem(DIV_LS_TYPE, divType)
      localStorage.setItem(DIV_LS_CAL, String(divCalib))
    } catch (e) {}
    if (audio.startDiversity(url, { remoteCalibDb: divCalib, type: divType })) {
      // Only on a start that was accepted: a rejected address is not one
      // worth offering again.
      divHistory[divType] = remembered(divHistory, divType, divEndpoint)
      divHistory = divHistory
      persistDivHistory(divHistory)
      divRunning = true
      divStartPoll()
    }
  }

  function divSetCalib () {
    try { audio.setDiversityCalib(divCalib) } catch (e) {}
    try { localStorage.setItem(DIV_LS_CAL, String(divCalib)) } catch (e) {}
  }

  // Switching type swaps in that type's most recent address, but only when the
  // box is empty or still holds one belonging to the type being left — never
  // overwrite something half-typed. divPrevType is tracked by hand because
  // bind:value has already written the new type by the time change fires.
  // ── Carrying the list between browsers ───────────────────────────────────
  // This phone is a different browser from the desktop, so it starts with an
  // empty list however many receivers are saved there. The desktop panel can
  // draw its list as a QR code; scan it and paste the text here. Same shape as
  // the bookmarks transfer above, on purpose.
  let divTransfer = null       // null | 'export' | 'import'
  let divBlob = ''
  let divQr = ''
  let divQrError = ''
  let divPaste = ''
  let divPending = null        // parsed text waiting for merge-or-replace
  let divResult = ''

  async function divShowExport () {
    divTransfer = 'export'
    divResult = ''
    divPending = null
    divQr = ''
    divQrError = ''
    divBlob = divExportBlob(divHistory)
    if (divQrTooLarge(divBlob)) {
      divQrError = 'Too many receivers for a scannable QR code — use the text below.'
      return
    }
    try {
      divQr = await divQrDataUrl(divBlob)
    } catch (e) {
      divQrError = 'Could not draw the QR code — use the text below.'
    }
  }

  // See copyExport() below for why this is not navigator.clipboard.
  function divCopyExport () {
    divResult = copy(divBlob)
      ? 'Copied to the clipboard.'
      : 'Copy failed — select the text and copy it by hand.'
  }

  function divDoImport () {
    const parsed = divParseBlob(divPaste)
    if (!parsed.ok) { divResult = parsed.error; divPending = null; return }
    divPending = parsed
    divResult = ''
  }

  function divApplyImport (merge) {
    if (!divPending) return
    divHistory = divMergeHistories(divHistory, divPending.history, merge)
    persistDivHistory(divHistory)
    if (!(divEndpoint || '').trim()) {
      const first = (divHistory[divType] || [])[0]
      divEndpoint = first ? first.addr : ''
    }
    divResult = (merge ? 'Merged ' : 'Replaced with ') + divPending.count +
      (divPending.count === 1 ? ' receiver.' : ' receivers.')
    divPending = null
    divPaste = ''
    divTransfer = null
  }

  let divPrevType = divType
  function divOnTypeChange () {
    const leaving = divHistory[divPrevType] || []
    const current = (divEndpoint || '').trim()
    if (current === '' || leaving.some((e) => e.addr === current)) {
      const first = (divHistory[divType] || [])[0]
      divEndpoint = first ? first.addr : ''
    }
    divPrevType = divType
  }

  // ── Tabs ─────────────────────────────────────────────────────────────────
  let tab = 'audio'

  // ── Users ────────────────────────────────────────────────────────────────
  let users = []
  let usersError = ''
  let usersTimer = null

  // ── Audio path diagnostic ────────────────────────────────────────────────
  // Which playback path this phone actually got, shown on the page because it
  // cannot be read any other way without plugging the phone into a computer.
  // The distinction matters: over plain http a desktop on localhost is a
  // secure context and gets the AudioWorklet, while a phone on the LAN address
  // is not and silently falls back to scheduled AudioBufferSourceNodes, which
  // sound far worse. That difference is invisible and no buffer setting
  // touches it.
  // Opt-in with ?diag=1 — a listener cannot act on "you are on the degraded
  // path", so it is not worth a line of permanent UI, but it is exactly what
  // is needed when someone reports bad audio and the only machine that can
  // reproduce it is a phone somewhere else.
  const DIAG_ON = (() => {
    try { return new URLSearchParams(window.location.search).has('diag') } catch (e) { return false }
  })()
  let diag = null
  let diagTimer = null

  // Connection banner. The audio socket dropping is routine on a phone —
  // screen lock, WiFi to cellular — and the engine now reconnects by itself.
  // This exists so the gap is visible while it happens, instead of the page
  // looking perfectly healthy with no sound coming out of it.
  let audioLink = 'connected'   // connected | lost | refused | kicked
  let audioLinkTimer = null
  // Reason text when the server refused this session outright (per-IP limit).
  let refusedReason = ''
  // Time Limiter (lib/idleWatch.js): seconds left in the receiver's warning
  // (0 = none), and the reason once it has disconnected this page.
  let idleWatch = null
  let idleWarnLeft = 0
  let idleWarnTimer = null
  let idleClosedReason = ''
  function idleClearWarn () {
    idleWarnLeft = 0
    if (idleWarnTimer) { clearInterval(idleWarnTimer); idleWarnTimer = null }
  }
  function idleShowWarn (secs) {
    idleClearWarn()
    idleWarnLeft = Math.max(1, Math.round(secs))
    idleWarnTimer = setInterval(() => {
      if (idleWarnLeft > 1) idleWarnLeft -= 1
      else idleClearWarn()
    }, 1000)
  }
  function idlePoke () { try { idleWatch && idleWatch.poke() } catch (e) {} }
  // Disconnect button + Sleep timer (lib/sleepTimer.js): the ⏻ pill in the
  // header opens a row with "Disconnect now" and the sleep choices. A take
  // being recorded is stopped and saved before the page leaves.
  let leaveOpen = false
  let sleepMin = 0
  let sleepLeft = 0
  let sleepWarnLeft = 0
  let leaving = false
  const sleepTimer = createSleepTimer({
    onTick: (s, m) => {
      sleepLeft = s
      sleepMin = m
      if (sleepWarnLeft > 0) sleepWarnLeft = Math.max(1, Math.round(s))
    },
    onWarn: (s) => {
      sleepWarnLeft = s
      announce(`Sleep timer: disconnecting in ${sleepLeftSpoken(s)}. Press Keep listening to stay.`, { urgent: true })
    },
    onFire: () => { sleepWarnLeft = 0; disconnectNow('sleep') },
  })
  function setSleep (min) {
    sleepWarnLeft = 0
    if (min > 0) sleepTimer.start(min); else sleepTimer.stop()
    announce(min > 0 ? `Sleep timer set: disconnecting in ${min} minutes.` : 'Sleep timer off.')
  }
  function keepListening () {
    sleepWarnLeft = 0
    sleepTimer.keepListening()
    announce(`Sleep timer set again: ${sleepMin} minutes.`)
  }
  function disconnectNow (why = 'self') {
    if (leaving) return
    leaving = true
    leaveOpen = false
    announce('Disconnecting.', { urgent: true })
    let wait = 0
    try { if (isRecording) { toggleRecording(); wait = 2500 } } catch (e) {}
    setTimeout(() => leaveReceiver(why), wait)
  }

  // ── Chat ─────────────────────────────────────────────────────────────────
  let chatSocket = null
  let chatMessages = []
  let chatInput = ''
  // The message being answered ({ parsed, snippet }) or null — see lib/chatReply.js.
  let replyingTo = null
  let chatInputEl
  $: threadedChat = threadMessages(chatMessages)
  let username = ''
  let chatConnected = false
  let chatScroller

  // ── Bookmarks ────────────────────────────────────────────────────────────
  let bookmarks = []
  let newBookmarkName = ''
  let transferMode = null      // null | 'export' | 'import'
  let exportText = ''
  let exportQr = ''
  let exportQrError = ''
  let importText = ''
  let importResult = ''

  // ── S-meter ──────────────────────────────────────────────────────────────
  // Logical drawing space is 300x40, matching App__digital_smeter_.svelte's
  // geometry exactly; the canvas is scaled to the container width and to
  // devicePixelRatio so it stays sharp on a phone instead of overflowing.
  const SM_W = 300, SM_H = 40
  let smeterCanvas
  let smeterRaf = null

  // ═══════════════════════════════════════════════════════════════════════
  // Lifecycle
  // ═══════════════════════════════════════════════════════════════════════
  // Safari throws on any localStorage access when "Block All Cookies" is set,
  // and older iOS private-browsing modes throw on write. An uncaught throw here
  // would abort onMount and strand the page on "Connecting…", so every access
  // goes through these.
  function lsGet (key, dflt = '') {
    try { return localStorage.getItem(key) ?? dflt } catch (e) { return dflt }
  }
  function lsSet (key, value) {
    try { localStorage.setItem(key, value); return true } catch (e) { return false }
  }

  // Other receivers of this station, for the header buttons; null (nothing
  // shown) on a one-receiver station. See lib/receivers.js.
  let receiverPicker = null
  loadReceivers().then((p) => { receiverPicker = p })
  // Re-read every 15 s: a stopped receiver drops out of the proxy's list.
  setInterval(() => loadReceivers().then((p) => { receiverPicker = p }), 15000)

  // The admin's waterfall message (admin panel → Waterfall Message), read from
  // this receiver's /wf-message.json every 5 s like the main page. There is no
  // waterfall here, so "banner" shows the bar and every other choice (ticker,
  // written into the waterfall) a ticker strip; with "reduce motion" the strip
  // is the still bar. Screen readers hear a new or changed message once.
  let stationMsg = '', stationMsgColor = '#ffffff', stationMsgDisplay = 'banner', stationMsgSaid = ''
  const stillMotion = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches
  async function pollStationMsg () {
    try {
      const r = await fetch(withRx('/wf-message.json?_=' + Date.now()), { cache: 'no-store' })
      if (!r.ok) { stationMsg = ''; return }
      const d = await r.json()
      stationMsg = String(d.text || '').trim()
      stationMsgColor = d.color || '#ffffff'
      stationMsgDisplay = String(d.display || 'banner')
    } catch (_) { stationMsg = '' }
  }
  pollStationMsg()
  setInterval(pollStationMsg, 5000)
  $: stationMsgTicker = !!stationMsg && !stillMotion && stationMsgDisplay !== 'banner'
  $: stationMsgBar = !!stationMsg && (!stationMsgTicker || stationMsgDisplay.startsWith('banner'))
  $: if (stationMsg !== stationMsgSaid) {
    stationMsgSaid = stationMsg
    if (stationMsg) announce('Station message: ' + stationMsg)
  }

  onMount(async () => {
    username = lsGet('chatusername')
    // No name box here: the name/callsign is the one the listener saved in
    // the extended view (same address, same "chatusername"), or in this
    // page's chat. Sent with the audio connection, so a /mobile listener
    // appears with it in the users list and on the waterfall labels too;
    // the server drops placeholders ("anonymous1234") and invalid names.
    audio.setIdentity(username)
    bookmarks = BM.load()

    try {
      settings = await initBackend()
    } catch (e) {
      status = 'error'
      // A refusal (per-IP limit) is not a fault the listener can wait out, so
      // say what it was and what would actually help. audio.js does not retry
      // this one — see ConnectionRefused in refused.js.
      errorMsg = (e && e.name === 'ConnectionRefused')
        ? `The receiver refused the connection: ${e.reason || e.message}. Everyone sharing your internet connection counts as one address — close other tabs on this receiver and reload.`
        : (e && e.message) ? e.message : 'Could not connect to the receiver'
      return
    }

    myId = audio.clientId ?? null
    // Receiver defaults first, then anything the URL carries — that query
    // string is how the extended view hands its tuning over (and how a reload
    // of this page gets back to where it was).  retune() clamps it to the
    // receiver's coverage, so a stale or out-of-range link cannot strand the
    // page off the band.
    frequency = settings.defaults?.frequency ?? coverage(settings)[0]
    mode = normaliseServerMode(settings.defaults?.modulation) || 'USB'
    // Listener's own last volume, else the receiver's [input.defaults] volume.
    volume = initialVolume(settings.defaults?.volume)
    const urlTuning = parseUrlTuning()
    if (urlTuning.frequency !== undefined) {
      frequency = urlTuning.frequency
      // An explicit, selectable mode from the link wins; otherwise the band
      // plan in bands-config.js decides, the same way a band button does.
      // Falling back to the receiver default instead would land, say, a
      // broadcast frequency in USB.
      mode = urlTuning.mode || bandDefaultModeFor(frequency) || mode
    } else if (urlTuning.mode) {
      mode = urlTuning.mode
    }
    // Seed the band tracker at the frequency we are opening on, so the first
    // retune() sees no change and leaves the mode decided above alone. Without
    // this it would look like a move into a new band and overwrite it.
    checkBandAndSetMode(frequency, false)

    status = (await resumeAudio()) ? 'running' : 'needs-gesture'

    // Self-correct: the context can start slightly after resumeAudio() gave up
    // (or later, from audio.js's own gesture listener). Follow the real state
    // rather than trusting that one snapshot, so the page can never sit showing
    // "Tap to start" while audio is already playing.
    watchAudioState()

    applyVolume()
    // Applied at startup so the control and the engine agree from the first
    // frame. The default is preset 1 while audio.js's constructor sits at
    // preset 0, so leaving this unsent would show "0.5 s" on a page actually
    // running at 0.25 s. Ordering is not delicate — the worklet node is built
    // lazily on the first PCM frame and reads these values then, and a later
    // change is posted to it as a 'config' message, so either side of
    // retune() works.
    applyBuffer()
    retune()

    audio.onConnectionChange = (state) => {
      if (audioLinkTimer) { clearTimeout(audioLinkTimer); audioLinkTimer = null }
      if (state !== 'connected') {
        try { idleWatch && idleWatch.stop() } catch (e) {}
        idleClearWarn()
      }
      if (state === 'refused') {
        // A kick shows nothing: the sysop ended the session, the page simply
        // stops. A per-IP refusal gets a banner, because that one the
        // listener can act on, and so does the Time Limiter's close, so the
        // listener knows they can connect again.
        refusedReason = audio.refusedReason || 'too many connections from your address'
        if (audio.idleTimedOut) {
          idleClosedReason = audio.refusedReason || 'no activity for too long'
          audioLink = 'idle'
          return
        }
        audioLink = audio.kicked ? 'kicked' : 'refused'
        return
      }
      // Every other non-connected state is a drop, and a drop is the end of
      // the session: audio.js does not reopen the socket, so the banner says
      // what to do rather than promising a reconnect that is not coming.
      audioLink = (state === 'connected') ? 'connected' : 'lost'
    }

    // Time Limiter: report real use of the page to the receiver.
    idleWatch = startIdleWatch(audio, { onWarn: idleShowWarn, onClear: idleClearWarn })

    startUsersPoll()
    startDiagPoll()
    connectChat()
    openWhoAmIChannel()
    await tick()
    startSmeter()
  })

  onDestroy(() => {
    if (usersTimer) clearInterval(usersTimer)
    if (diagTimer) clearInterval(diagTimer)
    if (audioLinkTimer) clearTimeout(audioLinkTimer)
    idleClearWarn()
    sleepTimer.stop()
    try { idleWatch && idleWatch.stop() } catch (e) {}
    if (smeterRaf) cancelAnimationFrame(smeterRaf)
    try { chatSocket && chatSocket.close() } catch (e) {}
    try { whoChannel && whoChannel.close() } catch (e) {}
    divStopPoll()
    try { audio.onConnectionChange = null } catch (e) {}
    try { audio.stopDiversity() } catch (e) {}
    try { audio.stop() } catch (e) {}
  })

  // users.html, opened in its own tab, asks over a BroadcastChannel which of
  // the listed sessions belongs to the person reading it, so it can mark that
  // row "you". We hold a session too, so we answer the same way the desktop
  // app does — otherwise someone listening here sees an unmarked list.
  let whoChannel = null

  function openWhoAmIChannel () {
    if (typeof BroadcastChannel === 'undefined') return
    try {
      whoChannel = new BroadcastChannel('phantomsdr')
      whoChannel.addEventListener('message', (e) => {
        const d = e.data
        if (!d || d.type !== 'phantomsdr-hello') return
        const id = audio.clientId ?? myId
        if (!id) return  // no id yet; the next question gets a real answer
        try { whoChannel.postMessage({ type: 'phantomsdr-me', id: String(id) }) } catch (err) {}
      })
    } catch (e) {
      whoChannel = null
    }
  }

  async function handleStart () {
    const ok = await resumeAudio()
    if (ok) {
      status = 'running'
      await tick()
      startSmeter()
    }
    // If it did not take effect immediately, watchAudioState() below will pick
    // it up as soon as the context reports 'running'.
  }

  /** Track the AudioContext's real state for the life of the page. */
  function watchAudioState () {
    const ctx = audio.audioCtx
    if (!ctx) return
    const sync = async () => {
      if (ctx.state === 'running' && status !== 'running') {
        status = 'running'
        await tick()
        startSmeter()
      } else if (ctx.state !== 'running' && status === 'running') {
        status = 'needs-gesture'
      }
    }
    // standardized-audio-context exposes onstatechange; guard anyway.
    try { ctx.onstatechange = sync } catch (e) {}
    sync()
  }

  /**
   * Map a server-side mode name to one of ours.
   *
   * Two vocabularies arrive here. settings.defaults.modulation comes from the
   * config file, while /users reports AudioClient::get_mode_str() (signal.cpp),
   * which is lowercase and much coarser: only usb/lsb/am/fm/am-s/iq. CW is
   * carried as a plain sideband server-side, so a CW listener shows as "usb" —
   * that is the server's view, and there is nothing finer to recover.
   * Returns null when there is no sensible mapping, meaning "leave mode alone".
   */
  function normaliseServerMode (m) {
    if (!m) return null
    const up = String(m).toUpperCase()
    if (up === 'CWL') return 'CW-L'
    if (up === 'CWU' || up === 'CW-U') return 'CW'   // KiwiSDR / UberSDR link spelling
    if (up === 'AM-ENV') return 'AM'
    if (up === 'AM-S') return 'QUAM'   // AM stereo == C-QUAM
    if (up === 'IQ') return null
    return MODES.includes(up) ? up : null
  }

  // ═══════════════════════════════════════════════════════════════════════
  // Carrying the tuning between the two mobile views
  // ═══════════════════════════════════════════════════════════════════════
  // This page and App.svelte's extended mobile layout are separate bundles on
  // separate URLs, so switching between them is a full page load and each side
  // would otherwise start at the receiver's default frequency.  Both now pass
  // the current frequency and mode in the query string — the same
  // ?frequency=<Hz>&modulation=<MODE> pair App.svelte has always accepted (see
  // parseLink in lib/storage.js).
  //
  // Parsed here with URLSearchParams rather than by importing lib/storage.js:
  // that would pull qs + is-number into this deliberately small bundle for the
  // sake of two values.

  /** Read ?frequency / ?modulation. Returns {} when absent or unusable. */
  function parseUrlTuning () {
    const out = {}
    try {
      const q = new URLSearchParams(location.search)
      const hz = parseFloat(q.get('frequency'))
      if (Number.isFinite(hz) && hz > 0) out.frequency = Math.round(hz)
      const m = normaliseServerMode(q.get('modulation'))
      if (m) out.mode = m
    } catch (e) {
      // Malformed query string — fall back to the receiver defaults.
    }
    return out
  }

  /** Keep the address bar on the current frequency, so a reload or a bookmark
   *  of this page comes back to it instead of the receiver default.  No history
   *  entry: replaceState, or every tap of the step buttons would add one and
   *  the back button would walk through them. */
  function syncUrl () {
    if (!settings) return
    try {
      const q = new URLSearchParams(location.search)
      q.set('frequency', String(frequency))
      q.set('modulation', mode)
      history.replaceState(null, '', `${location.pathname}?${q}`)
    } catch (e) {
      // History API unavailable (or a file:// origin) — tuning still works.
    }
  }

  /** Query string for a link to the other view, carrying the current tuning.
   *  hz and m are passed in rather than read from the outer scope so that the
   *  reactive statements below re-run when the tuning changes — a bare
   *  tuningQuery() in the markup would be evaluated once and freeze the link
   *  at the frequency the page opened on. */
  function tuningQuery (extra, hz, m) {
    const q = new URLSearchParams(extra)
    q.set('frequency', String(hz))
    q.set('modulation', m)
    if (rx) q.set('rx', rx)
    return q.toString()
  }

  $: extendedViewHref = `/?${tuningQuery('', frequency, mode)}`
  $: desktopViewHref = `/?${tuningQuery('desktop=1', frequency, mode)}`

  // ═══════════════════════════════════════════════════════════════════════
  // Tuning
  // ═══════════════════════════════════════════════════════════════════════
  // The band plan follows the dial, not just the band buttons.
  //
  // Port of waterfall.js's checkBandAndSetMode(), which the desktop runs on
  // every retune: the mode bands-config.js declares takes effect whenever the
  // dial moves into a different band OR a different mode segment of the same
  // band, and within one segment your own choice sticks. This page has no
  // waterfall, so nothing was doing it — typing a frequency kept whatever mode
  // was selected, while the band buttons (which set the mode themselves) did
  // the right thing.
  let bandTrackBand = null // the band we were last in, or null when outside
  let bandTrackMode = null // its segment mode, in bands-config's own dialect

  /**
   * @param apply false only seeds the tracker — used at start-up so an
   *              explicit mode from the URL is not immediately overwritten.
   */
  function checkBandAndSetMode (freqHz, apply = true) {
    const newBand = bandAt(freqHz)
    const newMode = newBand ? bandPlanMode(newBand, freqHz) : null

    const changed =
      newBand !== bandTrackBand || (newBand && newMode !== bandTrackMode)
    bandTrackBand = newBand
    bandTrackMode = newMode
    if (!changed || !apply || !newBand || !newMode) return

    // Out of every defined band the mode is left alone, exactly as the
    // desktop does — it publishes 'outOfBand' there, which no one acts on.
    const m = selectableMode(newMode)
    if (!m) return
    // RADE owns the receiver while it runs, the way a decoder does on the
    // desktop: moving the dial must not drop it back to a listening mode.
    if (isRadeMode(mode) || mode === 'NORA2' || mode === 'MOND' || mode === 'PACE') return
    mode = m
  }

  function retune (keepMode = false) {
    if (!settings) return
    const [lo, hi] = coverage(settings)
    frequency = Math.min(Math.max(frequency, lo), hi)
    // Tracked even when not applied, or the next move inside the same segment
    // would be read as a change and override the mode after all.
    checkBandAndSetMode(frequency, !keepMode)
    tune(audio, frequency, mode, settings)
    syncUrl()
  }

  /**
   * @param explicitMode a mode chosen by the operator or handed over by a
   *        bookmark, another listener or a shared link. It wins over the band
   *        plan, the same way a mode button does on the desktop.
   */
  function setFrequency (hz, explicitMode = null) {
    frequency = Math.round(hz)
    if (explicitMode) mode = explicitMode
    retune(!!explicitMode)
  }

  // Screen readers say the button's name on a tap, not the new frequency.
  let nudgeTimer = null
  function nudge (dir) {
    setFrequency(frequency + dir * tuneStep)
    if (nudgeTimer) clearTimeout(nudgeTimer)
    nudgeTimer = setTimeout(() => announce(`${(frequency / 1000).toFixed(2)} kilohertz`), 500)
  }

  /** Snap to the nearest whole kHz, so the readout's decimals go to .00. */
  function snapToKHz () {
    setFrequency(Math.round(frequency / 1000) * 1000)
  }

  function setMode (m) {
    // RADE2/RADEL/RADEU are ordinary sideband modes plus the sidecar decoder,
    // so the decoder is torn down whenever we leave one (mirrors
    // _radeDeactivate) — also between two of them, since RADE2 runs another
    // pipeline and a second start would leave the first socket open.
    const wasRade = isRadeMode(mode)
    const isRade = isRadeMode(m)

    mode = m
    retune()
    voiceDecodersFor(wasRade, m)
  }

  // Start or stop the RADE / NORA V2 / Mondrian / PACE V1 decoders for mode m.
  function voiceDecodersFor (wasRade, m) {
    if (wasRade) stopRade()
    if (isRadeMode(m)) startRade(m === 'RADEL' ? 'LSB' : 'USB', m === 'RADE2' ? 2 : 1)
    const noraWanted = m === 'NORA2' ? 'nora2' : m === 'MOND' ? 'mondrian' : m === 'PACE' ? 'pace' : ''
    if (noraEnabled && noraWanted !== noraKind) stopNora()
    if (noraWanted && !noraEnabled) startNora(noraWanted)
  }

  function isRadeMode (m) { return m === 'RADE2' || m === 'RADEL' || m === 'RADEU' }

  /** Focus + select the frequency field as soon as it appears, so tapping the
   *  readout goes straight to typing. An action rather than the autofocus
   *  attribute, which Svelte flags for accessibility. */
  function focusOnMount (node) {
    node.focus()
    node.select()
  }

  function beginFreqEdit () {
    freqEditValue = (frequency / 1000).toFixed(3).replace(/0+$/, '').replace(/\.$/, '')
    freqEditing = true
  }

  function commitFreqEdit () {
    const khz = parseFloat(freqEditValue.replace(',', '.'))
    if (Number.isFinite(khz)) setFrequency(khz * 1000)
    freqEditing = false
  }

  $: freqDisplay = (frequency / 1000).toFixed(2)

  // ═══════════════════════════════════════════════════════════════════════
  // Bands — the publishBand '1' and '2' entries from bands-config.js, in file
  // order. '1' is the amateur allocations, '2' the broadcast ones; everything
  // else (publishBand '') is a spacer or an unpublished range.
  //
  // Still no ITU-region or coverage filtering — the list is the file's own.
  // The name guard is belt-and-braces: every publishBand 1/2 entry currently
  // has a name, so it drops nothing today, but an unnamed one would render as
  // a blank button.
  // ═══════════════════════════════════════════════════════════════════════
  /** App.svelte's verifyRegion(): ITU 123 is all-regions, otherwise it must
   *  match this site's region. */
  function verifyRegion (ITU) {
    if (ITU === 123) return true
    return ITU === siteInfo.siteRegion
  }

  /** App.svelte's printBandButton(). Note it deliberately tests only endFreq
   *  against the receiver's declared span, and reads that span from
   *  site_information.json rather than the live /audio settings — keeping the
   *  mobile list identical to the desktop's. */
  function printBandButton (startFreq, endFreq, publish) {
    if (!publish) return false
    const base = Number(siteInfo.siteSDRBaseFrequency) || 0
    const bandwidth = Number(siteInfo.siteSDRBandwidth) || 0
    return endFreq >= base && endFreq <= base + bandwidth
  }

  function bandGroup (publish) {
    return ALL_BANDS.filter(
      (b) =>
        b.name &&
        b.publishBand === publish &&
        verifyRegion(b.ITU) &&
        printBandButton(b.startFreq, b.endFreq, b.publishBand)
    )
  }

  // Grouped exactly as App.svelte lays them out: one grid of every
  // publishBand 1 entry, then a divider, then every publishBand 2 entry —
  // each group in bands-config.js file order, both gated on region + coverage.
  $: bandsAmateur   = bandGroup('1')
  $: bandsBroadcast = bandGroup('2')

  /**
   * The mode bands-config.js declares for a given frequency.
   *
   * A band's `modes` array is a BAND PLAN: each entry covers its own
   * sub-range, so the right mode depends on where inside the band you land —
   * 630m, for example, is CW from 472.000 to 474.000 and USB from 474.100 up,
   * and its own initFreq of 474.200 falls in the USB segment. Taking modes[0]
   * would call that CW. Port of App.svelte's _bandDefaultMode(): walk the
   * segments for the one containing the frequency, falling back to the first.
   */
  function bandPlanMode (band, freqHz) {
    if (!band.modes || !band.modes.length) return null
    let segMode = band.modes[0].mode
    for (const seg of band.modes) {
      if (freqHz >= seg.startFreq && freqHz <= seg.endFreq) {
        segMode = seg.mode
        break
      }
    }
    return segMode
  }

  /**
   * The bands-config.js mode for a bare frequency — the same lookup
   * goToBand() does, but starting from a frequency instead of a band button.
   * Region-gated exactly like App.svelte's _bandDefaultMode(): ITU 123 is
   * all-regions, anything else must match this site.
   *
   * Used when a link hands us a frequency without a mode we can select, so
   * the band plan decides rather than whatever this page happened to start
   * on. Returns null when no band covers the frequency, meaning "leave the
   * mode alone".
   */
  function bandDefaultModeFor (freqHz) {
    const b = bandAt(freqHz)
    return b ? selectableMode(bandPlanMode(b, freqHz)) : null
  }

  /** The region-gated band covering a frequency, or null when outside them
   *  all. ITU 123 is all-regions; anything else must match this site. */
  function bandAt (freqHz) {
    return ALL_BANDS.find(
      (b) => verifyRegion(b.ITU) && freqHz >= b.startFreq && freqHz <= b.endFreq
    ) || null
  }

  /** A bands-config mode translated to one this page can select — it writes
   *  CW as 'CW-U' and marks data segments 'DIGITAL'. Null if unusable. */
  function selectableMode (planned) {
    if (!planned) return null
    const m = planned === 'CW-U' ? 'CW' : planned
    return MODES.includes(m) ? m : null
  }

  function goToBand (band) {
    const init = parseFloat(band.initFreq)
    const target = Number.isFinite(init) && init > 0
      ? init
      : (band.startFreq + band.endFreq) / 2

    const wanted = selectableMode(bandPlanMode(band, target))
    if (band.stepi) tuneStep = nearestStep(band.stepi)
    // Passed explicitly rather than left to the band plan: identical result,
    // but it cannot be second-guessed if the button and the plan ever differ.
    setFrequency(target, wanted)
  }

  function nearestStep (s) {
    return TUNE_STEPS.reduce((a, b) => (Math.abs(b - s) < Math.abs(a - s) ? b : a))
  }

  // ═══════════════════════════════════════════════════════════════════════
  // Audio controls
  // ═══════════════════════════════════════════════════════════════════════
  function applyVolume () {
    // Same curve as App.svelte's handleVolumeChange (lib/volume.js).
    audio.setGain(volumeToGain(volume))
  }

  // The slider itself: remembered for this listener's next visit.
  function onVolumeInput () {
    saveVolume(volume)
    applyVolume()
  }

  /**
   * Silence the speaker without touching the volume setting.
   *
   * setMute() gates playback in the browser (audio.js playAudio) and also
   * tells the server, though the server only records the flag — the stream
   * keeps arriving and the decoders keep running, so the S-meter stays live
   * and unmuting is instant. It is not a way to save bandwidth.
   */
  function toggleMute () {
    muted = !muted
    audio.setMute(muted)
  }

  function applySquelch () {
    audio.setSquelch(squelchEnable)
    audio.setSquelchThreshold(squelch)
  }

  // FM switches the squelch on by itself, as on the main page. With no
  // waterfall here, an empty channel is told by its FM hiss (audio.js
  // getFmHiss: share of sample-to-sample energy, about 1.9 on an empty 2 m
  // channel, 0.5-1.0 under a carrier). Quiet for 1.5 s -> SQ at power + 2 dB,
  // as the SQ button sets it; a station on frequency keeps it on but open
  // until the channel goes quiet (2 minutes at most). Another mode switches
  // it off again unless SQ or its slider was touched.
  let fmSqTimer = null
  let fmSqOn = false
  let fmSqTries = 0
  let fmSqQuiet = 0
  let fmPrevMode = null
  function fmSqCancel () {
    if (fmSqTimer) clearTimeout(fmSqTimer)
    fmSqTimer = null
    fmSqOn = false
  }
  function fmSqStep () {
    fmSqTimer = null
    if (mode !== 'FM' || !audio) return
    if (squelchEnable && !fmSqOn) return
    const p = audio.getPowerDb()
    const h = typeof audio.getFmHiss === 'function' ? audio.getFmHiss() : null
    fmSqQuiet = h && h.share >= 1.7 ? fmSqQuiet + 1 : 0
    if (Number.isFinite(p) && fmSqQuiet >= 3) {
      squelch = Math.min(0, Math.max(-120, Math.round(p) + 2))
      squelchEnable = true
      fmSqOn = true
      applySquelch()
      return
    }
    if (h && h.share < 1.7 && !squelchEnable && Number.isFinite(p)) {
      // a station: on, but open below it
      squelch = Math.min(0, Math.max(-120, Math.round(p) - 30))
      squelchEnable = true
      fmSqOn = true
      applySquelch()
    }
    if (++fmSqTries < 240) fmSqTimer = setTimeout(fmSqStep, 500)
  }
  function fmAutoSquelch (m) {
    const prev = fmPrevMode
    fmPrevMode = m
    if (m === prev) return
    if (m === 'FM') {
      if (squelchEnable) return
      if (fmSqTimer) clearTimeout(fmSqTimer)
      fmSqTries = 0
      fmSqQuiet = 0
      fmSqTimer = setTimeout(fmSqStep, 1200)
    } else if (prev === 'FM') {
      if (fmSqTimer) clearTimeout(fmSqTimer)
      fmSqTimer = null
      if (fmSqOn && squelchEnable) { squelchEnable = false; applySquelch() }
      fmSqOn = false
    }
  }
  $: fmAutoSquelch(mode)
  function squelchSliderMoved () {
    if (fmSqTimer) { clearTimeout(fmSqTimer); fmSqTimer = null }
    applySquelch()
  }

  function toggleSquelch () {
    fmSqCancel()
    // Same one-click behaviour as the desktop SQ button: each click flips the
    // squelch and re-measures the floor, so you tap it on a quiet frequency.
    squelchEnable = !squelchEnable
    squelch = Math.min(0, Math.max(-120, Math.round(audio.getPowerDb()) + 2))
    applySquelch()
  }

  function applyAiStrength () {
    audio.setAiNoiseReductionMix(aiStrength / 100)
  }

  async function toggleAi () {
    if (aiLoading) return
    const want = !aiEnabled
    aiEnabled = want
    aiLoading = want
    if (want) applyAiStrength()
    const ok = await audio.enableAiNoiseReduction(want)
    aiLoading = false
    if (want && !ok) aiEnabled = false
  }

  function startDiagPoll () {
    if (!DIAG_ON) return
    const read = () => {
      try {
        diag = audio.getPlaybackDiagnostics ? audio.getPlaybackDiagnostics() : null
      } catch (e) {
        diag = null
      }
    }
    read()
    diagTimer = setInterval(read, 1000)
  }

  function stepBuffer () {
    // Desktop's button walks one preset up per tap and wraps at the top.
    bufferStep = (bufferStep + 1) % BUFFER_PRESETS.length
    applyBuffer()
  }

  function applyBuffer () {
    const [limit, threshold] = BUFFER_PRESETS[bufferStep] || BUFFER_PRESETS[1]
    audio.setAudioBufferDelay(limit, threshold)
  }

  // ═══════════════════════════════════════════════════════════════════════
  // Recording
  // ═══════════════════════════════════════════════════════════════════════
  function toggleRecording () {
    recordError = ''
    if (!isRecording) {
      try {
        audio.startRecording()
        isRecording = true
      } catch (e) {
        recordError = 'Recording is not supported by this browser.'
      }
      return
    }

    // Download from the recorder's own onstop, not straight after stop():
    // stop() flushes one final ondataavailable asynchronously, so downloading
    // immediately can drop the last chunk.
    try {
      if (audio.mediaRecorder) {
        audio.mediaRecorder.onstop = () => {
          try { audio.downloadRecording() } catch (e) {
            recordError = 'Could not save the recording.'
          }
        }
      }
      audio.stopRecording()
    } catch (e) {
      recordError = 'Could not stop the recording.'
    }
    isRecording = false
  }

  // ═══════════════════════════════════════════════════════════════════════
  // RADE
  // ═══════════════════════════════════════════════════════════════════════
  function startRade (sideband, version) {
    radeVersion = version === 2 ? 2 : 1
    radeError = ''
    radeEnabled = true
    radeConnected = false
    radeSynced = false
    radeSnr = null
    audio.setRADECallback((event) => {
      if (!event) return
      if (event.type === 'status') {
        radeConnected = !!event.connected
        if (!radeConnected) { radeSynced = false; radeSnr = null }
      } else if (event.type === 'error') {
        radeConnected = false
        const m = String(event.msg || '')
        radeError = /^RADE sidecar unreachable/.test(m) ? '' : m
      } else {
        if ('synced' in event) radeSynced = !!event.synced
        if ('snr' in event) radeSnr = event.snr
        radeMistune = radeVersion === 2 && !radeSynced && Date.now() >= radeMistuneHoldUntil
          ? Math.sign(Number(event.mistune) || 0) : 0
        dvAutoRadeHint(radeMistune, radeSynced)
      }
    })
    audio.setRADEDecoding(true, sideband, undefined, radeVersion)
  }

  function stopRade () {
    radeEnabled = false
    radeConnected = false
    radeSynced = false
    radeSnr = null
    radeMistune = 0
    try { audio.setRADEDecoding(false) } catch (e) {}
    try { audio.setRADECallback(null) } catch (e) {}
  }

  // ═══════════════════════════════════════════════════════════════════════
  // Users — plain HTTP poll of the endpoint the server already exposes.
  // ═══════════════════════════════════════════════════════════════════════
  async function fetchUsers () {
    try {
      const res = await fetch(withRx('/users'), { cache: 'no-store' })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      const data = await res.json()
      users = Array.isArray(data.users) ? data.users : []
      usersError = ''
    } catch (e) {
      usersError = 'Could not load the user list.'
    }
  }

  function startUsersPoll () {
    fetchUsers()
    usersTimer = setInterval(fetchUsers, 5000)
  }

  // The mode that hears what that listener hears: their digital voice decoder
  // (reported as "NORA V2", "Mondrian", "PACE V1", "RADE V2", "RADE") is a mode of its
  // own here; otherwise their server mode.
  function followMode (u) {
    const dec = String(u.decoder || '').toUpperCase()
    if (dec === 'NORA V2') return 'NORA2'
    if (dec === 'MONDRIAN') return 'MOND'
    if (dec === 'PACE V1') return 'PACE'
    if (dec === 'RADE V2') return 'RADE2'
    if (dec === 'RADE') return String(u.mode || '').toLowerCase() === 'lsb' ? 'RADEL' : 'RADEU'
    return normaliseServerMode(u.mode)
  }

  function tuneToUser (u) {
    // What the other listener is actually using wins over the band plan —
    // the point of the button is to hear what they hear.
    const prev = mode
    setFrequency(Number(u.freq_hz), followMode(u))
    if (mode !== prev) voiceDecodersFor(isRadeMode(prev), mode)
    announce(`${(frequency / 1000).toFixed(2)} kilohertz, ${modeSpoken(mode)}`)
  }

  function modeSpoken (m) {
    return m === 'NORA2' ? 'NORA V2' : m === 'MOND' ? 'Mondrian' : m === 'PACE' ? 'PACE V1' : m === 'RADE2' ? 'RADE V2'
      : m === 'RADEL' ? 'RADE V1 lower sideband' : m === 'RADEU' ? 'RADE V1 upper sideband' : m
  }

  function followLabel (u) {
    return `Follow ${u.name || u.geo || 'listener'}, ${Number(u.freq_khz).toFixed(2)} kilohertz, ` +
      `${u.decoder ? u.decoder : String(u.mode || '').toUpperCase()}`
  }

  /** Our own row, so the list can mark it. */
  // Our own signal-protocol UUID, used to mark our row in the /users list.
  //
  // NOT a `$:` statement: `audio` is an imported binding, which Svelte does not
  // track as a reactive dependency, so the block would run once at component
  // init — before initBackend() resolves and before clientId exists — and stay
  // null forever. Assigned explicitly in onMount instead, once settings have
  // arrived. Same id the server puts in /users (websocket.cpp / events.cpp).
  let myId = null

  // ═══════════════════════════════════════════════════════════════════════
  // Chat — same wire protocol as the desktop: send JSON, receive plain text.
  // ═══════════════════════════════════════════════════════════════════════
  function connectChat () {
    try {
      chatSocket = new WebSocket(window.location.origin.replace(/^http/, 'ws') + withRx('/chat'))
    } catch (e) {
      return
    }
    chatSocket.onopen = () => { chatConnected = true }
    chatSocket.onclose = () => { chatConnected = false }
    chatSocket.onerror = () => { chatConnected = false }
    chatSocket.onmessage = (event) => {
      const data = String(event.data).trim()

      if (data.startsWith('Chat history:')) {
        const history = data.replace('Chat history:\n', '').trim()
        chatMessages = history
          ? history.split('\n').map((line, i) => ({ id: `h${i}`, text: line.trim() }))
          : []
      } else if (data.startsWith('__CHAT_DELETE__:')) {
        const gone = data.slice('__CHAT_DELETE__:'.length).trim()
        chatMessages = chatMessages.filter((m) => m.text !== gone)
        return
      } else {
        const msg = { id: `m${Date.now()}${Math.random()}`, text: data }
        chatMessages = [...chatMessages, msg]
        // A reply lands under the message it answers, not at the bottom.
        const p = parseChatLine(data)
        if (p && splitReply(p.body).replyTo) { scrollChatTo(msg.id); return }
      }
      scrollChat()
    }
  }

  async function scrollChat () {
    await tick()
    if (chatScroller) chatScroller.scrollTop = chatScroller.scrollHeight
  }

  // Scroll the message list (not the page) until this message is visible.
  async function scrollChatTo (id) {
    await tick()
    if (!chatScroller) return
    const el = chatScroller.querySelector(`[data-chat-id="${id}"]`)
    if (!el) return
    const box = chatScroller.getBoundingClientRect()
    const r = el.getBoundingClientRect()
    if (r.bottom > box.bottom) chatScroller.scrollTop += r.bottom - box.bottom + 6
    else if (r.top < box.top) chatScroller.scrollTop -= box.top - r.top + 6
  }

  function startReply (text) {
    const parsed = parseChatLine(text)
    if (!parsed) return
    replyingTo = { parsed, snippet: replySnippet(parsed.body, 40) }
    if (chatInputEl) chatInputEl.focus()
  }

  function sendChat () {
    const text = chatInput.trim()
    if (!text || !username.trim()) return
    if (!chatSocket || chatSocket.readyState !== WebSocket.OPEN) return
    const marker = replyingTo ? replyMarker(replyingTo.parsed) : ''
    chatSocket.send(JSON.stringify({ cmd: 'chat', message: marker + text, username }))
    chatInput = ''
    replyingTo = null
  }

  function saveUsername () {
    lsSet('chatusername', username)
    audio.setIdentity(username)
  }

  function shareFrequency () {
    chatInput = `${chatInput} [FREQ:${Math.round(frequency)}:${mode}]`.trim()
  }

  /** Split a message into text and [FREQ:hz:MODE] tokens so they can be tapped. */
  function chatParts (text) {
    const out = []
    const re = /\[FREQ:(\d+):([A-Z-]+)\]/g
    let last = 0, m
    while ((m = re.exec(text)) !== null) {
      if (m.index > last) out.push({ t: 'text', v: text.slice(last, m.index) })
      out.push({ t: 'freq', hz: Number(m[1]), mode: m[2], v: `${(Number(m[1]) / 1000).toFixed(2)} kHz ${m[2]}` })
      last = m.index + m[0].length
    }
    if (last < text.length) out.push({ t: 'text', v: text.slice(last) })
    return out
  }

  function tuneToShared (hz, m) {
    setFrequency(hz, normaliseServerMode(m))
  }

  // ═══════════════════════════════════════════════════════════════════════
  // Bookmarks
  // ═══════════════════════════════════════════════════════════════════════
  function addBookmark () {
    bookmarks = BM.add(bookmarks, {
      name: newBookmarkName,
      frequency,
      demodulation: mode,
      volume,
      squelch,
      squelchEnable,
      // Stored on the desktop's 1..5 scale, which is what App.svelte reads back
      // from a shared bookmark — bufferStep is the 0-based index into the same
      // five presets.
      audioBufferDelay: bufferStep + 1
    })
    BM.save(bookmarks)
    newBookmarkName = ''
  }

  function goToBookmark (b) {
    // A bookmark records the mode it was saved in; that is the operator's own
    // earlier choice, so it outranks the band plan.
    const m = normaliseServerMode(b.demodulation)
    if (Number.isFinite(Number(b.volume))) { volume = Number(b.volume); applyVolume() }
    if (Number.isFinite(Number(b.squelch))) {
      fmSqCancel()
      squelch = Number(b.squelch)
      squelchEnable = !!b.squelchEnable
      applySquelch()
    }
    setFrequency(Number(b.frequency), m)
  }

  function deleteBookmark (i) {
    bookmarks = BM.remove(bookmarks, i)
    BM.save(bookmarks)
  }

  async function openExport () {
    transferMode = 'export'
    exportQr = ''
    exportQrError = ''
    exportText = BM.exportBlob(bookmarks)

    if (BM.qrTooLarge(exportText)) {
      exportQrError = `Too many bookmarks for a scannable QR code (limit ~${BM.QR_MAX_BYTES} bytes). Use the text below.`
      return
    }
    try {
      exportQr = await BM.qrDataUrl(exportText)
    } catch (e) {
      exportQrError = 'Could not draw the QR code — use the text below.'
    }
  }

  // navigator.clipboard exists only in a SECURE CONTEXT. This page is served
  // over plain http, so on a phone it is undefined and the write throws —
  // which is why this reported a failure every time. copy-to-clipboard falls
  // back to a hidden selection plus document.execCommand("copy").
  function copyExport () {
    importResult = copy(exportText)
      ? 'Copied to clipboard.'
      : 'Copy failed — select the text and copy it manually.'
  }

  function doImport () {
    const parsed = BM.parseBlob(importText)
    if (!parsed.ok) { importResult = parsed.error; return }
    const { list, added, skipped } = BM.merge(bookmarks, parsed.list)
    bookmarks = list
    if (!BM.save(bookmarks)) {
      importResult = 'Imported, but could not be saved to this browser.'
      return
    }
    importResult = `Imported ${added} bookmark${added === 1 ? '' : 's'}` +
                   (skipped ? `, skipped ${skipped} duplicate${skipped === 1 ? '' : 's'}.` : '.')
    importText = ''
  }

  // ═══════════════════════════════════════════════════════════════════════
  // S-meter — port of drawSMeter()/setSignalStrength() from
  // App__digital_smeter_.svelte, minus the dBm/dBuV/SNR/NF readout windows.
  // ═══════════════════════════════════════════════════════════════════════
  // The bar lights up to the dBm position on its printed scale (S1 -121, S9
  // -73 dBm, 20 dB per label above), the same figure the main page's meters
  // print, so this bar reads like them (lib/sUnits.js barSegments).
  const SEGMENTS_DRAWN = 30

  // Peak hold — the PK corner at the right end of the bar, on by default, a tap switches it off or on
  // (the same switch and the same browser setting as the main page's PK
  // window): the segment of the highest level stays lit for a second, white
  // up to S9 and red above, and PK shows it as S-units ("9+20").
  let peakOn = loadPeakOn()
  const peakHold = createPeakHold()
  let peakDb = NaN
  let peakSpokenLabel = peakOn ? 'Peak hold on' : 'Peak hold off'
  function togglePeak () {
    peakOn = !peakOn
    savePeakOn(peakOn)
    peakHold.reset()
    peakDb = NaN
    peakSpokenLabel = peakOn ? 'Peak hold on' : 'Peak hold off'
  }

  function drawSMeter (activeSegments) {
    const canvas = smeterCanvas
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Fit the logical 300x40 drawing into the element's real pixel size.
    const dpr = window.devicePixelRatio || 1
    const cssW = canvas.clientWidth || SM_W
    const cssH = cssW * (SM_H / SM_W)
    if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
      canvas.width = Math.round(cssW * dpr)
      canvas.height = Math.round(cssH * dpr)
      canvas.style.height = `${cssH}px`
    }
    const scale = (cssW / SM_W) * dpr
    ctx.setTransform(scale, 0, 0, scale, 0, 0)
    ctx.clearRect(0, 0, SM_W, SM_H)

    const segmentWidth = 6
    const segmentGap = 3
    const segmentHeight = 8
    const lineY = 15
    const labelY = 25
    const tickHeight = 5
    const longTickHeight = 5
    const s9Position = SM_W / 2

    ctx.strokeStyle = '#a7e6fe'
    ctx.lineWidth = 2
    ctx.beginPath()
    ctx.moveTo(0, lineY)
    ctx.lineTo(s9Position, lineY)
    ctx.stroke()

    ctx.strokeStyle = '#ed1c24'
    ctx.beginPath()
    ctx.moveTo(s9Position, lineY)
    ctx.lineTo(268, lineY)
    ctx.stroke()

    for (let i = 0; i < SEGMENTS_DRAWN; i++) {
      const x = i * (segmentWidth + segmentGap)
      if (i < activeSegments) {
        ctx.fillStyle = i < 17 ? '#a3eced' : '#d9191c'
      } else {
        ctx.fillStyle = i < 17 ? '#003333' : '#330000'
      }
      ctx.fillRect(x, 0, segmentWidth, segmentHeight)
    }

    // Held peak segment, when it stands above the lit bar.
    if (peakOn && Number.isFinite(peakDb)) {
      const ps = barSegments(peakDb)
      if (ps > activeSegments && ps >= 1) {
        ctx.fillStyle = peakColour(peakDb)
        ctx.fillRect((ps - 1) * (segmentWidth + segmentGap), 0, segmentWidth, segmentHeight)
      }
    }

    // PK corner (x 272-300): label on top, the peak or "off" below.
    ctx.font = '10px monospace'
    ctx.textAlign = 'center'
    ctx.fillStyle = '#7acb97'
    ctx.fillText('Peak', 286, 9)
    ctx.fillStyle = peakOn ? '#d6fbe3' : 'rgba(214,251,227,0.45)'
    ctx.fillText(peakOn ? peakText(peakDb) : 'off', 286, 33)

    ctx.font = '13px monospace'
    ctx.textAlign = 'center'

    const labels = ['S1', '3', '5', '7', '9', '+20', '+40', '+60dB']
    for (let i = 0; i <= 16; i++) {
      const x = i * 16.6970588235
      ctx.fillStyle = x <= s9Position ? '#a3eced' : '#f00'
      if (i % 2 === 1) {
        ctx.fillRect(x, lineY, 1, longTickHeight + 2)
        if ((i - 1) / 2 < labels.length) ctx.fillText(labels[(i - 1) / 2], x, labelY + 8)
      } else {
        ctx.fillRect(x, lineY, 1, tickHeight)
      }
    }
  }

  // The dBm the main page's meters print: the power plus analog_smeter_offset,
  // through the same 1.1 visual gain anchored at -130 dBm, plus their 5 dB
  // display offset (App.svelte _smeterTick).
  function shownDbm (raw) {
    const p = raw + (Number(audio.analog_smeter_offset) || 0)
    return -130 + (p + 130) * 1.1 + 5
  }

  // VHF/UHF gate (lib/sUnits.js). This page has no waterfall, so the noise
  // floor is estimated from the received power itself: a smoothed copy of it,
  // followed down at once and up by only 0.2 dB a second, so a long FM over
  // is not taken for noise. The bar rests at 0 until a signal stands out.
  let gatePower = NaN, gateFloor = NaN, gateLast = 0, gateClosed = false
  let smeterSpoken = 'Signal meter', smeterSpokenAt = 0

  function startSmeter () {
    if (smeterRaf) cancelAnimationFrame(smeterRaf)
    const tickFn = () => {
      let raw = audio.getPowerDb()
      if (!Number.isFinite(raw)) raw = -150
      const now = performance.now()
      const dt = gateLast ? Math.min(1, (now - gateLast) / 1000) : 0
      gateLast = now
      gatePower = Number.isFinite(gatePower) ? gatePower + 0.1 * (raw - gatePower) : raw
      gateFloor = !Number.isFinite(gateFloor) || gatePower < gateFloor ? gatePower : gateFloor + 0.2 * dt
      gateClosed = meterGated(gateClosed, frequency, gatePower - gateFloor)
      if (peakOn) {
        if (gateClosed) { peakHold.reset(); peakDb = NaN }
        else peakDb = peakHold.update(shownDbm(raw) + sUnitLiftDb(frequency), now)
      }
      if (gateClosed) drawSMeter(0)
      // sUnitLiftDb: above 30 MHz the bar reads VHF S-units (S9 = -93 dBm).
      else drawSMeter(barSegments(shownDbm(raw) + sUnitLiftDb(frequency)))
      // What a screen reader says for the meter; refreshed once a second.
      if (now - smeterSpokenAt > 1000) {
        smeterSpokenAt = now
        smeterSpoken = gateClosed ? 'Signal meter: no signal' : `Signal meter: ${describeSignal(shownDbm(raw), frequency)}`
        peakSpokenLabel = peakOn ? `Peak hold on, ${peakSpoken(peakDb)}` : 'Peak hold off'
      }
      smeterRaf = requestAnimationFrame(tickFn)
    }
    smeterRaf = requestAnimationFrame(tickFn)
  }
</script>

<div class="mobile-root">
  <header class="site-header">
    <div class="site-title">{siteTitle}</div>
    <div class="site-links">
      <a class="site-link-btn" href={SDR_LIST_XYZ_URL} target="_blank" rel="noopener noreferrer"
         title="sdr-list.xyz">SDR-list</a>
      <a class="site-link-btn" href={SHBRG_URL} target="_blank" rel="noopener noreferrer"
         title="sdr.shbrg.nl/sdr">SHsdr</a>
      <a class="site-link-btn" href={SDR_MAP_URL} target="_blank" rel="noopener noreferrer"
         title="map-sdr.p00lack.cc">SDR Map</a>
      <button type="button" class="site-link-btn leave-pill" class:leave-pill-on={sleepMin}
              aria-expanded={leaveOpen} aria-controls="leave-row"
              aria-label={sleepMin ? `Disconnect. Sleep timer: disconnecting in ${sleepLeftSpoken(sleepLeft)}` : 'Disconnect and sleep timer'}
              on:click={() => (leaveOpen = !leaveOpen)}>⏻ {#if sleepMin}💤 {Math.ceil(sleepLeft / 60)}′{:else}Disconnect{/if}</button>
    </div>
    {#if leaveOpen}
      <div id="leave-row" class="leave-row" role="group" aria-label="Disconnect and sleep timer">
        <button type="button" class="leave-now" on:click={() => disconnectNow('self')}>Disconnect now</button>
        <span class="leave-label" id="m-sleep-label">Sleep{#if sleepMin}: {sleepLeftSpoken(sleepLeft)} left{/if}</span>
        <span class="leave-chips" role="group" aria-labelledby="m-sleep-label">
          <button type="button" class="leave-chip" class:on={!sleepMin} aria-pressed={!sleepMin}
                  on:click={() => setSleep(0)}>Off</button>
          {#each SLEEP_CHOICES as m}
            <button type="button" class="leave-chip" class:on={sleepMin === m} aria-pressed={sleepMin === m}
                    aria-label={`${m} minutes`} on:click={() => setSleep(m)}>{m}′</button>
          {/each}
        </span>
      </div>
    {/if}
    {#if receiverPicker}
      <!-- Other receivers of this station (lib/receivers.js); each opens its
           own /mobile page. -->
      <div class="site-links">
        {#each receiverPicker.receivers as r (r.id)}
          <a class="site-link-btn" class:rx-current={r.id === receiverPicker.current}
             href={mobileUrl(r.url)} title={r.name}
             aria-current={r.id === receiverPicker.current ? 'page' : undefined}>{r.name}</a>
        {/each}
      </div>
    {/if}
  </header>

  {#if stationMsgBar}
    <div class="station-msg" role="note" aria-label="Station message"><span class="station-msg-star">★ ADMIN:</span> <span style="color:{stationMsgColor}">{stationMsg}</span></div>
  {/if}
  {#if stationMsgTicker}
    <div class="station-msg-strip"><WfTicker text={stationMsg} color={stationMsgColor} top={1} /></div>
  {/if}

  {#if status === 'error'}
    <div class="notice error">
      <div class="notice-title">Not connected</div>
      <div class="notice-sub">{errorMsg}</div>
    </div>
  {:else if status === 'connecting'}
    <div class="notice">
      <div class="spinner"></div>
      <div class="notice-sub">Connecting to receiver…</div>
    </div>
  {:else}
    {#if status === 'needs-gesture'}
      <button class="tap-start" on:click={handleStart}>Tap to start audio</button>
    {/if}

    {#if sleepWarnLeft > 0 && !leaving}
      <div class="link-banner sleep-banner" role="alert">
        Sleep timer: disconnecting in {sleepWarnLeft} s.
        <span class="sleep-btns">
          <button class="idle-btn" on:click={keepListening}>Keep listening</button>
          <button class="idle-btn" on:click={() => setSleep(0)}>Timer off</button>
        </span>
      </div>
    {/if}

    {#if idleWarnLeft > 0 && audioLink === 'connected'}
      <div class="link-banner" role="alert">
        Are you still there? This receiver disconnects inactive listeners in {idleWarnLeft} s.
        <button class="idle-btn" on:click={idlePoke}>I'm here</button>
      </div>
    {/if}

    {#if audioLink === 'idle'}
      <div class="link-banner" role="alert">
        This receiver disconnected you after {idleClosedReason.replace(/^no activity for /, '')} without activity. You can connect again at any time.
        <button class="idle-btn" on:click={() => window.location.reload()}>Connect again</button>
      </div>
    {:else if audioLink !== 'connected' && audioLink !== 'kicked'}
      <div class="link-banner">
        {audioLink === 'refused'
          ? `Receiver refused the connection: ${refusedReason}. Close other tabs on this receiver and reload.`
          : 'Connection lost — reload the page to listen again.'}
      </div>
    {/if}

    <main class="panes">
      <!-- ── Always-visible tuning column ──────────────────────────────── -->
      <section class="pane pane-primary">
        <div class="freq-row">
          <button class="step-btn" on:click={() => nudge(-1)} aria-label="Tune down one step">−</button>
          {#if freqEditing}
            <input aria-label="Frequency in kilohertz"
              class="freq-input"
              type="text"
              inputmode="decimal"
              bind:value={freqEditValue}
              on:blur={commitFreqEdit}
              on:keydown={(e) => e.key === 'Enter' && commitFreqEdit()}
              use:focusOnMount />
          {:else}
            <button class="freq-display" on:click={beginFreqEdit} aria-label={`Frequency ${freqDisplay} kilohertz, tap to type a new one`}>
              {freqDisplay}<span class="freq-unit">kHz</span>
            </button>
          {/if}
          <button class="step-btn" on:click={() => nudge(1)} aria-label="Tune up one step">+</button>
        </div>

        <div class="grid-row steps">
          <button class="chip small snap" on:click={snapToKHz} aria-label="Snap to nearest kHz">&gt;|&lt;</button>
          {#each TUNE_STEPS as s}
            <button class="chip small" class:active={tuneStep === s} aria-pressed={tuneStep === s} aria-label={`Step ${s >= 1000 ? `${s / 1000} kilohertz` : `${s} hertz`}`} on:click={() => (tuneStep = s)}>
              {s >= 1000 ? `${s / 1000}k` : s}
            </button>
          {/each}
        </div>

        <!-- role="img" is valid ARIA on <canvas>; Svelte's checker counts canvas
             as interactive and objects. The label is what a screen reader says. -->
        <!-- svelte-ignore a11y-no-interactive-element-to-noninteractive-role -->
        <div class="smeter-wrap">
          <canvas class="smeter" bind:this={smeterCanvas} role="img" aria-label={smeterSpoken}></canvas>
          <!-- Tap target over the PK corner of the bar (drawn in the canvas). -->
          <button type="button" class="pk-btn" aria-pressed={peakOn} aria-label={peakSpokenLabel}
            title="Peak hold: tap to show or hide" on:click={togglePeak}></button>
        </div>

        <div class="grid-row modes">
          <!-- No CW-L chip (user's choice); CW-L still works from links and markers.
               One RADE1 chip for RADE v1 USB and LSB. -->
          {#each CHIP_MODES as m}
            {#if m === 'PACE'}
              <button class="chip" class:auto-wait={dvAutoOn && !(dvAutoPick && dvAutoPick.key)}
                class:auto-found={dvAutoOn && dvAutoPick && dvAutoPick.key}
                aria-pressed={dvAutoOn} aria-label={dvAutoSpoken} title={dvAutoTitle}
                on:click={toggleDvAuto}>AUTO</button>
            {/if}
            <button class="chip" class:active={chipOn(m, mode)} aria-pressed={chipOn(m, mode)}
              title={m === 'RADEU' ? 'RADE v1: tap for USB, tap again for LSB' : undefined}
              aria-label={chipSpoken(m, mode)}
              on:click={() => chipTap(m)}>{chipLabel(m, mode)}</button>
          {/each}
        </div>

        {#if noraEnabled}
          <div class="rade-status" role="status">
            <span class="dot" class:ok={noraReady && noraSynced}
                  class:warn={noraReady && !noraSynced} class:bad={!!noraError}></span>
            {#if noraError}
              {noraName}: {noraError}
            {:else if !noraReady}
              {noraName} loading the decoder…
            {:else if noraSynced}
              {noraName} synced{noraSnr !== null ? ` · SNR ${Number(noraSnr).toFixed(1)} dB` : ''}{noraCall ? ` · ${noraCall}` : ''}
            {:else}
              {noraName} searching…{noraCall ? ` · last ${noraCall}` : ''}
            {/if}
          </div>
        {/if}

        {#if radeEnabled}
          <div class="rade-status">
            <span class="dot" class:ok={radeConnected && radeSynced}
                  class:warn={radeConnected && !radeSynced} class:bad={!radeConnected}></span>
            {#if !radeConnected && radeError}
              {radeError}
            {:else if !radeConnected}
              RADE sidecar offline — is rade_helper.py running?
            {:else if radeSynced}
              RADE{radeVersion === 2 ? ' V2' : ''} synced{radeSnr !== null ? ` · SNR ${Number(radeSnr).toFixed(1)} dB` : ''}
            {:else if radeMistune}
              RADE V2 signal ~{RADE_CARRIER_STEP_HZ} Hz off
              <button class="sq-btn hint-btn" on:click={radeTuneByHint}
                aria-label="Tune {radeMistune > 0 ? 'up' : 'down'} {RADE_CARRIER_STEP_HZ} hertz">{radeMistune > 0 ? '▲' : '▼'} {RADE_CARRIER_STEP_HZ} Hz</button>
            {:else}
              RADE{radeVersion === 2 ? ' V2' : ''} connected, searching…
            {/if}
          </div>
        {/if}

        <div class="slider-row volume-block">
          <span class="slider-label">
            Volume<em>{muted ? 'muted' : volume}</em>
          </span>
          <div class="volume-row">
            <button
              class="mute-btn"
              class:muted
              aria-pressed={muted}
              title={muted ? 'Unmute' : 'Mute'}
              on:click={toggleMute}>{muted ? '🔇' : '🔊'}</button>
            <input aria-label="Volume" type="range" min="0" max="100" bind:value={volume} on:input={onVolumeInput} />
          </div>
        </div>
      </section>

      <!-- ── Tabbed column ─────────────────────────────────────────────── -->
      <section class="pane pane-secondary">
        <nav class="tabs">
          {#each [['audio','Audio'],['bands','Bands'],['marks','Marks'],['div','Div'],['users','Users'],['chat','Chat']] as [id, label]}
            <button class="tab" class:active={tab === id} aria-pressed={tab === id} on:click={() => (tab = id)}>{label}</button>
          {/each}
        </nav>

        <div class="tab-body">
          {#if tab === 'bands'}
            <div class="grid-row bands">
              {#each bandsAmateur as b}
                <button class="chip" on:click={() => goToBand(b)}>{b.name}</button>
              {/each}
            </div>
            <hr class="band-divider" />
            <div class="grid-row bands">
              {#each bandsBroadcast as b}
                <button class="chip" on:click={() => goToBand(b)}>{b.name}</button>
              {/each}
            </div>

          {:else if tab === 'marks'}
            <div class="add-row">
              <input class="text-input" placeholder="Bookmark name" bind:value={newBookmarkName} />
              <button class="btn" on:click={addBookmark}>Add</button>
            </div>
            <ul class="list">
              {#each bookmarks as b, i}
                <li class="row">
                  <button class="row-main" on:click={() => goToBookmark(b)}>
                    <span class="row-title">{b.name}</span>
                    <span class="row-sub">{(Number(b.frequency) / 1000).toFixed(2)} kHz · {b.demodulation}</span>
                  </button>
                  <button class="row-del" on:click={() => deleteBookmark(i)} aria-label="Delete">×</button>
                </li>
              {/each}
            </ul>
            {#if !bookmarks.length}<div class="muted">No bookmarks yet.</div>{/if}

            <div class="transfer-actions">
              <button class="btn" on:click={openExport} disabled={!bookmarks.length}>Export</button>
              <button class="btn" on:click={() => { transferMode = 'import'; importResult = '' }}>Import</button>
            </div>

            {#if transferMode === 'export'}
              <div class="transfer">
                {#if exportQr}
                  <img class="qr" src={exportQr} alt="Bookmarks QR code" />
                {:else if exportQrError}
                  <div class="muted">{exportQrError}</div>
                {/if}
                <textarea aria-label="Bookmarks export text" class="blob" readonly rows="4" value={exportText}></textarea>
                <div class="transfer-actions">
                  <button class="btn" on:click={copyExport}>Copy text</button>
                  <button class="btn ghost" on:click={() => (transferMode = null)}>Close</button>
                </div>
              </div>
            {:else if transferMode === 'import'}
              <div class="transfer">
                <textarea class="blob" rows="4" placeholder="Paste exported bookmark text here"
                          bind:value={importText}></textarea>
                <div class="transfer-actions">
                  <button class="btn" on:click={doImport}>Import</button>
                  <button class="btn ghost" on:click={() => (transferMode = null)}>Close</button>
                </div>
              </div>
            {/if}
            {#if importResult}<div class="muted">{importResult}</div>{/if}

          {:else if tab === 'users'}
            {#if usersError}<div class="muted">{usersError}</div>{/if}
            <ul class="list">
              {#each users as u}
                <li class="row">
                  <div class="row-main static">
                    <span class="row-title">
                      {#if u.name}{u.name} - {/if}{u.geo || 'resolving …'}{#if myId && u.id === myId}<em class="me">you</em>{/if}
                    </span>
                    <span class="row-sub">{Number(u.freq_khz).toFixed(2)} kHz · {(u.mode || '').toUpperCase()}{#if u.decoder}{' '}[{u.decoder}]{/if} · {u.duration}</span>
                  </div>
                  <!-- No Tune on our own row: it would retune us to where we already are. -->
                  {#if !(myId && u.id === myId)}
                    <button class="btn small" on:click={() => tuneToUser(u)} aria-label={followLabel(u)}>Tune</button>
                  {/if}
                </li>
              {/each}
            </ul>
            {#if !users.length && !usersError}<div class="muted">No other listeners right now.</div>{/if}

          {:else if tab === 'chat'}
            <div class="chat-wrap">
              <div class="chat-msgs" bind:this={chatScroller} use:srFeed={{ name: "Chat", always: true }}>
                {#each threadedChat as { msg: m, depth, quote } (m.id)}
                  <div class="chat-msg" class:chat-reply={depth > 0} data-chat-id={m.id}>
                    {#if quote}
                      <div class="chat-quote">↪ {quote.username} {quote.time}{#if quote.snippet}: <em>{quote.snippet}</em>{/if}</div>
                    {/if}
                    {#each chatParts(stripReplyMarker(m.text)) as p}
                      {#if p.t === 'freq'}
                        <button class="freq-token" on:click={() => tuneToShared(p.hz, p.mode)}>{p.v}</button>
                      {:else}{p.v}{/if}
                    {/each}
                    {#if parseChatLine(m.text)}
                      <button class="chat-reply-btn" on:click={() => startReply(m.text)}>↪ Reply</button>
                    {/if}
                  </div>
                {/each}
                {#if !chatMessages.length}<div class="muted">No messages yet.</div>{/if}
              </div>
              <input class="text-input" placeholder="Your name" maxlength="14"
                     bind:value={username} on:change={saveUsername} />
              {#if replyingTo}
                <div class="chat-replying">
                  <span>↪ Replying to <b>{replyingTo.parsed.username}</b>{#if replyingTo.snippet}: <em>{replyingTo.snippet}</em>{/if}</span>
                  <button on:click={() => (replyingTo = null)} title="Cancel reply">✕</button>
                </div>
              {/if}
              <div class="add-row">
                <input class="text-input" placeholder={!username ? 'Enter a name first' : replyingTo ? 'Reply' : 'Message'}
                       maxlength={200 - (replyingTo ? replyMarker(replyingTo.parsed).length : 0)}
                       disabled={!username.trim()} bind:value={chatInput} bind:this={chatInputEl}
                       on:keydown={(e) => e.key === 'Enter' ? sendChat() : e.key === 'Escape' && (replyingTo = null)} />
                <button class="btn" on:click={shareFrequency} disabled={!username.trim()} title="Insert current frequency">f</button>
                <button class="btn" on:click={sendChat} disabled={!username.trim() || !chatConnected}>Send</button>
              </div>
              {#if !chatConnected}<div class="muted">Chat disconnected.</div>{/if}
            </div>

          {:else if tab === 'audio'}
            <div class="slider-row">
              <span class="slider-label">
                Squelch<em>{squelchEnable ? `${squelch} dB` : 'off'}</em>
              </span>
              <div class="slider-inline">
                <button class="sq-btn" class:active={squelchEnable} on:click={toggleSquelch}
                        title="Auto squelch — tap on a clear frequency to measure the noise, tap again to switch off">
                  SQ
                </button>
                <input aria-label="Squelch level" type="range" min="-120" max="0" bind:value={squelch} on:input={squelchSliderMoved} />
              </div>
            </div>

            <div class="slider-row">
              <span class="slider-label">
                AI noise reduction<em class:dim={!aiEnabled}>{aiEnabled && !aiActive ? 'voice modes only' : `${aiStrength}%`}</em>
              </span>
              <div class="slider-inline">
                <button class="sq-btn ai" class:active={aiEnabled} class:pulse={aiLoading} on:click={toggleAi}
                        title="AI noise reduction (RNNoise) — USB, LSB and AM only. The slider sets how much of the result is denoised; the rest is the original audio.">
                  AI
                </button>
                <input aria-label="AI noise reduction strength" type="range" min="0" max="100" step="5" bind:value={aiStrength} on:input={applyAiStrength} />
              </div>
            </div>

            <div class="slider-row">
              <span class="slider-label">
                Buffer<em>{BUFFER_PRESETS[bufferStep][0].toFixed(1)} s</em>
              </span>
              <div class="slider-inline">
                <button class="sq-btn buf" class:active={bufferStep > 0} on:click={stepBuffer}
                        title="Step the buffer up — more delay rides out a slow link; wraps back to the shortest">
                  BUF
                </button>
                <input aria-label="Audio buffer" type="range" min="0" max={BUFFER_PRESETS.length - 1} step="1"
                       bind:value={bufferStep} on:input={applyBuffer} />
              </div>
            </div>

            {#if DIAG_ON && diag}
              <div class="muted diag">
                audio: <b>{diag.path}</b>
                · {diag.secureContext ? 'secure' : 'INSECURE'}
                · worklet {diag.workletAvailable ? 'yes' : 'NO'}
                · ctx {diag.contextSampleRate}/{diag.outputSampleRate} {diag.contextState}
                {#if diag.stats}
                  · buf {diag.stats.bufferedFrames}f drop {diag.stats.droppedFrames} under {diag.stats.underruns}
                {:else if diag.path === 'fallback'}
                  · gaps {diag.fallbackRestarts} drop {diag.fallbackDrops}
                {/if}
                · {diag.codec} {diag.channels}ch {diag.decoder}
                · socket {diag.socketOpen ? 'up' : 'DOWN'}
                · {diag.framesPerPacket}f/pkt {diag.packetsPerSec}/s{diag.resampling ? ' · resampling' : ''}
                {#if diag.latency}
                  <br />latency: pkt {Math.round(diag.latency.packet * 1000)}
                  + buf {Math.round(diag.latency.buffered * 1000)}
                  + out {Math.round((diag.latency.base + diag.latency.output) * 1000)}
                  = <b>{Math.round(diag.latency.total * 1000)} ms</b>
                {/if}
                {#if diag.link && diag.drain}
                  <br />link: jitter {Math.round(diag.link.jitterMs)} (worst {Math.round(diag.link.jitterWorstMs)})
                  · drift {diag.link.driftPpm === null ? '…' : diag.link.driftPpm + ' ppm'}
                  {#if diag.drain.cushionMinMs !== null}
                    · cushion {Math.round(diag.drain.cushionMinMs)}/{Math.round(diag.drain.cushionAvgMs)}/{Math.round(diag.drain.cushionMaxMs)}
                  {/if}
                  · drain {diag.drain.enabled ? diag.drain.windowSec + 's' : 'OFF'}
                  −{Math.round(diag.drain.trimmedMs)}/+{Math.round(diag.drain.filledMs)} ms
                {/if}
              </div>
            {/if}

            <div class="transfer-actions">
              <button class="btn" class:rec={isRecording} on:click={toggleRecording}>
                {isRecording ? 'Stop & save' : 'Record audio'}
              </button>
            </div>
            {#if recordError}<div class="muted">{recordError}</div>{/if}

          {:else if tab === 'div'}
            <!-- Receive diversity. The second receiver follows this page's
                 tuning by itself; there is no separate tuning control. -->
            <div class="div-head">
              <span class="dot" class:ok={divRunning && divCombining && divStatus.live !== 'remote'}
                    class:warn={divWaiting}
                    class:bad={divRunning && divStatus.state === 'error'}
                    class:remote={divRunning && divCombining && divStatus.live === 'remote'}></span>
              <span class="div-state">
                {#if !divRunning}off
                {:else if divStatus.state === 'error'}{divStatus.errorText || 'link failed'}
                {:else if divWaiting}Please wait…
                {:else}Ready{/if}
              </span>
            </div>

            <div class="add-row">
              <select aria-label="Receiver type" class="text-input div-type" bind:value={divType}
                      on:change={divOnTypeChange} disabled={divRunning}>
                {#each DIV_TYPES as t}<option value={t}>{divTypeLabel(t)}</option>{/each}
              </select>
              <button class="btn" class:rec={divRunning} on:click={divToggle}>
                {divRunning ? 'Stop' : 'Start'}
              </button>
            </div>

            <div class="add-row">
              <input class="text-input" type="text" inputmode="url"
                     autocapitalize="off" autocorrect="off" spellcheck="false"
                     bind:value={divEndpoint} disabled={divRunning}
                     placeholder={divHint(divType)} />
            </div>

            {#if divSaved.length}
              <!-- The same saved receivers the desktop page keeps. Tap one to
                   put it in the box; the running one is bold and blinking. -->
              <ul class="list">
                {#each divSaved as e}
                  <li class="row">
                    <button class="row-main" disabled={divRunning}
                            on:click={() => (divEndpoint = e.addr)}>
                      <span class="row-title div-name"
                            class:unnamed={!e.name}
                            class:on-air={e.addr === divLiveAddr}>{e.name || 'unnamed'}</span>
                      <span class="row-sub">{e.addr}</span>
                    </button>
                    <!-- An anchor, not a button: long-press to open in the
                         background is exactly what a phone user expects. -->
                    <a class="row-open"
                       href={divBrowseUrl(e.addr)}
                       target="_blank" rel="noopener noreferrer"
                       title="Open this receiver's own page">🌍</a>
                  </li>
                {/each}
              </ul>
            {:else}
              <div class="muted">
                No saved receivers on this phone yet. Type an address and press
                Start to remember it, or bring the list over from the desktop
                page with Import below.
              </div>
            {/if}

            <!-- The list lives in THIS browser, so the desktop's receivers are
                 not here until they are carried over. Same transfer shape as
                 the bookmarks tab. -->
            <div class="transfer-actions">
              <button class="btn small" on:click={divShowExport}
                      disabled={!divAnySaved}>Export</button>
              <button class="btn small"
                      on:click={() => { divTransfer = 'import'; divResult = ''; divPending = null }}>Import</button>
            </div>

            {#if divTransfer === 'export'}
              <div class="transfer">
                {#if divQr}
                  <img class="qr" src={divQr} alt="Saved receivers as a QR code" />
                {/if}
                {#if divQrError}<div class="muted">{divQrError}</div>{/if}
                <textarea aria-label="Saved receivers export text" class="blob" rows="3" readonly value={divBlob}></textarea>
                <div class="transfer-actions">
                  <button class="btn small" on:click={divCopyExport}>Copy</button>
                  <button class="btn small ghost" on:click={() => (divTransfer = null)}>Close</button>
                </div>
              </div>
            {:else if divTransfer === 'import'}
              <div class="transfer">
                <div class="muted">
                  On the desktop page open the diversity panel, press ☰ then ▦ QR,
                  and scan it with this phone — then paste the text here.
                </div>
                <textarea class="blob" rows="4" bind:value={divPaste}
                          placeholder="Paste the text from the desktop's QR code"></textarea>
                {#if divPending}
                  <div class="muted">
                    {divPending.count}
                    {divPending.count === 1 ? 'receiver' : 'receivers'} in that text.
                  </div>
                  <div class="transfer-actions">
                    <button class="btn small" on:click={() => divApplyImport(true)}>Merge</button>
                    <button class="btn small" on:click={() => divApplyImport(false)}>Replace</button>
                    <button class="btn small ghost" on:click={() => { divPending = null }}>Cancel</button>
                  </div>
                {:else}
                  <div class="transfer-actions">
                    <button class="btn small" on:click={divDoImport} disabled={!divPaste.trim()}>Read it</button>
                    <button class="btn small ghost" on:click={() => (divTransfer = null)}>Close</button>
                  </div>
                {/if}
              </div>
            {/if}
            {#if divResult}<div class="muted">{divResult}</div>{/if}

            {#if divRunning}
              <div class="div-stats">
                <span>link</span><span>{divStatus.state}</span>
                <span>aligned</span>
                <span>{divStatus.locked ? (divStatus.delayMs / 1000).toFixed(2) + ' s' : divStatus.unaligned ? 'by arrival, searching' : 'searching'}</span>
                <span>remote audio</span>
                <span class:warn-text={!divStatus.remoteSamples}>
                  {divStatus.remoteSamples
                    ? (divStatus.remoteSamples / 1000).toFixed(0) + 'k'
                    : 'none'}
                </span>
                <span>SNR local</span><span>{(divStatus.snrLocalDb ?? 0).toFixed(1)} dB</span>
                <span>SNR remote</span><span>{(divStatus.snrRemoteDb ?? 0).toFixed(1)} dB</span>
                <span>switches</span><span>{divStatus.switches ?? 0}</span>
              </div>
              {#if divStatus.inRange === false && divStatus.state === 'ready'}
                <div class="muted">The remote does not cover this frequency.</div>
              {/if}
            {/if}

            <div class="slider-row">
              <span class="slider-label">
                Remote SNR trim<em>{divCalib.toFixed(1)} dB</em>
              </span>
              <input aria-label="Remote SNR trim" type="range" min="-15" max="15" step="0.5"
                     bind:value={divCalib} on:input={divSetCalib} />
            </div>
            <div class="muted">
              Added to the remote's SNR before the two are compared. +15 forces
              the remote live, −15 forces this receiver — the only way to hear
              each site on its own.
            </div>
          {/if}
        </div>
      </section>
    </main>

    <footer class="view-switch">
      <!-- The main app's own mobile layout (App.svelte's Device.isMobile
           branches). Just the normal page — the phone is detected there.
           The query string carries the current tuning across the page load;
           App.svelte picks it up in parseLink (lib/storage.js). -->
      <a class="view-btn" href={extendedViewHref}>Mobile extended view</a>
      <!-- ?desktop=1 is handled by an inline script in frontend/index.html:
           it widens the viewport and makes svelte-device-info report a
           non-mobile device, so the full desktop layout renders. -->
      <a class="view-btn" href={desktopViewHref}>Full desktop view</a>
    </footer>
    <!-- GPL v3 section 7(b) attribution, same as the receiver page's version
         line — see lib/version.js and ADDITIONAL_TERMS.md. -->
    <div class="origin-line">
      PhantomSDR+ | v{VERSION} original from
      <a href={ORIGIN_URL} target="_blank" rel="noopener noreferrer"
        >{ORIGIN_URL.replace('https://', '')}</a>
    </div>
  {/if}
</div>

<style>
  /* ── Shell ───────────────────────────────────────────────────────────────
     No orientation lock. Portrait stacks; landscape splits into two columns,
     because a phone in landscape has only ~350px of height and the tuning
     controls must never scroll away. 100dvh (not 100vh) so the layout does
     not jump when the address bar hides. */
  .mobile-root {
    display: flex;
    flex-direction: column;
    height: 100dvh;
    padding:
      env(safe-area-inset-top) env(safe-area-inset-right)
      env(safe-area-inset-bottom) env(safe-area-inset-left);
    box-sizing: border-box;
    overflow: hidden;
    /* Nothing may ever scroll the page sideways; wide content scrolls inside
       its own container instead. */
    overflow-x: hidden;
    /* Base size scales with the viewport, so every rem-based control below
       follows suit from a 320px phone up to a tablet. */
    font-size: clamp(13px, 3.9vw, 17px);
  }

  /* Everything is sized in fractions of its container, so nothing can push the
     layout wider than the screen. */
  .mobile-root *, .mobile-root *::before, .mobile-root *::after { box-sizing: border-box; }
  /* Images only. This used to include `canvas`, which compiles to a selector
     one element-token MORE specific than .smeter's own rule — so its
     max-width:100% silently beat every max-width the S-meter set, and the
     meter stayed full width no matter what value was used. The canvas does not
     need the guard anyway: .smeter already sets width:100%, so it cannot
     overflow its container. */
  .mobile-root img { max-width: 100%; }

  .site-header {
    flex: none;
    display: flex; flex-direction: column; align-items: center; gap: 2px;
    padding: 6px 12px;
    border-bottom: 1px solid #1c2836;
    background: #0e141c;
  }
  .site-title {
    font-size: clamp(0.76rem, 3.4vw, 1rem);
    font-weight: 600; color: #e6f0ff; text-align: center; line-height: 1.25;
    overflow-wrap: anywhere;
  }
  /* Both directory links share one line, wrapping only if the screen is too
     narrow to hold them side by side. */
  .site-links { display: flex; gap: 6px; justify-content: center; flex-wrap: wrap; }

  /* Styled as a button but still an <a>, so long-press / open-in-new-tab and
     the usual link affordances keep working. */
  .site-link-btn {
    display: inline-block;
    padding: 5px 12px;
    font-size: 0.72rem;
    line-height: 1;
    color: #cfe3ff;
    background: #16202c;
    border: 1px solid #2f7fb5;
    border-radius: 999px;
    text-decoration: none;
    white-space: nowrap;
  }
  .site-link-btn:active { background: #1d4a6b; }
  .site-link-btn.rx-current { color: #ffd166; border-color: #ffd166; }

  .panes { flex: 1 1 auto; display: flex; flex-direction: column; min-height: 0; gap: 6px; padding: 6px; }
  .pane  { min-height: 0; display: flex; flex-direction: column; gap: 6px; }
  .pane-primary   { flex: none; }
  .pane-secondary { flex: 1 1 auto; min-height: 0; }

  /* Tablets and desktop browsers: stop the columns stretching to absurd widths
     and centre the layout instead. */
  @media (min-width: 900px) {
    .panes { max-width: 1100px; width: 100%; margin: 0 auto; }
  }

  @media (orientation: landscape) {
    .panes { flex-direction: row; }
    .pane-primary   { flex: 1 1 48%; overflow-y: auto; -webkit-overflow-scrolling: touch; }
    .pane-secondary { flex: 1 1 52%; }
    .site-header { flex-direction: row; justify-content: center; gap: 10px; padding: 4px 12px; }
  }

  /* ── Frequency ───────────────────────────────────────────────────────── */
  .freq-row { display: flex; align-items: stretch; gap: 6px; }
  .freq-display, .freq-input {
    flex: 1 1 auto;
    font-family: ui-monospace, "SF Mono", Menlo, monospace;
    font-size: clamp(1.6rem, 8vw, 2.4rem);
    font-weight: 600;
    text-align: center;
    color: #7ee0ff;
    background: #0e141c;
    border: 1px solid #1c2836;
    border-radius: 8px;
    padding: 4px 6px;
    min-width: 0;
  }
  .freq-unit { font-size: 0.42em; color: #6b8299; margin-left: 6px; }
  .step-btn {
    /* Sized as a share of the row rather than a fixed pixel width, with a
       44px floor so it stays a comfortable touch target on a small screen. */
    flex: 0 0 auto;
    width: clamp(44px, 14vw, 64px);
    font-size: clamp(1.35rem, 6vw, 1.9rem);
    line-height: 1;
    color: #cfe3ff; background: #16202c;
    border: 1px solid #22303f; border-radius: 8px;
  }

  /* Centred rather than stretched edge to edge. 300px is the meter's native
     drawing width (SM_W), so capping there also stops it being upscaled and
     going soft on a wide screen or in landscape; below that it still fills the
     available width, and drawSMeter() re-reads clientWidth so the scaling
     follows automatically.

     Size is purely cosmetic: drawSMeter() works in a fixed 300x40 logical
     space and scales it to clientWidth, so changing the cap below only makes
     the picture bigger or smaller — the dB-to-segment calibration in
     setSignalStrength() is untouched. Lower it further (210px = 70%) if you
     want it smaller still; the labels are the limit, not the accuracy. */
  /* Holds the meter and the PK tap target over its right end (x 272-300 of
     the 300 px drawing); top/bottom follow .smeter's margins. */
  .smeter-wrap {
    display: flow-root;   /* keeps .smeter's margins inside, so top/bottom match */
    position: relative;
    width: 100%;
    max-width: 300px;
    margin: 0 auto;
  }
  .pk-btn {
    position: absolute;
    right: 0;
    top: 10px;
    bottom: 12px;
    width: 9.5%;
    padding: 0;
    border: none;
    background: transparent;
    cursor: pointer;
    -webkit-tap-highlight-color: transparent;
  }
  .smeter {
    display: block;
    width: 100%;
    max-width: 300px;   /* 100% — the native drawing width, no upscaling */
    margin: 10px auto 12px;   /* breathing room above and below */
  }

  /* ── Chips / buttons ─────────────────────────────────────────────────── */
  /* Fluid button grids.
     auto-fit + minmax(<floor>, 1fr) packs as many columns as the container can
     hold and stretches them to fill the row, wrapping the rest onto new lines.
     Nothing scrolls sideways and nothing is pushed off-screen — which is what
     used to hide RADEU at the end of the mode row. The floor is in vw-aware
     clamp() units so the columns also adapt between a 320px phone and a
     tablet. */
  .grid-row { display: grid; gap: 4px; }
  .grid-row.modes { grid-template-columns: repeat(auto-fit, minmax(clamp(52px, 17vw, 78px), 1fr)); }
  /* The step row is a fixed set (snap + TUNE_STEPS), so it gets fixed columns
     instead of auto-fit: one line always, however narrow the pane. */
  .grid-row.steps { grid-template-columns: repeat(7, 1fr); gap: 3px; }
  .grid-row.bands { grid-template-columns: repeat(auto-fit, minmax(clamp(56px, 18vw, 84px), 1fr)); }

  /* Separates the two publishBand groups, as the desktop's <hr> does. */
  .band-divider { width: 100%; height: 0; margin: 2px 0; border: 0; border-top: 1px solid #1c2836; }

  .chip {
    min-width: 0;
    padding: 7px 4px;
    font-size: clamp(0.76rem, 3.4vw, 0.94rem);
    color: #cfe3ff; background: #16202c;
    border: 1px solid #22303f; border-radius: 999px;
    white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
    text-align: center;
  }
  /* Only the (short-labelled) step row uses .small, so the font can run larger
     than .chip's while the 7 fixed columns still fit a 320px phone. */
  .chip.small { padding: 6px 1px; font-size: clamp(0.7rem, 3.1vw, 0.95rem); }
  .chip.active { background: #1d4a6b; border-color: #2f7fb5; color: #eaf6ff; }
  /* Snap-to-kHz is an action, not a selection, so it gets its own dark green. */
  .chip.snap { background: #10361f; border-color: #1f6b3a; color: #b8ecc8; }
  .chip.auto-wait { background: #6b3a12; border-color: #d1741f; color: #ffe6cc; }
  .chip.auto-found { background: #10361f; border-color: #2f9c3c; color: #d8ffdc; }

  /* In landscape the columns are ~half as wide, so the vw-based floors would
     over-count columns. Tighten them to the pane rather than the viewport. */
  @media (orientation: landscape) {
    .grid-row.modes { grid-template-columns: repeat(auto-fit, minmax(56px, 1fr)); }
    .grid-row.bands { grid-template-columns: repeat(auto-fit, minmax(58px, 1fr)); }
  }

  .btn {
    min-width: 0;
    padding: 8px clamp(8px, 3vw, 14px);
    font-size: clamp(0.8rem, 3.4vw, 0.97rem);
    white-space: nowrap;
    color: #cfe3ff; background: #16202c;
    border: 1px solid #22303f; border-radius: 8px;
  }
  .btn.small { padding: 6px clamp(6px, 2.5vw, 12px); font-size: clamp(0.76rem, 3.1vw, 0.9rem); }
  .btn.ghost { background: transparent; }
  .btn.active { background: #1d4a6b; border-color: #2f7fb5; }
  .btn.rec { background: #6b1d1d; border-color: #b52f2f; color: #ffecec; }
  .btn:disabled { opacity: 0.4; }

  /* ── Sliders ─────────────────────────────────────────────────────────── */
  .slider-row { display: flex; flex-direction: column; gap: 2px; }
  /* Detach the volume block from the mode chips / RADE status above it. */
  .volume-block { margin-top: 18px; }
  .slider-label { font-size: 0.72rem; color: #8ba7bf; display: flex; justify-content: space-between; }
  .slider-label em { font-style: normal; color: #cfe3ff; }
  .slider-row input[type="range"] { width: 100%; accent-color: #2f7fb5; height: 26px; }
  .slider-inline { display: flex; align-items: center; gap: 8px; }
  .sq-btn {
    flex: 0 0 auto; width: 34px; height: 26px; border-radius: 999px;
    background: #16222e; border: 1px solid #2a3f52; color: #cfe3ff;
    font-size: 0.76rem; font-weight: 700; letter-spacing: 0.04em;
  }
  .sq-btn.active { background: #6b3a12; border-color: #d1741f; color: #ffe6cc; }
  .sq-btn.buf { width: 42px; }
  .sq-btn.hint-btn { width: auto; padding: 0 10px; margin-left: 6px; background: #6b3a12; border-color: #d1741f; color: #ffe6cc; }
  .sq-btn.buf.active { background: #174a1d; border-color: #2f9c3c; color: #d8ffdc; }
  .sq-btn.ai.active { background: #123a5c; border-color: #2f7fb5; color: #dcefff; }
  .sq-btn.pulse { animation: ai-pulse 1s ease-in-out infinite; }
  @keyframes ai-pulse { 50% { opacity: 0.45; } }
  .slider-label em.dim { color: #4a5f72; }

  /* Mute sits beside the volume slider, which shrinks to make room. */
  .volume-row { display: flex; align-items: center; gap: 8px; }
  .volume-row input[type="range"] { flex: 1 1 auto; min-width: 0; }
  .mute-btn {
    flex: none;
    width: 44px; height: 34px;      /* 44px keeps it a comfortable touch target */
    font-size: 1.15rem; line-height: 1;
    color: #cfe3ff; background: #16202c;
    border: 1px solid #22303f; border-radius: 8px;
  }
  .mute-btn.muted { background: #6b1d1d; border-color: #b52f2f; }

  /* ── Tabs ────────────────────────────────────────────────────────────── */
  .tabs { flex: none; display: flex; gap: 3px; }
  .tab {
    /* min-width:0 lets five tabs shrink to share a narrow screen instead of
       overflowing it — flex items refuse to shrink below content width
       otherwise. */
    flex: 1 1 0; min-width: 0;
    padding: 8px 2px;
    font-size: clamp(0.8rem, 3.7vw, 1.02rem);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    color: #8ba7bf; background: #101822;
    border: 1px solid #1c2836; border-radius: 7px 7px 0 0;
  }
  /* Selected tab uses the same fill as a selected mode chip (.chip.active). */
  .tab.active { color: #eaf6ff; background: #1d4a6b; border-color: #2f7fb5; }
  .tab-body {
    flex: 1 1 auto; min-height: 0;
    overflow-y: auto; -webkit-overflow-scrolling: touch;
    display: flex; flex-direction: column; gap: 8px;
    padding: 8px 4px;
    border: 1px solid #1c2836; border-top: none; border-radius: 0 0 8px 8px;
  }

  /* ── Lists ───────────────────────────────────────────────────────────── */
  .list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; }
  .row { display: flex; align-items: center; gap: 6px; }
  .row-main {
    flex: 1 1 auto; min-width: 0;
    display: flex; flex-direction: column; align-items: flex-start; gap: 1px;
    padding: 7px 9px; text-align: left;
    color: #cfe3ff; background: #131c26;
    border: 1px solid #1c2836; border-radius: 7px;
  }
  .row-main.static { background: transparent; }
  .row-title { font-size: 0.82rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 100%; }
  .row-title .me { font-style: normal; font-size: 0.66rem; color: #7ee0ff; margin-left: 6px; }
  .row-sub { font-size: 0.72rem; color: #8ba7bf; }
  .row-del {
    flex: none; width: 34px; height: 34px; font-size: 1.35rem;
    color: #ff8a8a; background: transparent;
    border: 1px solid #3a2430; border-radius: 7px;
  }

  .add-row { display: flex; gap: 4px; }
  .text-input {
    flex: 1 1 auto; min-width: 0;
    padding: 8px 10px; font-size: 0.85rem;
    color: #e6f0ff; background: #0e141c;
    border: 1px solid #22303f; border-radius: 8px;
  }

  /* ── Chat ────────────────────────────────────────────────────────────── */
  .chat-wrap { display: flex; flex-direction: column; gap: 5px; height: 100%; min-height: 0; }
  .chat-msgs {
    flex: 1 1 auto; min-height: 120px;
    overflow-y: auto; -webkit-overflow-scrolling: touch;
    display: flex; flex-direction: column; gap: 3px;
    padding: 6px; font-size: 0.78rem; line-height: 1.35;
    background: #0e141c; border: 1px solid #1c2836; border-radius: 7px;
    overflow-wrap: anywhere;
  }
  .chat-reply { margin-left: 14px; padding-left: 6px; border-left: 2px solid #2f4257; }
  .chat-quote {
    font-size: 0.68rem; color: #7f95ab;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
  .chat-reply-btn {
    margin-left: 6px; padding: 0 4px; font: inherit; font-size: 0.68rem;
    color: #6b8299; background: none; border: none;
  }
  .chat-replying {
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    padding: 3px 6px; font-size: 0.72rem; color: #cfe3ff;
    background: #16202c; border-left: 2px solid #2f7fb5; border-radius: 5px;
  }
  .chat-replying span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .chat-replying button { font: inherit; color: #8ba7bf; background: none; border: none; }
  .freq-token {
    display: inline; padding: 1px 5px; font: inherit;
    color: #7ee0ff; background: #16202c;
    border: 1px solid #2f7fb5; border-radius: 5px;
  }

  /* ── Transfer / bookmarks ────────────────────────────────────────────── */
  .transfer { display: flex; flex-direction: column; gap: 6px; }
  .transfer-actions { display: flex; gap: 6px; flex-wrap: wrap; }
  .blob {
    width: 100%; box-sizing: border-box;
    font-family: ui-monospace, Menlo, monospace; font-size: 0.68rem;
    color: #cfe3ff; background: #0e141c;
    border: 1px solid #22303f; border-radius: 7px; padding: 7px;
    resize: vertical;
  }
  .qr { width: 100%; max-width: 260px; align-self: center; image-rendering: pixelated; border-radius: 7px; }

  /* ── RADE / misc ─────────────────────────────────────────────────────── */
  /* Breathing room so the status line doesn't crowd the mode chips or the volume slider. */
  .rade-status { display: flex; align-items: center; gap: 6px; font-size: 0.72rem; color: #8ba7bf; margin: 6px 0; }
  .dot { width: 8px; height: 8px; border-radius: 50%; background: #666; flex: none; }
  .dot.ok { background: #4ade80; } .dot.warn { background: #fbbf24; } .dot.bad { background: #ef4444; }
  .muted { font-size: 0.75rem; color: #6b8299; padding: 2px 4px; }
  /* Diagnostic readout: deliberately small and plain — it is here to be read
     off a phone screen and reported, not to be part of the UI. */
  /* Connection banner — sits where "Tap to start" does, same weight, so a
     listener notices it without it taking over the page. */
  .station-msg {
    background: rgba(0, 0, 0, 0.88); border-left: 4px solid #ffb000; flex: none;
    font: bold 12px/1.4 monospace; margin: 4px 6px 0; padding: 5px 10px; word-break: break-word;
  }
  .station-msg-star { color: #ffb000; }
  .station-msg-strip {
    background: rgba(0, 0, 0, 0.7); border-left: 4px solid #ffb000; flex: none;
    height: 24px; margin: 4px 6px 0; overflow: hidden;
  }
  .link-banner {
    background: #4a3410; border: 1px solid #d1741f; border-radius: 9px;
    color: #ffe6cc; flex: none; font-size: 0.85rem; margin: 6px;
    padding: 10px; text-align: center;
  }
  /* The all-clear reads green rather than orange — it is reporting that the
     gap is over, not that something is still wrong. */
  .link-banner.ok { background: #10361f; border-color: #1f6b3a; color: #b8ecc8; }
  .idle-btn {
    display: block; margin: 8px auto 0; padding: 6px 16px; border-radius: 7px;
    background: #2a2f36; border: 1px solid #d1741f; color: #ffe6cc; font-size: 0.85rem;
  }
  .sleep-banner { background: #10263f; border-color: #2f7fb5; color: #dbeafe; }
  .sleep-banner .idle-btn { display: inline-block; margin: 8px 4px 0; border-color: #2f7fb5; color: #dbeafe; }
  .leave-pill { cursor: pointer; font-family: inherit; }
  .leave-pill-on { color: #93c5fd; border-color: #60a5fa; }
  .leave-row {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6px;
    padding: 4px 0 2px;
  }
  .leave-now {
    padding: 5px 12px; font-size: 0.72rem; line-height: 1; border-radius: 999px;
    background: #7f1d1d; border: 1px solid #ef4444; color: #fff; font-family: inherit;
  }
  .leave-label { font-size: 0.72rem; color: #9fb3c8; }
  .leave-chips { display: inline-flex; gap: 4px; }
  .leave-chip {
    padding: 5px 8px; font-size: 0.72rem; line-height: 1; border-radius: 999px; min-width: 2.2rem;
    background: #16202c; border: 1px solid #2f4a63; color: #cfe3ff; font-family: inherit;
  }
  .leave-chip.on { background: #1d4ed8; border-color: #60a5fa; color: #fff; }
  .diag { font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.68rem; line-height: 1.5; word-break: break-word; }
  .diag b { color: #9fd0ee; }

  /* ── View switcher ───────────────────────────────────────────────────── */
  .view-switch {
    flex: none;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 6px;
    padding: 6px;
    border-top: 1px solid #1c2836;
  }
  .view-btn {
    padding: 10px 8px;
    font-size: clamp(0.78rem, 3.4vw, 0.94rem);
    text-align: center;
    text-decoration: none;
    color: #cfe3ff; background: #16202c;
    border: 1px solid #2f7fb5; border-radius: 8px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .view-btn:active { background: #1d4a6b; }
  .origin-line {
    flex: none;
    padding: 0 6px 6px;
    font-size: 0.68rem;
    text-align: center;
    color: #6b8299;
    overflow-wrap: anywhere;
  }
  .origin-line a { color: #8ba7bf; }

  .tap-start {
    flex: none; margin: 6px; padding: 12px;
    font-size: 0.9rem; font-weight: 600;
    color: #041018; background: #58a6ff;
    border: none; border-radius: 9px;
  }

  /* ── Status screens ──────────────────────────────────────────────────── */
  .notice {
    flex: 1 1 auto; display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 12px;
    padding: 24px; text-align: center;
  }
  .notice-title { font-size: 1.05rem; font-weight: 600; }
  .notice-sub   { font-size: 0.82rem; opacity: 0.6; }
  .error .notice-title { color: #ff6b6b; }
  .spinner {
    width: 42px; height: 42px;
    border: 4px solid rgba(120,170,255,0.18); border-top-color: #58a6ff;
    border-radius: 50%; animation: spin 0.9s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  /* ── Receive diversity ───────────────────────────────────────────────── */
  .div-head { display: flex; align-items: center; gap: 7px; padding: 2px 2px 0; }
  .div-state { font-size: 0.8rem; color: #cfe3ff; overflow-wrap: anywhere; }
  /* The remote site currently live, matching the desktop panel's cyan. */
  .dot.remote { background: #22d3ee; }
  /* The type selector shares the address box's look but must not stretch:
     the Start button and it split the row. */
  .div-type { flex: 0 1 auto; }

  /* A named receiver is green, as on the desktop; an unnamed one is dimmed so
     the address below it carries the identity instead. */
  .div-name { color: #4ade80; }
  .div-name.unnamed { color: #6b8299; font-style: italic; }
  /* The one on air. A fade rather than a hard blink — it has to be catchable
     out of the corner of the eye without demanding attention. */
  .div-name.on-air { font-weight: 700; animation: on-air-blink 1.4s ease-in-out infinite; }
  @keyframes on-air-blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }
  /* Blinking text is the classic reason someone turns this setting on; the
     bold weight alone still says which receiver is running. */
  @media (prefers-reduced-motion: reduce) {
    .div-name.on-air { animation: none; }
  }

  /* The same shape and touch target as .row-del, in the link colour so it
     does not read as another destructive control. */
  .row-open {
    flex: none;
    width: 34px; height: 34px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.05rem; line-height: 1; text-decoration: none;
    background: transparent;
    border: 1px solid #234050; border-radius: 7px;
  }
  .row-open:active { background: #16202c; }

  .div-stats {
    display: grid; grid-template-columns: auto 1fr; gap: 2px 10px;
    padding: 7px 9px;
    font-family: ui-monospace, Menlo, monospace; font-size: 0.72rem;
    color: #cfe3ff; background: #0e141c;
    border: 1px solid #1c2836; border-radius: 7px;
    overflow-wrap: anywhere;
  }
  .div-stats span:nth-child(odd) { color: #8ba7bf; }
  .div-stats .warn-text { color: #fbbf24; }

  button { font-family: inherit; cursor: pointer; -webkit-tap-highlight-color: transparent; }
</style>
