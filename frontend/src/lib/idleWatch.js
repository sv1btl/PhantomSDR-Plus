// Time Limiter, the page's half. The receiver disconnects a listener who has
// not used the page for longer than the sysop allows (admin panel → Users →
// TIME LIMITER; src/websocket.cpp idle_sweep). It can only see what the page
// tells it, so the page reports real use: a click, a key, a touch, the
// wheel, or a CAT knob (poke()); not a mouse that only moves. Plain
// listening, or a decoder running on its own, is not use.
//
// One "activity" goes out as soon as the watch starts — that is what puts the
// session under the limit at all — and after that at most every 30 s while
// the listener is active, so the server's clock is never more than 30 s
// behind. When the receiver warns that the limit is near, the next sign of
// life is reported at once and the warning is taken down.
//
// Nothing here closes anything or reconnects: the receiver closes with code
// 4005, and the page shows its "Connect again" screen (refused.js isIdle).

const SEND_EVERY_MS = 30000
// A mouse that only moves over the page is not use: a visible window the
// pointer passes over on its way elsewhere would keep the session alive for
// ever. A click, a key, the wheel or a touch is.
const EVENTS = ['pointerdown', 'keydown', 'wheel', 'touchstart']

export function startIdleWatch (audio, { onWarn, onClear } = {}) {
  let lastSent = 0
  let warned = false

  const send = () => {
    lastSent = Date.now()
    try { audio.sendActivity() } catch (_) {}
  }

  const poke = () => {
    if (warned) {
      warned = false
      send()
      try { onClear && onClear() } catch (_) {}
      return
    }
    if (Date.now() - lastSent >= SEND_EVERY_MS) send()
  }

  const opts = { capture: true, passive: true }
  for (const ev of EVENTS) window.addEventListener(ev, poke, opts)

  audio.onIdleNotice = (n) => {
    if (!n || !(n.warn > 0)) return
    warned = true
    try { onWarn && onWarn(Number(n.warn), Number(n.limit) || 0) } catch (_) {}
  }

  send()

  return {
    poke,
    stop () {
      for (const ev of EVENTS) window.removeEventListener(ev, poke, opts)
      if (audio.onIdleNotice) audio.onIdleNotice = null
    }
  }
}
