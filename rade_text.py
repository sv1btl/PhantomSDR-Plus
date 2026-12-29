"""
rade_text.py — the callsign in a RADE V1 end of over (FreeDV "RADE text")
==========================================================================

FreeDV sends the operator's callsign in the end-of-over (EOO) frame of a
RADE V1 over. This decodes it from the EOO soft bits the RADE V1 receiver
produces (radae_rxe.py: do_radae_rx() returns bit 2 and fills floats_out),
so a receive-only station can tell FreeDV Reporter who it heard.

A Python port of freedv-gui src/pipeline/rade_text.c (Mooneer Salem,
LGPL-2.1) and the codec2 parts it uses: the LDPC code HRA_56_56
(src/HRA_56_56.c), its encoder and sum-product decoder (src/mpdecode_core.c:
encode, init_c_v_nodes, SumProduct, Demod2D, Somap, symbols_to_llrs;
Matthew C. Valenti, Rohit Iyer Seshadri, David Rowe) and the interleaver
(src/gp_interleaver.c, David Rowe, LGPL-2.1). Kept line for line so the
results are FreeDV's, quirks included. LGPL-2.1: see those projects.

Frame: CRC-8 (8 bits) + 8 characters x 6 bits = 56 bits, LDPC(112,56),
56 QPSK symbols interleaved (b = 37), then the rest of the EOO filled with
1+0j. RADE V2 has no EOO data channel: its callsign comes another way.
"""
from __future__ import annotations

import math

LDPC_BITS = 112
MAX_LEN = 8
NSYM = LDPC_BITS // 2          # 56 QPSK symbols

# codec2 HRA_56_56 (H_rows / H_cols, column-major, 1-based)
H_ROWS = [
    4, 33, 22, 2, 7, 12, 15, 41, 6, 2, 8, 4, 1, 7, 20, 10, 2, 1, 28,
    7, 3, 25, 18, 19, 17, 15, 8, 13, 9, 12, 39, 6, 17, 32, 3, 6, 10, 18,
    4, 34, 1, 14, 9, 5, 15, 12, 5, 35, 5, 17, 16, 36, 20, 9, 34, 33, 14,
    46, 39, 27, 43, 22, 19, 45, 16, 23, 31, 52, 3, 8, 51, 13, 31, 11, 31, 36,
    11, 28, 30, 21, 38, 26, 42, 29, 23, 33, 45, 19, 28, 40, 10, 23, 41, 25, 29,
    36, 29, 49, 38, 11, 30, 42, 16, 37, 49, 35, 18, 47, 24, 25, 54, 34, 41, 55,
    47, 44, 56, 46, 20, 55, 21, 40, 37, 53, 13, 32, 52, 22, 32, 24, 44, 42, 49,
    38, 48, 24, 56, 48, 50, 39, 26, 50, 54, 26, 37, 56, 14, 27, 46, 44, 45, 43,
    53, 52, 40, 21, 51, 47, 30, 50, 51, 43, 27, 54, 53, 48, 55, 35,
]
H_COLS = [
    13, 4, 13, 1, 44, 9, 5, 11, 29, 16, 18, 6, 13, 1, 7, 9, 25, 23, 7,
    7, 9, 3, 10, 18, 22, 26, 4, 19, 28, 23, 11, 14, 2, 40, 48, 20, 11, 22,
    3, 10, 1, 20, 5, 4, 8, 2, 3, 23, 21, 27, 15, 12, 12, 31, 2, 5, 18,
    10, 21, 12, 47, 32, 14, 14, 43, 35, 21, 30, 16, 35, 26, 47, 33, 38, 24, 15,
    24, 6, 29, 24, 38, 29, 36, 22, 39, 45, 17, 17, 30, 55, 50, 40, 33, 25, 28,
    34, 8, 27, 40, 19, 31, 6, 46, 26, 42, 30, 45, 15, 41, 52, 8, 25, 41, 17,
    35, 39, 49, 36, 20, 27, 54, 37, 44, 46, 28, 42, 45, 51, 50, 51, 32, 53, 44,
    16, 36, 53, 54, 32, 51, 33, 41, 47, 19, 34, 56, 56, 56, 52, 48, 43, 31, 43,
    37, 46, 50, 38, 39, 37, 52, 54, 49, 48, 49, 42, 53, 55, 55, 34,
]

