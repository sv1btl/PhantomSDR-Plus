"""
fdv_reporter.py — FreeDV Reporter (qso.freedv.org) for the RADE decoders
=========================================================================

The station appears on FreeDV Reporter as a *receive only* station under its
own callsign (site_information.json siteCallsign, else the callsign in
siteSysop) and locator (siteGridSquare), with one row per frequency where a
listener runs the RADE decoder: listeners on the same frequency share a row,
at most MAX_ROWS rows (the frequencies with the most listeners). While a
decoder there is in sync the row says what it hears: RADEV1 / RADEV2, the SNR
and, once known, the callsign.

Off unless the sysop turns it on: admin_config.json "freedv_reporter": true
(admin panel, RADE). Nothing about a listener is reported, only the frequency
and what the decoder hears.

Protocol (FreeDV Reporter, as freedv-gui's FreeDVReporter.cpp, protocol 2):
Socket.IO over a plain WebSocket, spoken by hand (Engine.IO v4):
  auth            {role: report, callsign, grid_square, version, rx_only: true,
                   os, protocol_version: 2}
  freq_change     {freq, sideband}
  rx_report       {callsign, mode, snr}
  message_update  {message}
One connection is one row; closing it removes the row. Checked against
qso.freedv.org on 2026-12-27: one callsign may hold several rows at once.

rade_helper.py calls register / tune / snr / heard / unregister for each
listener's decoder and runs Reporter.run() as a task. Nothing here may break
RADE decoding: every hook swallows its own errors.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import sys
import time
from pathlib import Path

try:
    import websockets
except Exception:  # pragma: no cover - rade_helper needs it anyway
    websockets = None

BASE_DIR = Path(__file__).resolve().parent
URL_WS = os.environ.get("FREEDV_REPORTER_WS",
                        "wss://qso.freedv.org/socket.io/?EIO=4&transport=websocket")
STATUS_FILE = Path(os.environ.get("FREEDV_REPORTER_STATUS",
                                  "/tmp/phantomsdr_freedv_reporter.json"))

MAX_ROWS = int(os.environ.get("FREEDV_REPORTER_ROWS", "4"))
SAME_FREQ_HZ = 300       # listeners within this of each other share a row
SETTLE_S = 10.0          # a listener counts after this long on one frequency
HOLD_S = 30.0            # a row stays this long after its last listener left
SYNC_REPORT_S = 5.0      # rx_report at most this often per row while in sync
HEARD_HOLD_S = 10.0      # the same callsign from several listeners: once
RETRY_S = 15.0
JOIN_WAIT_S = 10.0       # no connection_successful: report anyway after this
MESSAGE = "PhantomSDR-Plus WebSDR, receive only"

CALL_RE = re.compile(r"(?:^|[^A-Z0-9/])((?:[A-Z0-9]{1,4}/)?[A-Z0-9]{0,3}[0-9][A-Z0-9]{0,3}[A-Z](?:/[A-Z0-9]{1,4})?)(?![A-Z0-9/])", re.I)


def _log(msg: str) -> None:
    print("[FreeDV Reporter] " + msg, file=sys.stderr, flush=True)


def _read_json(path: Path) -> dict:
    try:
        with open(path) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _identity() -> tuple[str, str]:
    """(callsign, 6-character locator) from site_information.json."""
    si = _read_json(BASE_DIR / "frontend" / "site_information.json")
    call = str(si.get("siteCallsign") or "").strip().upper()
    if not call:
        sysop = str(si.get("siteSysop") or "")
        m = CALL_RE.search(sysop)
        call = m.group(1).upper() if m else ""
    grid = str(si.get("siteGridSquare") or "").strip()
    if len(grid) >= 6:
        grid = grid[:4].upper() + grid[4:6].lower()
    elif len(grid) >= 4:
        grid = grid[:4].upper()
    else:
        grid = ""
    return call, grid


def _software() -> str:
    try:
        txt = (BASE_DIR / "frontend" / "src" / "lib" / "version.js").read_text()
        m = re.search(r'VERSION\s*=\s*"([^"]+)"', txt)
        if m:
            return "PhantomSDR-Plus " + m.group(1)
    except Exception:
        pass
    return "PhantomSDR-Plus"


def _mode(version: int) -> str:
    return "RADEV2" if version == 2 else "RADEV1"


class _Session:
    __slots__ = ("version", "sideband", "freq", "since", "start", "synced", "snr",
                 "sync_at", "call", "call_at")

    def __init__(self, version: int, sideband: str, freq: int | None):
        self.version = version
        self.sideband = sideband
        self.freq = freq
        self.since = time.monotonic()   # on this frequency since
        self.start = self.since         # decoding since (ranks the rows)
        self.synced = False
        self.snr = 0.0
        self.sync_at = 0.0
        self.call = ""
        self.call_at = 0.0


class _Row:
    """One listing on FreeDV Reporter: one WebSocket connection."""

    def __init__(self, reporter: "Reporter", freq: int, sideband: str):
        self.reporter = reporter
        self.freq = freq
        self.sideband = sideband
        self.members: list[_Session] = []
        self.known: list[_Session] = []   # its last listeners, kept while it waits
        self.last_member = time.monotonic()
        self.connected = False
        self.closed = False
        self.sent_freq = None
        self.last_sync_report = 0.0
        self.last_heard: dict[str, float] = {}
        self.ws = None
        self.task = asyncio.create_task(self._run())

    def close(self) -> None:
        """Leave the list: a clean WebSocket close, then stop the task."""
        self.closed = True
        asyncio.create_task(self._close())

    async def _close(self) -> None:
        ws = self.ws
        if ws is not None:
            try:
                await asyncio.wait_for(ws.close(), timeout=3.0)
            except Exception:
                pass
        self.task.cancel()

    async def _send(self, name: str, data: dict) -> None:
        if self.ws is None or not self.connected:
            return
        try:
            await self.ws.send("42" + json.dumps([name, data]))
        except Exception:
            pass

    async def _run(self) -> None:
        while not self.closed:
            call, grid = self.reporter.identity
            if not call or not grid or self.reporter.refused == (call, grid):
                await asyncio.sleep(RETRY_S)
                continue
            auth = {"role": self.reporter.ROLE, "callsign": call, "grid_square": grid,
                    "version": _software(), "rx_only": True, "os": "Linux",
                    "protocol_version": 2}
            try:
                async with websockets.connect(self.reporter.URL, open_timeout=15,
                                              ping_interval=None,
                                              max_size=2 ** 22) as ws:
                    self.ws = ws
                    joined_at = None
                    self.connected = False
                    self.sent_freq = None
                    async for msg in ws:
                        m = msg if isinstance(msg, str) else msg.decode("utf-8", "replace")
                        if m.startswith("0"):
                            await ws.send("40" + json.dumps(auth))
                        elif m == "2":
                            await ws.send("3")
                        elif m.startswith("40"):
                            joined_at = time.monotonic()
                            asyncio.create_task(self._join_later(ws))
                        elif m.startswith("42"):
                            try:
                                ev = json.loads(m[2:])
                            except Exception:
                                ev = None
                            if isinstance(ev, list) and ev and ev[0] == "connection_successful":
                                await self._join(ws)
                        elif m.startswith("44"):
                            try:
                                why = json.loads(m[2:]).get("message", "")
                            except Exception:
                                why = ""
                            self.reporter.refused = (call, grid)
                            self.reporter.log("%s refused to list %s (%s); not reporting until the callsign or locator change"
                                 % (self.reporter.HOST, call, why or "no reason given"))
                            break
                        elif m.startswith("41"):
                            break
                        if self.reporter.identity != (call, grid):
                            break   # new callsign / locator: connect again with them
            except asyncio.CancelledError:
                break
            except Exception as exc:
                if self.connected:
                    self.reporter.log("%.4f MHz: connection lost (%s)" % (self.freq / 1e6, exc))
            finally:
                if self.connected:
                    self.reporter.log("%.4f MHz: no longer listed" % (self.freq / 1e6))
                self.connected = False
                self.ws = None
            if not self.closed:
                await asyncio.sleep(RETRY_S)

    async def _join_later(self, ws) -> None:
        await asyncio.sleep(JOIN_WAIT_S)
        if self.ws is ws and not self.connected:
            await self._join(ws)

    async def _join(self, ws) -> None:
        if self.ws is not ws or self.connected:
            return
        self.connected = True
        self.reporter.log("listed as %s, receive only, on %.4f MHz" % (self.reporter.identity[0], self.freq / 1e6))
        await self._send("message_update", {"message": self.reporter.MESSAGE})
        await self.reporter.on_join(self)
        await self.update()

    async def update(self) -> None:
        """Tell the reporter site what changed: the frequency, what is heard."""
        if not self.connected:
            return
        if self.sent_freq != (self.freq, self.sideband):
            self.sent_freq = (self.freq, self.sideband)
            await self._send("freq_change", {"freq": int(self.freq), "sideband": self.sideband})
        now = time.monotonic()
        synced = [s for s in self.members if s.synced]
        if synced and now - self.last_sync_report >= self.reporter.SYNC_REPORT_S:
            best = max(synced, key=lambda s: s.snr)
            # a V2 callsign streams for the whole over: it goes with every
            # report while that decoder stays in sync (as FreeDV does)
            call = best.call if (best.version >= 2 and best.call) else ""
            self.last_sync_report = now
            await self._send("rx_report", {"callsign": call, "mode": self.reporter.mode_name(best.version),
                                           "snr": int(round(best.snr))})

    async def heard(self, s: _Session, call: str, snr: float) -> None:
        now = time.monotonic()
        if now - self.last_heard.get(call, -1e9) < HEARD_HOLD_S:
            return
        self.last_heard[call] = now
        self.last_sync_report = now
        await self._send("rx_report", {"callsign": call, "mode": self.reporter.mode_name(s.version),
                                       "snr": int(round(snr))})


class Reporter:
    # What differs between report sites. These are FreeDV Reporter's; the
    # NORA map (nora_reporter.py) speaks the same protocol with its own.
    NAME = "FreeDV Reporter"
    HOST = "qso.freedv.org"
    URL = URL_WS
    ROLE = "report"
    MESSAGE = MESSAGE
    SYNC_REPORT_S = SYNC_REPORT_S
    CONFIG_KEY = "freedv_reporter"
    STATUS_FILE = STATUS_FILE

    def mode_name(self, version: int) -> str:
        return _mode(version)

    async def on_join(self, row: "_Row") -> None:
        """Called once a row is listed, before its first report."""

    def eligible(self, s: "_Session") -> bool:
        """Whether this listener's decoder may be reported."""
        return True

    def log(self, msg: str) -> None:
        print("[%s] %s" % (self.NAME, msg), file=sys.stderr, flush=True)

    def __init__(self) -> None:
        self.sessions: dict[str, _Session] = {}
        self.rows: list[_Row] = []
        self.enabled = False
        self.identity = ("", "")
        self.refused = None
        self._cfg_mtime = None
        self._status = None
        self._status_at = 0.0

    # ── hooks for rade_helper.py ───────────────────────────────────────────
    def register(self, sid: str, version: int, sideband: str, freq) -> None:
        try:
            self.sessions[sid] = _Session(2 if version == 2 else 1, _sb(sideband), _hz(freq))
        except Exception:
            pass

    def tune(self, sid: str, freq, sideband=None) -> None:
        s = self.sessions.get(sid)
        if not s:
            return
        f = _hz(freq)
        if f and (s.freq is None or abs(f - s.freq) > 50):
            s.freq = f
            s.since = time.monotonic()
            s.synced = False
            s.call = ""
        if sideband:
            s.sideband = _sb(sideband)

    def snr(self, sid: str, synced: bool, snr: float) -> None:
        s = self.sessions.get(sid)
        if not s:
            return
        s.synced = bool(synced)
        if synced:
            s.snr = float(snr)
            s.sync_at = time.monotonic()
        else:
            s.call = ""

    def heard(self, sid: str, call: str, snr) -> None:
        """A callsign decoded by this listener's decoder (V1 end of over, or V2 text)."""
        s = self.sessions.get(sid)
        if not s or not call or not self.eligible(s):
            return
        s.call = str(call).upper()
        s.call_at = time.monotonic()
        for row in self.rows:
            if s in row.members:
                asyncio.create_task(row.heard(s, s.call, float(snr if snr is not None else s.snr)))

    def unregister(self, sid: str) -> None:
        self.sessions.pop(sid, None)

    # ── the loop ───────────────────────────────────────────────────────────
    def _read_settings(self) -> None:
        cfg_path = BASE_DIR / "admin_config.json"
        try:
            mt = cfg_path.stat().st_mtime
        except Exception:
            mt = None
        if mt != self._cfg_mtime:
            self._cfg_mtime = mt
            on = bool(_read_json(cfg_path).get(self.CONFIG_KEY, False))
            if on != self.enabled:
                self.log("turned %s" % ("on" if on else "off"))
            self.enabled = on
        ident = _identity()
        if ident != self.identity:
            self.identity = ident
            self.refused = None

    def _clusters(self) -> list[dict]:
        now = time.monotonic()
        live = [s for s in self.sessions.values()
                if s.freq and now - s.since >= SETTLE_S and self.eligible(s)]
        live.sort(key=lambda s: s.freq)
        groups: list[list[_Session]] = []
        for s in live:
            if groups and s.freq - groups[-1][0].freq <= SAME_FREQ_HZ:
                groups[-1].append(s)
            else:
                groups.append([s])
        out = []
        for g in groups:
            freqs = [s.freq for s in g]
            freq = max(set(freqs), key=freqs.count)       # the most common dial
            sbs = [s.sideband for s in g]
            out.append({"freq": freq, "sideband": max(set(sbs), key=sbs.count),
                        "members": g, "start": min(s.start for s in g)})
        # the most listeners first; then a frequency already listed (no
        # churn), then the one decoded longest
        listed = lambda c: any(abs(r.freq - c["freq"]) <= SAME_FREQ_HZ
                               or any(m in r.known for m in c["members"]) for r in self.rows)
        out.sort(key=lambda c: (-len(c["members"]), not listed(c), c["start"]))
        return out[:MAX_ROWS]

    async def _step(self) -> None:
        self._read_settings()
        now = time.monotonic()
        want = self._clusters() if (self.enabled and websockets is not None
                                    and self.identity[0] and self.identity[1]) else []
        free = list(self.rows)
        for c in want:
            # the row on this frequency, else the row these listeners had
            # (a listener who retuned takes the row along: one freq_change)
            row = min((r for r in free if abs(r.freq - c["freq"]) <= SAME_FREQ_HZ),
                      key=lambda r: abs(r.freq - c["freq"]), default=None)
            if row is None:
                row = next((r for r in free if any(m in r.known for m in c["members"])), None)
            if row is None and len(self.rows) < MAX_ROWS:
                row = _Row(self, c["freq"], c["sideband"])
                self.rows.append(row)
            elif row is None:
                continue
            else:
                free.remove(row)
            row.freq, row.sideband, row.members = c["freq"], c["sideband"], c["members"]
            row.known = list(c["members"])
            row.last_member = now
        for row in free:
            row.members = []
            if not self.enabled or now - row.last_member >= HOLD_S:
                row.close()
                self.rows.remove(row)
        for row in self.rows:
            try:
                await row.update()
            except Exception:
                pass
        self._write_status()

    def _write_status(self) -> None:
        st = {"enabled": self.enabled, "callsign": self.identity[0], "locator": self.identity[1],
              "refused": bool(self.refused and self.refused == self.identity),
              "rows": [{"freq": r.freq, "sideband": r.sideband, "listeners": len(r.members),
                        "listed": r.connected,
                        "synced": any(s.synced for s in r.members)} for r in self.rows]}
        now = time.monotonic()
        if st == self._status and now - self._status_at < 20:
            return
        self._status, self._status_at = st, now
        try:
            tmp = self.STATUS_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps(dict(st, updated=int(time.time()))))
            tmp.replace(self.STATUS_FILE)
        except Exception:
            pass

    async def run(self) -> None:
        if websockets is None:
            self.log("python websockets missing: not reporting")
            return
        while True:
            try:
                await self._step()
            except asyncio.CancelledError:
                for r in self.rows:
                    r.close()
                raise
            except Exception as exc:
                self.log("error: %s" % exc)
            await asyncio.sleep(1.0)


def _hz(v):
    try:
        f = int(round(float(v)))
        return f if 100_000 <= f <= 3_000_000_000 else None
    except Exception:
        return None


def _sb(v) -> str:
    v = str(v or "").upper()
    return "LSB" if v.startswith("L") else "USB"


REPORTER = Reporter()
