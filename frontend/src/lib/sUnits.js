// S-unit reference by frequency — IARU Region 1 Technical Recommendation R.1:
// S9 is -73 dBm below 30 MHz and -93 dBm above, 6 dB per S-unit on both.
//
// The S-meters are drawn on the HF scale (S9 = -73 dBm). Above 30 MHz the
// signal is lifted by the 20 dB difference before it is placed on that scale,
// so the needle and the bar read VHF S-units. The dBm and dBuV figures are
// not touched: they stay as measured, and the per-receiver offsets in
// config.toml remain the dBm calibration.
export const VHF_S9_LIFT_DB = 20

/** dB to add to a level before mapping it to S-units at this frequency. */
export function sUnitLiftDb (frequencyHz) {
  return Number(frequencyHz) > 30e6 ? VHF_S9_LIFT_DB : 0
}

// ── The VHF/UHF meter gate ───────────────────────────────────────────────────
// A VHF/UHF transceiver's meter rests at 0 on an empty channel: its scale
// starts above the noise floor. A receiver can do the same here: above 60 MHz
// the needle and the bar then stay at 0 until a signal stands GATE_DB above
// the noise in the passband, and read the signal as usual after that. The dBm, dBuV, SNR and NF
// figures always show the measured values. Below 60 MHz, and whenever the SNR
// is not known, the meters are never gated.
//
// OFF by default: a calibrated meter showing the real band noise is the more
// honest reading. siteSMeterGateDb in the receiver's site_information.json
// switches it on with that threshold in dB (6 is a good value); absent or 0 =
// off.
import { siteInfo } from '../siteInfo.js'

export const METER_GATE_ABOVE_HZ = 60e6
// Read at each call: the receiver (and its site information) can change
// without a page reload.
function gateDb () {
  const g = Number(siteInfo.siteSMeterGateDb)
  return Number.isFinite(g) ? g : 0
}

/**
 * Should the meters show 0? `wasGated` is the previous answer: the gate opens
 * at METER_GATE_DB and closes 2 dB lower, so a signal right at the threshold
 * does not make the needle flicker.
 */
export function meterGated (wasGated, frequencyHz, snrDb) {
  const gate = gateDb()
  if (!(gate > 0)) return false
  if (!(Number(frequencyHz) > METER_GATE_ABOVE_HZ)) return false
  if (!Number.isFinite(snrDb)) return false
  return wasGated ? snrDb < gate : snrDb < gate - 2
}

// The printed S-meter scales. Every face (round needle, digital bar, phone
// bar, /mobile bar) labels S1 3 5 7 9 +20 +40 +60, evenly spaced: 6 dB per
// S-unit up to S9 = -73 dBm, then 20 dB per label to +60 = -13 dBm. The
// needle and the bars go to the dBm position on those labels, so they read
// the same as the dBm figure printed beside them.

// dBm -> 0..100 along the dial (S1 at 0, S9 at 4/7, +60 at 100).
export function dialPosition (dbm) {
  if (!Number.isFinite(dbm)) return 0
  const step = 100 / 7
  const p = dbm <= -73 ? (dbm + 121) / 12 * step : 4 * step + (dbm + 73) / 20 * step
  return Math.min(Math.max(p, 0), 100)
}

// dBm -> lit segments of a 30-segment bar (6 px + 3 px gap, labels at 16.70 px
// steps: S1 at 1 step, S9 at 9, +20/+40/+60 two steps apart). Below S1 the
// bar runs down to empty at S0 (-127 dBm).
const LABEL_STEP = 16.6970588235
export function barSegments (dbm) {
  if (!Number.isFinite(dbm)) return 0
  const s1 = LABEL_STEP, s9 = 9 * LABEL_STEP
  let x
  if (dbm <= -121) x = s1 * Math.max(0, (dbm + 127) / 6)
  else if (dbm <= -73) x = s1 + (dbm + 121) * (s9 - s1) / 48
  else x = s9 + (dbm + 73) * (2 * LABEL_STEP) / 20
  return Math.max(0, Math.min(30, Math.floor((x - 3) / 9) + 1))
}

// ── Peak hold (the "PK" window) ──────────────────────────────────────────────
// On by default (the sysop's choice, 2026-12-15): the listener switches it off
// or on again by clicking the PK window (the round and the digital meter) or
// the PK corner of the /mobile bar, and the choice is kept in this browser. All levels here are dBm already lifted by
// sUnitLiftDb(), i.e. on the HF scale the meters are drawn on.
export const PEAK_STORE_KEY = 'smeterPeakHold'
export const PEAK_HOLD_MS = 1000

export function loadPeakOn () {
  try { return localStorage.getItem(PEAK_STORE_KEY) !== '0' } catch (e) { return true }
}
export function savePeakOn (on) {
  try { localStorage.setItem(PEAK_STORE_KEY, on ? '1' : '0') } catch (e) {}
}

/**
 * A peak tracker. The peak jumps to every new high and stays there
 * PEAK_HOLD_MS; after that it falls toward the signal at fallDbPerS
 * (Infinity = drops straight to the present level, as the bars do).
 */
export function createPeakHold (fallDbPerS = Infinity) {
  let peak = -Infinity, at = 0, last = 0
  return {
    update (db, now) {
      if (!Number.isFinite(db)) db = -200
      const dt = last ? Math.max(0, (now - last) / 1000) : 0
      last = now
      if (db >= peak) { peak = db; at = now }
      else if (now - at > PEAK_HOLD_MS) {
        peak = fallDbPerS === Infinity ? db : Math.max(db, peak - fallDbPerS * dt)
        if (fallDbPerS === Infinity) at = now
      }
      return peak
    },
    reset () { peak = -Infinity; at = 0; last = 0 },
    get value () { return peak }
  }
}

/** The PK window's text: "S7" up to S9, "9+20" above it. */
export function peakText (db) {
  if (!Number.isFinite(db) || db < -150) return '--'
  const over = Math.round(db + 73)
  if (over > 0) return `9+${over}`
  return `S${Math.max(0, Math.round(9 + (db + 73) / 6))}`
}

/** The same for a screen reader: "S9 plus 20". */
export function peakSpoken (db) {
  const t = peakText(db)
  return t === '--' ? 'no reading' : t.replace(/^9\+/, 'S9 plus ')
}

/** The peak the meter on screen holds now, for Alt+Shift+S (a11y.js):
 *  on = peak hold switched on, db = the held level on the S scale. */
export const peakNow = { on: true, db: NaN }

/** White up to S9, red above it (the held segment of the bars). */
export function peakColour (db) {
  return Number.isFinite(db) && Math.round(db + 73) > 0 ? '#ff2a2a' : '#ffffff'
}