MAX_ITER = 100                 # HRA_56_56_MAX_ITER
CODE_LENGTH = 112
NP = 56                        # NumberParityBits
NROWS_HCOLS = 56
MAX_ROW_W = 3
MAX_COL_W = 3


# ---- 6-bit character set (rade_text.c) ------------------------------------
def _to_ota(text: str) -> list[int]:
    out = []
    for ch in str(text or ""):
        if len(out) >= MAX_LEN:
            break
        c = ord(ch)
        if c == 0:
            break
        if 38 <= c <= 47:
            out.append(c - 37)
        elif 48 <= c <= 57:
            out.append(c - 48 + 10)
        elif 65 <= c <= 90:
            out.append(c - 65 + 20)
        elif 97 <= c <= 122:
            out.append(c - 97 + 20)
    return out


def _from_ota(codes) -> str:
    s = ""
    for c in codes:
        if c == 0:
            break
        if 1 <= c <= 9:
            s += chr(c + 37)
        elif 10 <= c <= 19:
            s += chr(c - 10 + 48)
        elif 20 <= c <= 46:
            s += chr(c - 20 + 65)
    return s


def _crc8(codes, length: int) -> int:
    crc = 0
    for k in range(length):
        ch = codes[k] & 0xff
        if ch == 0:
            break
        crc ^= ch
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1d) & 0xff if (crc & 0x80) else (crc << 1) & 0xff
    return crc


# ---- interleaver (gp_interleaver.c) ----------------------------------------
def _next_prime(n: int) -> int:
    p = n + 1
    while True:
        if all(p % d for d in range(2, int(math.isqrt(p)) + 1)):
            return p
        p += 1


IB = _next_prime(int(NSYM / 1.62))   # 37


# ---- LDPC encoder (mpdecode_core.c encode) ----------------------------------
def _ldpc_encode(ibits):
    pbits = [0] * NP
    prev = 0
    for p in range(NP):
        par = 0
        for i in range(MAX_ROW_W):
            ind = H_ROWS[p + i * NP]
            if ind:
                par += ibits[ind - 1]
        tmp = (par + prev) & 1
        prev = tmp
        pbits[p] = tmp
    return pbits


# ---- LDPC decoder (mpdecode_core.c, dec_type 0: phi0 sum-product) ---------
def _phi0(x: float) -> float:
    if x > 10:
        return 0.0
    if x < 9.08e-5:
        return 10.0
    if x > 9:
        return 1.6881e-4
    if x > 8:
        return 4.5887e-4
    if x > 7:
        return 1.2473e-3
    if x > 6:
        return 3.3906e-3
    if x > 5:
        return 9.2168e-3
    z = math.exp(x)
    return math.log((z + 1) / (z - 1))


class _Sub:
    __slots__ = ("index", "socket", "message", "sign")

    def __init__(self):
        self.index = 0
        self.socket = 0
        self.message = 0.0
        self.sign = 0


