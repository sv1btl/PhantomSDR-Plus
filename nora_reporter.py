"""
nora_reporter.py — the NORA map (hamdv.rfcake.com) for NORA V2, Mondrian, PACE V1
===================================================================================

hamdv.rfcake.com is the live map of digital voice stations run by NORA V2's
author (Pieter Ibelings, N4IP). Like fdv_reporter.py does for FreeDV Reporter,
this lists the station there as *receive only* under its own callsign and
locator, with one row per frequency where listeners run the NORA V2 decoder
(at most MAX_ROWS rows), saying what they hear: NORAV2 (or MONDRIAN1 for the
author's wider Mondrian, PACEV1 for his 600 Hz PACE V1), the SNR and, once
decoded, the callsign.

NORA V2, Mondrian and PACE V1 are decoded in each listener's browser
(frontend/src/nora2.worker.js, mondrian.worker.js, pace.worker.js), not here. The page tells rade_helper.py what its decoder hears over a small
"nora" connection, and rade_helper.py calls the same hooks as for RADE. Since
a browser could claim anything, a listener is reported only while the
station's own listener list (/users of the receivers) shows a listener with
the same decoder ("NORA V2", "Mondrian" or "PACE V1") within SAME_FREQ_HZ of that
frequency.

The author's rules (docs/reporting.md of github.com/ibelinp/nora-vocoder):
  - off until the operator turns it on, and turning on FreeDV Reporter is not
    consent for this map: admin_config.json "nora_reporter" (default off);
  - report only while NORA is on (rows exist only while listeners decode);
  - mode NORAV2 / MONDRIAN1 (Mondrian Lite sends MONDRIAN1 too) / PACEV1
    (docs/reporting.md of github.com/ibelinp/pace-vocoder), never reported
    to FreeDV Reporter, never one as another;
  - the station appears with its first tx_report: one with transmitting
    false is sent when a row is listed;
  - rx_report while in sync, about once a second, callsign "" until decoded;
  - at most 4 connections from one address, 5 messages a second.

Protocol: the FreeDV Reporter one (Socket.IO v4 over a plain WebSocket) with
role "report_wo" — see fdv_reporter.py.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import time
import urllib.request
from pathlib import Path

import fdv_reporter as _fdv
from fdv_reporter import Reporter, _Session, _hz, BASE_DIR, SAME_FREQ_HZ


class NoraReporter(Reporter):
    NAME = "NORA map"
    HOST = "hamdv.rfcake.com"
    URL = os.environ.get("NORA_REPORTER_WS",
                         "wss://hamdv.rfcake.com/socket.io/?EIO=4&transport=websocket")
    ROLE = "report_wo"
    MESSAGE = "PhantomSDR-Plus WebSDR, receive only"
    SYNC_REPORT_S = 1.0
    CONFIG_KEY = "nora_reporter"
    STATUS_FILE = Path(os.environ.get("NORA_REPORTER_STATUS",
                                      "/tmp/phantomsdr_nora_reporter.json"))
    USERS_EVERY_S = 5.0

    # Session "version": 2 = NORA V2, 3 = Mondrian, 4 = PACE V1.
    MODES = {2: "NORAV2", 3: "MONDRIAN1", 4: "PACEV1"}
    DECODERS = {2: "NORA V2", 3: "MONDRIAN", 4: "PACE V1"}

    def __init__(self) -> None:
        super().__init__()
        self._listeners: list[tuple[int, str]] = []   # (dial Hz, decoder) from /users
        self._users_at = 0.0

    def mode_name(self, version: int) -> str:
        return self.MODES.get(version, "NORAV2")

    def _row_mode(self, row) -> str:
        members = row.members or row.known
        synced = [s for s in members if s.synced]
        pick = max(synced, key=lambda s: s.snr) if synced else (members[0] if members else None)
        return self.mode_name(pick.version) if pick else "NORAV2"

    async def on_join(self, row) -> None:
        # The map shows a station from its first tx_report on, and lists it
        # under that mode: a row whose listeners change mode sends another.
        row.tx_mode = self._row_mode(row)
        await row._send("tx_report", {"mode": row.tx_mode, "transmitting": False})

    def eligible(self, s: _Session) -> bool:
        dec = self.DECODERS.get(s.version, "")
        return bool(s.freq) and any(abs(s.freq - f) <= SAME_FREQ_HZ and d == dec
                                    for f, d in self._listeners)

    # ── hooks for rade_helper.py ───────────────────────────────────────────
    def register_nora(self, sid: str, freq, mode: str = "nora2") -> None:
        self.register(sid, 2, "USB", freq)
        s = self.sessions.get(sid)
        m = str(mode).lower()
        if s and m == "mondrian":
            s.version = 3
        elif s and m == "pace":
            s.version = 4

    def status(self, sid: str, sync: bool, snr, call: str = "") -> None:
        s = self.sessions.get(sid)
        if not s:
            return
        try:
            snr = max(-30.0, min(60.0, float(snr)))
        except Exception:
            snr = s.snr
        self.snr(sid, bool(sync), snr)
        if call and call != s.call:
            self.heard(sid, call, snr)
        elif sync and call:
            s.call = call   # V2: the callsign goes with every report of the over

    # ── the station's own listener list ────────────────────────────────────
    def _ports(self) -> list[int]:
        ports = set()
        try:
            txt = (BASE_DIR / "receivers.toml").read_text()
            for m in re.finditer(r"^\s*port\s*=\s*(\d+)", txt, re.M):
                ports.add(int(m.group(1)))
        except Exception:
            pass
        try:
            cfg = json.loads((BASE_DIR / "admin_config.json").read_text())
            if cfg.get("public_port"):
                ports.add(int(cfg["public_port"]))
        except Exception:
            pass
        return sorted(ports) or [8901]

    def _fetch_listeners(self) -> list[tuple[int, str]]:
        out = []
        for port in self._ports():
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/users" % port, timeout=3) as r:
                    d = json.load(r)
            except Exception:
                continue
            for u in (d.get("users") or []) if isinstance(d, dict) else []:
                dec = str(u.get("decoder") or "").upper() if isinstance(u, dict) else ""
                if dec in self.DECODERS.values():
                    f = _hz(u.get("freq_hz"))
                    if f:
                        out.append((f, dec))
        return out

    async def _step(self) -> None:
        now = time.monotonic()
        if self.sessions and now - self._users_at >= self.USERS_EVERY_S:
            self._users_at = now
            try:
                self._listeners = await asyncio.to_thread(self._fetch_listeners)
            except Exception:
                pass
        elif not self.sessions:
            self._listeners = []
        await super()._step()
        for row in self.rows:
            if row.connected and row.members and getattr(row, "tx_mode", None):
                mode = self._row_mode(row)
                if mode != row.tx_mode:
                    row.tx_mode = mode
                    await row._send("tx_report", {"mode": mode, "transmitting": False})


REPORTER = NoraReporter()
