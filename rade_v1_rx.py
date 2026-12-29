#!/usr/bin/env python3
"""
rade_v1_rx.py — RADE V1 receiver for rade_helper.py, with the callsign
======================================================================

Runs radae's own RADE V1 receiver (radae_rxe.py, class radae_rx) exactly as
its command line does — complex f32 8 kHz in on stdin, vocoder features out
on stdout, the status lines on stderr — and also decodes the callsign FreeDV
sends in each over's end of over (rade_text.py). A decoded callsign is
printed on stderr as one line:

    callsign: VK5KVA

radae itself is not changed. Should anything here fail (an older radae
without the EOO calls), the receiver runs as before, without callsigns.

usage: rade_v1_rx.py --radae <path to radae_rxe.py> --model_name <model.pth>
                     [--noauxdata] [-v 2]
"""
import argparse
import os
import struct
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--radae", required=True, help="path to radae's radae_rxe.py")
ap.add_argument("--model_name", required=True)
ap.add_argument("--noauxdata", dest="auxdata", action="store_false")
ap.add_argument("-v", type=int, default=2)
args = ap.parse_args()

radae_rxe = Path(args.radae).expanduser().resolve()
sys.path.insert(0, str(radae_rxe.parent))
sys.path.insert(1, str(Path(__file__).resolve().parent))   # rade_text.py

import numpy as np                       # noqa: E402
import importlib.util                    # noqa: E402

spec = importlib.util.spec_from_file_location("radae_rxe", str(radae_rxe))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)             # its __main__ block does not run

try:
    from rade_text import decode_eoo
except Exception as exc:                 # pragma: no cover
    decode_eoo = None
    print("rade_v1_rx: no callsign decoding (%s)" % exc, file=sys.stderr)

rx = mod.radae_rx(args.model_name, auxdata=args.auxdata, v=args.v)
try:
    n_eoo = int(rx.get_Neoo_bits())
except Exception:
    n_eoo = 0
    decode_eoo = None

floats_out = np.zeros(rx.get_n_floats_out(), dtype=np.float32)
out = sys.stdout.buffer
inp = sys.stdin.buffer
bytes_per = struct.calcsize("ff")
while True:
    nin = rx.get_nin()
    buffer = inp.read(nin * bytes_per)
    if len(buffer) != nin * bytes_per:
        break
    ret = rx.do_radae_rx(np.frombuffer(buffer, np.csingle), floats_out)
    if ret & 1:
        out.write(floats_out)
    if (ret & 2) and decode_eoo is not None and n_eoo:
        try:
            call = decode_eoo(floats_out[:n_eoo])
        except Exception:
            call = None
        if call:
            print("callsign: %s" % call, file=sys.stderr, flush=True)
out.flush()