def _build_graph(inp):
    # HRA_56_56: NumberRowsHcols == CodeLength? No (56 != 112), so H1 = 1
    H1 = 0 if NROWS_HCOLS == CODE_LENGTH else 1
    shift = (NP + NROWS_HCOLS) - CODE_LENGTH if H1 else 0   # 0 for HRA_56_56
    c = []
    for i in range(NP):
        count = sum(1 for j in range(MAX_ROW_W) if H_ROWS[i + j * NP] > 0)
        degree = count
        if H1:
            degree = count + 1 if i == 0 else count + 2
        c.append({"degree": degree, "subs": []})
    for i in range(NP):
        n = c[i]
        n["subs"] = [_Sub() for _ in range(n["degree"])]
        if H1:
            for j in range(n["degree"] - 2):
                n["subs"][j].index = H_ROWS[i + j * NP] - 1
            j = n["degree"] - 2
            n["subs"][j].index = H_ROWS[i + j * NP] - 1 if i == 0 else (CODE_LENGTH - NP) + i - 1
            j = n["degree"] - 1
            n["subs"][j].index = (CODE_LENGTH - NP) + i
        else:
            for j in range(n["degree"]):
                n["subs"][j].index = H_ROWS[i + j * NP] - 1
    v = []
    for i in range(CODE_LENGTH - NP + shift):
        count = sum(1 for j in range(MAX_COL_W) if H_COLS[i + j * NROWS_HCOLS] > 0)
        v.append({"degree": count, "initial": 0.0, "subs": []})
    for i in range(CODE_LENGTH - NP + shift, CODE_LENGTH):
        if H1:
            degree = 2 if i != CODE_LENGTH - 1 else 1
        else:
            degree = sum(1 for j in range(MAX_COL_W) if H_COLS[i + j * NROWS_HCOLS] > 0)
        v.append({"degree": degree, "initial": 0.0, "subs": []})
    for i in range(CODE_LENGTH):
        n = v[i]
        n["initial"] = inp[i]
        count = 0
        for j in range(n["degree"]):
            s = _Sub()
            if H1 and i >= CODE_LENGTH - NP + shift:
                s.index = i - (CODE_LENGTH - NP + shift) + count
                count += 1 if shift == 0 else shift
            else:
                s.index = H_COLS[i + j * NROWS_HCOLS] - 1
            cn = c[s.index]
            for ci in range(cn["degree"]):
                if cn["subs"][ci].index == i:
                    s.socket = ci
                    break
            s.message = _phi0(abs(inp[i]))
            if inp[i] < 0:
                s.sign = 1
            n["subs"].append(s)
    for i in range(NP):
        for s in c[i]["subs"]:
            vn = v[s.index]
            for vi in range(vn["degree"]):
                if vn["subs"][vi].index == i:
                    s.socket = vi
                    break
    return c, v


def _ldpc_decode(llr):
    """run_ldpc_decoder: (bits, parity_check_count)."""
    c, v = _build_graph(llr)
    bits = [0] * CODE_LENGTH
    parity_check_count = 0
    for _ in range(MAX_ITER):
        bits = [0] * CODE_LENGTH
        ssum = 0
        for j in range(NP):
            cn = c[j]
            s0 = cn["subs"][0]
            vp0 = v[s0.index]["subs"][s0.socket]
            sign = vp0.sign
            phi_sum = vp0.message
            for i in range(1, cn["degree"]):
                vp = v[cn["subs"][i].index]["subs"][cn["subs"][i].socket]
                phi_sum += vp.message
                sign ^= vp.sign
            if sign == 0:
                ssum += 1
            for i in range(cn["degree"]):
                cp = cn["subs"][i]
                vp = v[cp.index]["subs"][cp.socket]
                m = _phi0(phi_sum - vp.message)
                cp.message = -m if (sign ^ vp.sign) else m
        for i in range(CODE_LENGTH):
            vn = v[i]
            qi = vn["initial"]
            for vp in vn["subs"]:
                qi += c[vp.index]["subs"][vp.socket].message
            if qi < 0:
                bits[i] = 1
            for vp in vn["subs"]:
                t = qi - c[vp.index]["subs"][vp.socket].message
                vp.message = _phi0(abs(t))
                vp.sign = 0 if t > 0 else 1
        # codec2 compares the data bits with an all-zero "data" array and
        # stops on zero errors before it stores the parity count (as FreeDV)
        if not any(bits[i] for i in range(CODE_LENGTH - NP)):
            break
        parity_check_count = ssum
        if ssum == NP:
            break
    return bits, parity_check_count


