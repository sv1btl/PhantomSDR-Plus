// Disconnect button + Sleep timer, shared by the main page and /mobile.
//
// leaveReceiver(why) ends this listener's session by leaving the page for
// /disconnected.html: every socket the page holds (audio, waterfall, events,
// chat, previews, helpers) closes with it, so the slot is free at once. That
// page has a "Connect again" button back to the address left behind. Nothing
// reconnects by itself.
//
// createSleepTimer() is the radio-style sleep function: Off / 15 / 30 / 60 /
// 90 min, kept in this browser only. A minute before the end onWarn(secs) is
// called (the page shows "Keep listening"); keepListening() starts the same
// time again. onFire() is called at the end.

export const SLEEP_CHOICES = [15, 30, 60, 90];
const WARN_S = 60;

export function leaveReceiver(why = "self") {
  const back = window.location.href;
  const q = "why=" + encodeURIComponent(why) + "&back=" + encodeURIComponent(back);
  window.location.replace("/disconnected.html?" + q);
}

/** "29 minutes", "1 minute", "45 seconds" — for buttons and the screen reader. */
export function sleepLeftSpoken(secs) {
  secs = Math.max(0, Math.round(secs));
  if (secs < 60) return `${secs} second${secs === 1 ? "" : "s"}`;
  const m = Math.ceil(secs / 60);
  return `${m} minute${m === 1 ? "" : "s"}`;
}

export function createSleepTimer({ onTick, onWarn, onFire } = {}) {
  let minutes = 0;
  let endAt = 0;
  let timer = null;
  let warned = false;

  function left() {
    return endAt ? Math.max(0, (endAt - Date.now()) / 1000) : 0;
  }
  function tick() {
    const s = left();
    if (!endAt) return;
    if (s <= 0) {
      stop();
      if (onFire) onFire();
      return;
    }
    if (!warned && s <= WARN_S) {
      warned = true;
      if (onWarn) onWarn(Math.round(s));
    }
    if (onTick) onTick(s, minutes);
  }
  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    endAt = 0;
    minutes = 0;
    warned = false;
    if (onTick) onTick(0, 0);
  }
  function start(min) {
    stop();
    min = Number(min) || 0;
    if (min <= 0) return;
    minutes = min;
    endAt = Date.now() + min * 60 * 1000;
    timer = setInterval(tick, 1000);
    tick();
  }
  return {
    start,
    stop,
    keepListening() { if (minutes) start(minutes); },
    get minutes() { return minutes; },
    get secondsLeft() { return left(); },
  };
}