# ---- soft QPSK -> LLRs (Demod2D + Somap + symbols_to_llrs) ----------------
_S = ((1, 0), (0, 1), (0, -1), (-1, 0))


def _max_star0(d1: float, d2: float) -> float:
    A = -0.24904163195436
    T = 2.50681740420944
    diff = d2 - d1
    if diff > T:
        return d2
    if diff < -T:
        return d1
    if diff > 0:
        return d2 + A * (diff - T)
    return d1 - A * (diff + T)


def _symbols_to_llrs(syms, amps, es_no: float, mean_amp: float):
    llr = [0.0] * (len(syms) * 2)
    for n, (yr, yi) in enumerate(syms):
        lik = []
        for sr, si in _S:
            er = yr / mean_amp - amps[n] * sr / mean_amp
            ei = yi / mean_amp - amps[n] * si / mean_amp
            lik.append(-es_no * (er * er + ei * ei))
        for k in range(2):
            num = -1000000.0
            den = -1000000.0
            mask = 2 >> k
            for i in range(4):
                if mask & i:
                    num = _max_star0(num, lik[i])
                else:
                    den = _max_star0(den, lik[i])
            llr[2 * n + k] = -(num - den)
    return llr


# ---- public ----------------------------------------------------------------
def encode_eoo(callsign: str, n: int) -> list[float]:
    """The EOO floats FreeDV sends for this callsign (n = rade_n_eoo_bits,
    180 for RADE V1), as rade_text_generate_tx_string() makes them. For tests."""
    ota = _to_ota(callsign)
    tmp = [0] * (MAX_LEN + 1)
    for i, ch in enumerate(ota):
        tmp[1 + i] = ch
    tmp[0] = _crc8(tmp[1:], min(len(ota), MAX_LEN))
    ibits = [0] * NSYM
    for i in range(8):
        if tmp[0] & (1 << i):
            ibits[i] = 1
    for b in range(8, NSYM):
        k = b - 8
        if tmp[1 + k // 6] & (1 << (k % 6)):
            ibits[b] = 1
    frame = ibits + _ldpc_encode(ibits)
    inter = [0] * LDPC_BITS
    for i in range(NSYM):
        j = (IB * i) % NSYM
        inter[2 * j] = frame[2 * i]
        inter[2 * j + 1] = frame[2 * i + 1]
    out = [0.0] * n
    for i in range(NSYM):
        s = _S[(inter[2 * i] << 1) | inter[2 * i + 1]]
        out[2 * i] = float(s[0])
        out[2 * i + 1] = float(s[1])
    for i in range(LDPC_BITS, n):
        out[i] = 0.0 if i % 2 else 1.0
    return out


def decode_eoo(f32) -> str | None:
    """The callsign in one received EOO (the receiver's EOO floats, as
    rade_text_rx()), or None when it does not decode (the LDPC's BER
    estimate, then the CRC)."""
    f32 = list(f32)
    sym_size = len(f32) // 2
    if sym_size < NSYM:
        return None
    syms = []
    for i in range(NSYM):
        j = (IB * i) % NSYM
        syms.append((float(f32[2 * j]), float(f32[2 * j + 1])))
    # FreeDV's RMS: the 56 data symbols' power over all the EOO's symbols
    p = sum(r * r + im * im for r, im in syms)
    rms = math.sqrt(p / sym_size)
    if not rms > 0:
        return None
    amps = [rms] * NSYM
    llr = _symbols_to_llrs(syms, amps, 3.0, rms)
    bits, parity_check_count = _ldpc_decode(llr)
    ber_est = (NP - parity_check_count) / NP
    if not ber_est < 0.2:
        return None
    raw = [0] * (MAX_LEN + 1)
    for b in range(8):
        if bits[b]:
            raw[0] |= 1 << b
    for b in range(8, NSYM):
        k = b - 8
        if bits[b]:
            raw[1 + k // 6] |= 1 << (k % 6)
    if raw[0] != _crc8(raw[1:], MAX_LEN):
        return None
    call = _from_ota(raw[1:])
    return call or None
