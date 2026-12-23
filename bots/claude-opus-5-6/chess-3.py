import gc
import math
import random
import time

import chess

gc.disable()  # avoid garbage collector pauses while on the clock
clock = time.perf_counter

INF = 32000
MATE = 30000
MATEB = 29000
KINGV = 31000


class Timeout(Exception):
    pass


# ---------------------------------------------------------------- tables
_PST_MG = [
    [0, 0, 0, 0, 0, 0, 0, 0, 98, 134, 61, 95, 68, 126, 34, -11,
     -6, 7, 26, 31, 65, 56, 25, -20, -14, 13, 6, 21, 23, 12, 17, -23,
     -27, -2, -5, 12, 17, 6, 10, -25, -26, -4, -4, -10, 3, 3, 33, -12,
     -35, -1, -20, -23, -15, 24, 38, -22, 0, 0, 0, 0, 0, 0, 0, 0],
    [-167, -89, -34, -49, 61, -97, -15, -107, -73, -41, 72, 36, 23, 62, 7, -17,
     -47, 60, 37, 65, 84, 129, 73, 44, -9, 17, 19, 53, 37, 69, 18, 22,
     -13, 4, 16, 13, 28, 19, 21, -8, -23, -9, 12, 10, 19, 17, 25, -16,
     -29, -53, -12, -3, -1, 18, -14, -19, -105, -21, -58, -33, -17, -28, -19, -23],
    [-29, 4, -82, -37, -25, -42, 7, -8, -26, 16, -18, -13, 30, 59, 18, -47,
     -16, 37, 43, 40, 35, 50, 37, -2, -4, 5, 19, 50, 37, 37, 7, -2,
     -6, 13, 13, 26, 34, 12, 10, 4, 0, 15, 15, 15, 14, 27, 18, 10,
     4, 15, 16, 0, 7, 21, 33, 1, -33, -3, -14, -21, -13, -12, -39, -21],
    [32, 42, 32, 51, 63, 9, 31, 43, 27, 32, 58, 62, 80, 67, 26, 44,
     -5, 19, 26, 36, 17, 45, 61, 16, -24, -11, 7, 26, 24, 35, -8, -20,
     -36, -26, -12, -1, 9, -7, 6, -23, -45, -25, -16, -17, 3, 0, -5, -33,
     -44, -16, -20, -9, -1, 11, -6, -71, -19, -13, 1, 17, 16, 7, -37, -26],
    [-28, 0, 29, 12, 59, 44, 43, 45, -24, -39, -5, 1, -16, 57, 28, 54,
     -13, -17, 7, 8, 29, 56, 47, 57, -27, -27, -16, -16, -1, 17, -2, 1,
     -9, -26, -9, -10, -2, -4, 3, -3, -14, 2, -11, -2, -5, 2, 14, 5,
     -35, -8, 11, 2, 8, 15, -3, 1, -1, -18, -9, 10, -15, -25, -31, -50],
    [-65, 23, 16, -15, -56, -34, 2, 13, 29, -1, -20, -7, -8, -4, -38, -29,
     -9, 24, 2, -16, -20, 6, 22, -22, -17, -20, -12, -27, -30, -25, -14, -36,
     -49, -1, -27, -39, -46, -44, -33, -51, -14, -14, -22, -46, -44, -30, -15, -27,
     1, 7, -8, -64, -43, -16, 9, 8, -15, 36, 12, -54, 8, -28, 24, 14],
]
_PST_EG = [
    [0, 0, 0, 0, 0, 0, 0, 0, 178, 173, 158, 134, 147, 132, 165, 187,
     94, 100, 85, 67, 56, 53, 82, 84, 32, 24, 13, 5, -2, 4, 17, 17,
     13, 9, -3, -7, -7, -8, 3, -1, 4, 7, -6, 1, 0, -5, -1, -8,
     13, 8, 8, 10, 13, 0, 2, -7, 0, 0, 0, 0, 0, 0, 0, 0],
    [-58, -38, -13, -28, -31, -27, -63, -99, -25, -8, -25, -2, -9, -25, -24, -52,
     -24, -20, 10, 9, -1, -9, -19, -41, -17, 3, 22, 22, 22, 11, 8, -18,
     -18, -6, 16, 25, 16, 17, 4, -18, -23, -3, -1, 15, 10, -3, -20, -22,
     -42, -20, -10, -5, -2, -20, -23, -44, -29, -51, -23, -15, -22, -18, -50, -64],
    [-14, -21, -11, -8, -7, -9, -17, -24, -8, -4, 7, -12, -3, -13, -4, -14,
     2, -8, 0, -1, -2, 6, 0, 4, -3, 9, 12, 9, 14, 10, 3, 2,
     -6, 3, 13, 19, 7, 10, -3, -9, -12, -3, 8, 10, 13, 3, -7, -15,
     -14, -18, -7, -1, 4, -9, -15, -27, -23, -9, -23, -5, -9, -16, -5, -17],
    [13, 10, 18, 15, 12, 12, 8, 5, 11, 13, 13, 11, -3, 3, 8, 3,
     7, 7, 7, 5, 4, -3, -5, -3, 4, 3, 13, 1, 2, 1, -1, 2,
     3, 5, 8, 4, -5, -6, -8, -11, -4, 0, -5, -1, -7, -12, -8, -16,
     -6, -6, 0, 2, -9, -9, -11, -3, -9, 2, 3, -1, -5, -13, 4, -20],
    [-9, 22, 22, 27, 27, 19, 10, 20, -17, 20, 32, 41, 58, 25, 30, 0,
     -20, 6, 9, 49, 47, 35, 19, 9, 3, 22, 24, 45, 57, 40, 57, 36,
     -18, 28, 19, 47, 31, 34, 39, 23, -16, -27, 15, 6, 9, 17, 10, 5,
     -22, -23, -30, -16, -16, -23, -36, -32, -33, -28, -22, -43, -5, -32, -20, -41],
    [-74, -35, -18, -18, -11, 15, 4, -17, -12, 17, 14, 17, 17, 38, 23, 11,
     10, 17, 23, 15, 20, 45, 44, 13, -8, 22, 24, 27, 26, 33, 26, 3,
     -18, -4, 21, 24, 27, 23, 9, -11, -19, -3, 11, 21, 23, 16, 7, -9,
     -27, -11, 4, 13, 14, 4, -5, -17, -53, -34, -21, -11, -28, -14, -24, -43],
]
_VMG = [82, 337, 365, 477, 1025, 0]
_VEG = [94, 281, 297, 512, 936, 0]
_PHASE = [0, 1, 1, 2, 4, 0]

# pieces: white 1..6, black 9..14 (P N B R Q K)
_rnd = random.Random(20240607)
Z = [[_rnd.getrandbits(59) for _ in range(64)] for _ in range(16)]
ZEP = [_rnd.getrandbits(59) for _ in range(64)]
ZC = [_rnd.getrandbits(59) for _ in range(16)]
SIDE = _rnd.getrandbits(59)

MG = [[0] * 64 for _ in range(16)]
EG = [[0] * 64 for _ in range(16)]
OT = [[0] * 64 for _ in range(16)]  # own-side view, for move ordering
PH = [0] * 16                       # phase + packed piece counts
VAL = [0] * 16
PKP = [False] * 16
for _i in range(6):
    for _s in range(64):
        MG[_i + 1][_s] = _VMG[_i] + _PST_MG[_i][_s ^ 56]
        EG[_i + 1][_s] = _VEG[_i] + _PST_EG[_i][_s ^ 56]
        MG[_i + 9][_s] = -(_VMG[_i] + _PST_MG[_i][_s])
        EG[_i + 9][_s] = -(_VEG[_i] + _PST_EG[_i][_s])
        OT[_i + 1][_s] = _PST_MG[_i][_s ^ 56]
        OT[_i + 9][_s] = _PST_MG[_i][_s]
    if _i < 5:
        PH[_i + 1] = _PHASE[_i] + (1 << (7 + 4 * _i))
        PH[_i + 9] = _PHASE[_i] + (1 << (7 + 4 * (_i + 5)))
    VAL[_i + 1] = VAL[_i + 9] = [100, 320, 330, 500, 950, 5000][_i]
for _p in (1, 4, 6, 9, 12, 14):
    PKP[_p] = True


def _ray(s, dx, dy):
    x, y = (s & 7) + dx, (s >> 3) + dy
    r = []
    while 0 <= x < 8 and 0 <= y < 8:
        r.append(y * 8 + x)
        x += dx
        y += dy
    return tuple(r)


def _steps(s, ds):
    r = []
    for dx, dy in ds:
        x, y = (s & 7) + dx, (s >> 3) + dy
        if 0 <= x < 8 and 0 <= y < 8:
            r.append(y * 8 + x)
    return tuple(r)


_RD = [(0, 1), (0, -1), (1, 0), (-1, 0)]
_BD = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KN = [_steps(s, [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)])
      for s in range(64)]
KG = [_steps(s, _RD + _BD) for s in range(64)]
RR = [tuple(r for r in (_ray(s, *d) for d in _RD) if r) for s in range(64)]
BR = [tuple(r for r in (_ray(s, *d) for d in _BD) if r) for s in range(64)]
QR = [RR[s] + BR[s] for s in range(64)]
RAYS = [None, None, None, BR, RR, QR]
PCAP = [[_steps(s, [(-1, 1), (1, 1)]) for s in range(64)],
        [_steps(s, [(-1, -1), (1, -1)]) for s in range(64)]]
ADJ = [_steps(s, [(-1, 0), (1, 0)]) for s in range(64)]
KADJ = [[t in KG[s] for t in range(64)] for s in range(64)]
ALIGN = []
for _s in range(64):
    _a = [False] * 64
    for _r in QR[_s]:
        for _t in _r:
            _a[_t] = True
    ALIGN.append(_a)
DIST = [[max(abs((a & 7) - (b & 7)), abs((a >> 3) - (b >> 3))) for b in range(64)]
        for a in range(64)]
CDIST = [max(3 - (s & 7), (s & 7) - 4) + max(3 - (s >> 3), (s >> 3) - 4) for s in range(64)]
CR = [15] * 64
CR[0] = 13
CR[7] = 14
CR[4] = 12
CR[56] = 7
CR[63] = 11
CR[60] = 3

FILEM = [sum(1 << (r * 8 + f) for r in range(8)) for f in range(8)]
ADJF = [(FILEM[f - 1] if f else 0) | (FILEM[f + 1] if f < 7 else 0) for f in range(8)]
FRONT = [[0] * 64, [0] * 64]
PASSM = [[0] * 64, [0] * 64]
PSUP = [[0] * 64, [0] * 64]
for _s in range(64):
    _f, _r = _s & 7, _s >> 3
    _up = sum(255 << (8 * r) for r in range(_r + 1, 8))
    _dn = sum(255 << (8 * r) for r in range(0, _r))
    for _c, _m in ((0, _up), (1, _dn)):
        FRONT[_c][_s] = FILEM[_f] & _m
        PASSM[_c][_s] = (FILEM[_f] | ADJF[_f]) & _m
        PSUP[_c][_s] = sum(1 << t for t in PCAP[1 - _c][_s])
PMG = [0, 0, 2, 8, 18, 35, 50, 0]
PEG = [0, 8, 12, 24, 42, 70, 95, 0]
LMR = [[0] * 256 for _ in range(128)]
for _d in range(1, 128):
    for _n in range(1, 256):
        LMR[_d][_n] = int(0.5 + math.log(_d) * math.log(_n) / 2.0)
LMP = [0, 6, 10, 17]

# ---------------------------------------------------------------- state
B = [0] * 64
K = [4, 60]
TTMASK = (1 << 18) - 1
TT = [None] * (TTMASK + 1)
PKT = {}
MT = {}
H = [0] * 1024
KILL = [[0, 0] for _ in range(256)]
seen = set()
STOP = 0.0
RB = [0]


# ---------------------------------------------------------------- evaluation
def matinfo(ph):
    n = [(ph >> (7 + 4 * i)) & 15 for i in range(10)]
    wp, wn, wb, wr, wq, bp, bn, bb, br, bq = n
    wm = 3 * (wn + wb) + 5 * wr + 9 * wq
    bm = 3 * (bn + bb) + 5 * br + 9 * bq
    m = e = 0
    if wb >= 2:
        m += 25
        e += 45
    if bb >= 2:
        m -= 25
        e -= 45
    drawn = wp == 0 and bp == 0 and wm <= 3 and bm <= 3
    sw = sb = 16
    if wp == 0:
        if wm < 5 or (wm == 6 and wn == 2):
            sw = 1
        elif wm - bm <= 3:
            sw = 4
    if bp == 0:
        if bm < 5 or (bm == 6 and bn == 2):
            sb = 1
        elif bm - wm <= 3:
            sb = 4
    mop = 0
    if bm == 0 and bp == 0 and wm >= 5:
        mop = 1
    elif wm == 0 and wp == 0 and bm >= 5:
        mop = -1
    special = drawn or sw != 16 or sb != 16 or mop != 0
    r = (min(ph & 127, 24), m, e, sw, sb, mop, wm > 0, bm > 0, drawn, special)
    MT[ph] = r
    return r


def pkeval():
    wb = bb = 0
    wl = []
    bl = []
    rooks = []
    for s, p in enumerate(B):
        if p == 1:
            wb |= 1 << s
            wl.append(s)
        elif p == 9:
            bb |= 1 << s
            bl.append(s)
        elif p == 4 or p == 12:
            rooks.append((s, p))
    wk, bk = K
    tm = te = 0
    for col, lst, own, opp, ok, ek in ((0, wl, wb, bb, wk, bk), (1, bl, bb, wb, bk, wk)):
        mg = eg = 0
        fr = FRONT[col]
        pm = PASSM[col]
        su = PSUP[col]
        for s in lst:
            f = s & 7
            sup = own & su[s]
            if not own & ADJF[f]:
                mg -= 10
                eg -= 12
            elif sup:
                mg += 7
                eg += 5
            if own & fr[s]:
                mg -= 8
                eg -= 18
            elif not opp & pm[s]:
                r = (s >> 3) if col == 0 else 7 - (s >> 3)
                mg += PMG[r]
                eg += PEG[r]
                if sup:
                    mg += 5
                    eg += 6 + 2 * r
                if r >= 3:
                    st = s + 8 if col == 0 else s - 8
                    eg += (DIST[ek][st] * 5 - DIST[ok][st] * 3) * (r - 2)
        # king shelter
        kr = (ok >> 3) if col == 0 else 7 - (ok >> 3)
        kf = min(6, max(1, ok & 7))
        if kr <= 1:
            for f in (kf - 1, kf, kf + 1):
                if own & (1 << ((8 + f) if col == 0 else (48 + f))):
                    mg += 12
                elif own & (1 << ((16 + f) if col == 0 else (40 + f))):
                    mg += 6
                elif not own & FILEM[f]:
                    mg -= 14
                if not opp & FILEM[f]:
                    mg -= 8
        else:
            mg -= 20
        if col == 0:
            tm += mg
            te += eg
        else:
            tm -= mg
            te -= eg
    for s, p in rooks:
        fm = FILEM[s & 7]
        if p == 4:
            if not wb & fm:
                if not bb & fm:
                    tm += 25
                    te += 10
                else:
                    tm += 12
                    te += 6
        elif not bb & fm:
            if not wb & fm:
                tm -= 25
                te -= 10
            else:
                tm -= 12
                te -= 6
    return tm, te


def evaluate(stm, mg, eg, ph, pk):
    mi = MT.get(ph) or matinfo(ph)
    e = PKT.get(pk)
    if e is None:
        e = PKT[pk] = pkeval()
    p = mi[0]
    s = ((mg + e[0] + mi[1]) * p + (eg + e[1] + mi[2]) * (24 - p)) // 24
    if mi[9]:
        if mi[8]:
            return 0
        mop = mi[5]
        if mop:
            lk = K[1] if mop > 0 else K[0]
            a, b = K
            md = abs((a & 7) - (b & 7)) + abs((a >> 3) - (b >> 3))
            s += mop * (12 * CDIST[lk] + 5 * (14 - md))
        if s > 0:
            s = s * mi[3] // 16
        else:
            s = -(-s * mi[4] // 16)
    return (s if stm == 0 else -s) + 10


# ---------------------------------------------------------------- board
def attacked(s, by):
    """Is square s attacked by colour `by` (0 white, 1 black)?"""
    if KADJ[s][K[by]]:
        return True
    b = B
    e = by << 3
    n = e | 2
    for t in KN[s]:
        if b[t] == n:
            return True
    n = e | 1
    for t in PCAP[1 - by][s]:
        if b[t] == n:
            return True
    q = e | 5
    n = e | 4
    for ray in RR[s]:
        for t in ray:
            c = b[t]
            if c:
                if c == n or c == q:
                    return True
                break
    n = e | 3
    for ray in BR[s]:
        for t in ray:
            c = b[t]
            if c:
                if c == n or c == q:
                    return True
                break
    return False


def make(f, t, pro, p, c, mg, eg, ph, key, pk, cast, ep):
    B[f] = 0
    key ^= SIDE
    if ep >= 0:
        key ^= ZEP[ep]
    if c:
        mg -= MG[c][t]
        eg -= EG[c][t]
        ph -= PH[c]
        z = Z[c][t]
        key ^= z
        if PKP[c]:
            pk ^= z
    q = (pro | (p & 8)) if pro else p
    B[t] = q
    mg += MG[q][t] - MG[p][f]
    eg += EG[q][t] - EG[p][f]
    z1 = Z[p][f]
    z2 = Z[q][t]
    key ^= z1 ^ z2
    nep = -1
    pt = p & 7
    if pt == 1:
        if pro:
            ph += PH[q] - PH[p]
            pk ^= z1
            if pro == 4:
                pk ^= z2
        else:
            pk ^= z1 ^ z2
            d = t - f
            if d == 16 or d == -16:
                o = p ^ 8
                for s in ADJ[t]:
                    if B[s] == o:
                        nep = (f + t) >> 1
                        key ^= ZEP[nep]
                        break
            elif t == ep:
                s = t - 8 if p == 1 else t + 8
                o = p ^ 8
                B[s] = 0
                mg -= MG[o][s]
                eg -= EG[o][s]
                ph -= PH[o]
                z = Z[o][s]
                key ^= z
                pk ^= z
    elif pt == 6:
        K[p >> 3] = t
        pk ^= z1 ^ z2
        d = t - f
        if d == 2 or d == -2:
            if d == 2:
                a = f + 3
                b = f + 1
            else:
                a = f - 4
                b = f - 1
            r = 4 | (p & 8)
            B[a] = 0
            B[b] = r
            mg += MG[r][b] - MG[r][a]
            eg += EG[r][b] - EG[r][a]
            z = Z[r][a] ^ Z[r][b]
            key ^= z
            pk ^= z
    elif pt == 4:
        pk ^= z1 ^ z2
    if cast:
        nc = cast & CR[f] & CR[t]
        if nc != cast:
            key ^= ZC[cast] ^ ZC[nc]
            cast = nc
    return mg, eg, ph, key, pk, cast, nep


def unmake(f, t, p, c, ep):
    B[f] = p
    B[t] = c
    pt = p & 7
    if pt == 6:
        K[p >> 3] = f
        d = t - f
        if d == 2:
            B[f + 1] = 0
            B[f + 3] = 4 | (p & 8)
        elif d == -2:
            B[f - 1] = 0
            B[f - 4] = 4 | (p & 8)
    elif pt == 1 and t == ep:
        B[t - 8 if p == 1 else t + 8] = p ^ 8


def gen_all(stm, cast, ep, chk):
    mv = []
    add = mv.append
    b = B
    h = H
    opp = 1 - stm
    for f, p in enumerate(b):
        if p and p >> 3 == stm:
            pt = p & 7
            o = OT[p]
            base = 2500 - o[f]
            pi = p << 6
            if pt == 1:
                last = (f >> 3) == (1 if stm else 6)
                for t in PCAP[stm][f]:
                    c = b[t]
                    if c:
                        if c >> 3 != stm:
                            if last:
                                add((9200 + (c & 7)) << 15 | 5 << 12 | t << 6 | f)
                                add(600 << 15 | 2 << 12 | t << 6 | f)
                            else:
                                add((9005 + (c & 7) * 20) << 15 | t << 6 | f)
                    elif t == ep:
                        add(9025 << 15 | t << 6 | f)
                t = f - 8 if stm else f + 8
                if not b[t]:
                    if last:
                        add(9190 << 15 | 5 << 12 | t << 6 | f)
                        add(500 << 15 | 2 << 12 | t << 6 | f)
                    else:
                        add((base + o[t] + h[pi + t]) << 15 | t << 6 | f)
                        if (f >> 3) == (6 if stm else 1):
                            t = f - 16 if stm else f + 16
                            if not b[t]:
                                add((base + o[t] + h[pi + t]) << 15 | t << 6 | f)
            elif pt == 2 or pt == 6:
                for t in (KN if pt == 2 else KG)[f]:
                    c = b[t]
                    if not c:
                        add((base + o[t] + h[pi + t]) << 15 | t << 6 | f)
                    elif c >> 3 != stm:
                        if pt == 2 and c & 7 == 1 and attacked(t, opp):
                            add(400 << 15 | t << 6 | f)
                        else:
                            add((9006 - pt + (c & 7) * 20) << 15 | t << 6 | f)
            else:
                for ray in RAYS[pt][f]:
                    for t in ray:
                        c = b[t]
                        if c:
                            if c >> 3 != stm:
                                if VAL[p] > VAL[c] + 50 and attacked(t, opp):
                                    add((400 + (c & 7) * 8 - pt) << 15 | t << 6 | f)
                                else:
                                    add((9006 - pt + (c & 7) * 20) << 15 | t << 6 | f)
                            break
                        add((base + o[t] + h[pi + t]) << 15 | t << 6 | f)
    if cast and not chk:
        if stm == 0:
            if cast & 1 and not b[5] and not b[6] and not attacked(5, 1):
                add(3000 << 15 | 6 << 6 | 4)
            if cast & 2 and not b[1] and not b[2] and not b[3] and not attacked(3, 1):
                add(2700 << 15 | 2 << 6 | 4)
        else:
            if cast & 4 and not b[61] and not b[62] and not attacked(61, 0):
                add(3000 << 15 | 62 << 6 | 60)
            if cast & 8 and not b[57] and not b[58] and not b[59] and not attacked(59, 0):
                add(2700 << 15 | 58 << 6 | 60)
    return mv


def gen_caps(stm, ep):
    """Captures and queen promotions; None if the enemy king can be taken."""
    mv = []
    add = mv.append
    b = B
    for f, p in enumerate(b):
        if p and p >> 3 == stm:
            pt = p & 7
            if pt == 1:
                last = (f >> 3) == (1 if stm else 6)
                for t in PCAP[stm][f]:
                    c = b[t]
                    if c:
                        if c >> 3 != stm:
                            if c & 7 == 6:
                                return None
                            if last:
                                add((200 + (c & 7)) << 15 | 5 << 12 | t << 6 | f)
                            else:
                                add((5 + (c & 7) * 20) << 15 | t << 6 | f)
                    elif t == ep:
                        add(25 << 15 | t << 6 | f)
                if last:
                    t = f - 8 if stm else f + 8
                    if not b[t]:
                        add(190 << 15 | 5 << 12 | t << 6 | f)
            elif pt == 2 or pt == 6:
                for t in (KN if pt == 2 else KG)[f]:
                    c = b[t]
                    if c and c >> 3 != stm:
                        if c & 7 == 6:
                            return None
                        add((6 - pt + (c & 7) * 20) << 15 | t << 6 | f)
            else:
                for ray in RAYS[pt][f]:
                    for t in ray:
                        c = b[t]
                        if c:
                            if c >> 3 != stm:
                                if c & 7 == 6:
                                    return None
                                add((6 - pt + (c & 7) * 20) << 15 | t << 6 | f)
                            break
    return mv


# ---------------------------------------------------------------- search
def qs(alpha, beta, stm, mg, eg, ph, pk, ep):
    if clock() > STOP:
        raise Timeout
    stand = evaluate(stm, mg, eg, ph, pk)
    if stand >= beta:
        return stand
    mv = gen_caps(stm, ep)
    if mv is None:
        return KINGV
    best = stand
    if stand > alpha:
        alpha = stand
    if not mv:
        return best
    mv.sort(reverse=True)
    opp = 1 - stm
    b = B
    for x in mv:
        f = x & 63
        t = (x >> 6) & 63
        pro = (x >> 12) & 7
        p = b[f]
        c = b[t]
        if not pro:
            vc = VAL[c] if c else 100
            if stand + vc + 150 <= alpha:
                continue
            if VAL[p] > vc + 50 and attacked(t, opp):
                continue
        b[f] = 0
        epc = -1
        if pro:
            q = pro | (p & 8)
            nph = ph + PH[q] - PH[p]
            npk = pk ^ Z[p][f]
        else:
            q = p
            nph = ph
            npk = pk ^ Z[p][f] ^ Z[p][t] if PKP[p] else pk
        b[t] = q
        nmg = mg + MG[q][t] - MG[p][f]
        neg = eg + EG[q][t] - EG[p][f]
        if c:
            nmg -= MG[c][t]
            neg -= EG[c][t]
            nph -= PH[c]
            if PKP[c]:
                npk ^= Z[c][t]
        elif not pro:
            epc = t - 8 if stm == 0 else t + 8
            o = p ^ 8
            b[epc] = 0
            nmg -= MG[o][epc]
            neg -= EG[o][epc]
            nph -= PH[o]
            npk ^= Z[o][epc]
        isk = p & 7 == 6
        if isk:
            K[stm] = t
        v = -qs(-beta, -alpha, opp, nmg, neg, nph, npk, -1)
        b[f] = p
        b[t] = c
        if isk:
            K[stm] = f
        elif epc >= 0:
            b[epc] = p ^ 8
        if v > best:
            best = v
            if v > alpha:
                alpha = v
                if v >= beta:
                    break
    return best


def search(depth, alpha, beta, ply, stm, mg, eg, ph, key, pk, cast, ep, hmc, null, chk):
    if key in seen or hmc >= 100:
        return 0
    mi = MT.get(ph) or matinfo(ph)
    if mi[8]:
        return 0
    if ply >= 120:
        return evaluate(stm, mg, eg, ph, pk)
    if chk:
        depth += 1
    if depth <= 0:
        return qs(alpha, beta, stm, mg, eg, ph, pk, ep)
    if clock() > STOP:
        raise Timeout
    pv = beta - alpha > 1
    ttm = 0
    e = TT[key & TTMASK]
    if e is not None and e[0] == key:
        ttm = e[4]
        if not pv and e[1] >= depth:
            v = e[3]
            if v > MATEB:
                v -= ply
            elif v < -MATEB:
                v += ply
            fl = e[2]
            if fl == 0 or (fl == 1 and v >= beta) or (fl == 2 and v <= alpha):
                return v
    opp = 1 - stm
    futile = False
    if not chk:
        static = evaluate(stm, mg, eg, ph, pk)
        if not pv and -MATEB < beta < MATEB:
            if depth <= 4 and static - 90 * depth >= beta:
                return static
            if depth <= 2 and static + 250 * depth < alpha:
                v = qs(alpha, beta, stm, mg, eg, ph, pk, ep)
                if v <= alpha:
                    return v
            if null and depth >= 2 and static >= beta and mi[6 + stm]:
                r = 2 + depth // 4
                if static - beta > 200:
                    r += 1
                nk = key ^ SIDE
                if ep >= 0:
                    nk ^= ZEP[ep]
                seen.add(key)
                v = -search(depth - 1 - r, -beta, 1 - beta, ply + 1, opp, mg, eg, ph,
                            nk, pk, cast, -1, hmc + 1, False, False)
                seen.discard(key)
                if v >= beta:
                    return beta if v > MATEB else v
            if depth <= 2 and static + 80 + 110 * depth <= alpha:
                futile = True
    if not ttm and depth >= 4:
        depth -= 1

    b = B
    seen.add(key)
    align = ALIGN[K[stm]]
    kl = KILL[ply]
    a0 = alpha
    best = -INF
    bestm = 0
    legal = 0
    quiets = []
    prune = not pv and not chk
    lmp = LMP[depth] if depth <= 3 else 999
    staged = ttm != 0
    mv = (ttm,) if staged else None
    cut = False
    while True:
        if mv is None:
            k1, k2 = kl
            H[k1] += 3000
            H[k2] += 2900
            mv = gen_all(stm, cast, ep, chk)
            H[k1] -= 3000
            H[k2] -= 2900
            mv.sort(reverse=True)
        for x in mv:
            m = x & 32767
            if m == ttm and not staged:
                continue
            f = m & 63
            t = (m >> 6) & 63
            pro = m >> 12
            p = b[f]
            c = b[t]
            pt = p & 7
            epcap = pt == 1 and t == ep
            quiet = not (c or pro or epcap)
            if quiet and prune and legal and best > -MATEB:
                if futile or len(quiets) >= lmp:
                    continue
            nmg, neg, nph, nkey, npk, nc, nep = make(
                f, t, pro, p, c, mg, eg, ph, key, pk, cast, ep)
            if (chk or pt == 6 or epcap or align[f]) and attacked(K[stm], opp):
                unmake(f, t, p, c, ep)
                continue
            legal += 1
            gives = attacked(K[opp], stm)
            nh = 0 if (c or pt == 1) else hmc + 1
            nd = depth - 1
            if legal == 1:
                v = -search(nd, -beta, -alpha, ply + 1, opp, nmg, neg, nph, nkey, npk,
                            nc, nep, nh, True, gives)
            else:
                r = 0
                if depth >= 3 and legal > 3 and not chk and not gives:
                    if quiet:
                        r = LMR[depth][legal]
                        if pv and r > 0:
                            r -= 1
                    elif not staged and (x >> 15) < 1000:
                        r = 1
                    if r > nd - 1:
                        r = nd - 1
                v = -search(nd - r, -alpha - 1, -alpha, ply + 1, opp, nmg, neg, nph,
                            nkey, npk, nc, nep, nh, True, gives)
                if r and v > alpha:
                    v = -search(nd, -alpha - 1, -alpha, ply + 1, opp, nmg, neg, nph,
                                nkey, npk, nc, nep, nh, True, gives)
                if alpha < v < beta:
                    v = -search(nd, -beta, -alpha, ply + 1, opp, nmg, neg, nph, nkey,
                                npk, nc, nep, nh, True, gives)
            unmake(f, t, p, c, ep)
            if v > best:
                best = v
                if v > alpha:
                    alpha = v
                    bestm = m
                    if v >= beta:
                        if quiet:
                            i = p << 6 | t
                            bo = min(depth * depth * 8, 400)
                            H[i] += bo - H[i] * bo // 2000
                            for j in quiets:
                                if j != i:
                                    H[j] -= bo + H[j] * bo // 2000
                            if kl[0] != i:
                                kl[1] = kl[0]
                                kl[0] = i
                        cut = True
                        break
            if quiet:
                quiets.append(p << 6 | t)
        if cut or not staged:
            break
        staged = False
        mv = None
    seen.discard(key)
    if not legal:
        return ply - MATE if chk else 0
    v = best
    if v > MATEB:
        v += ply
    elif v < -MATEB:
        v -= ply
    TT[key & TTMASK] = (key, depth, 1 if best >= beta else (0 if best > a0 else 2),
                        v, bestm or ttm)
    return best


def search_root(moves, depth, alpha, beta, st):
    stm, mg, eg, ph, key, pk, cast, ep, hmc = st
    opp = 1 - stm
    best = -INF
    for i, m in enumerate(moves):
        f = m & 63
        t = (m >> 6) & 63
        pro = m >> 12
        p = B[f]
        c = B[t]
        nmg, neg, nph, nkey, npk, nc, nep = make(
            f, t, pro, p, c, mg, eg, ph, key, pk, cast, ep)
        gives = attacked(K[opp], stm)
        nh = 0 if (c or p & 7 == 1) else hmc + 1
        nd = depth - 1
        if i == 0:
            v = -search(nd, -beta, -alpha, 1, opp, nmg, neg, nph, nkey, npk, nc, nep,
                        nh, True, gives)
        else:
            r = 1 if (i >= 4 and depth >= 3 and not c and not pro and not gives) else 0
            v = -search(nd - r, -alpha - 1, -alpha, 1, opp, nmg, neg, nph, nkey, npk,
                        nc, nep, nh, True, gives)
            if r and v > alpha:
                v = -search(nd, -alpha - 1, -alpha, 1, opp, nmg, neg, nph, nkey, npk,
                            nc, nep, nh, True, gives)
            if alpha < v < beta:
                v = -search(nd, -beta, -alpha, 1, opp, nmg, neg, nph, nkey, npk,
                            nc, nep, nh, True, gives)
        unmake(f, t, p, c, ep)
        if v > best:
            best = v
            if v > alpha:
                alpha = v
                RB[0] = m
                if v >= beta:
                    break
    return best


# ---------------------------------------------------------------- interface
def _extras(board):
    """Castling mask, en passant square (only if capturable) and their hash."""
    cast = 0
    if board.has_kingside_castling_rights(chess.WHITE):
        cast |= 1
    if board.has_queenside_castling_rights(chess.WHITE):
        cast |= 2
    if board.has_kingside_castling_rights(chess.BLACK):
        cast |= 4
    if board.has_queenside_castling_rights(chess.BLACK):
        cast |= 8
    key = ZC[cast]
    ep = -1
    if board.ep_square is not None:
        s = board.ep_square
        if (chess.BB_PAWN_ATTACKS[not board.turn][s] & board.pawns
                & board.occupied_co[board.turn]):
            ep = s
            key ^= ZEP[s]
    if not board.turn:
        key ^= SIDE
    return cast, ep, key


def _hash(board):
    key = _extras(board)[2]
    for s, pc in board.piece_map().items():
        key ^= Z[pc.piece_type if pc.color else pc.piece_type | 8][s]
    return key


def _setup(board):
    cast, ep, key = _extras(board)
    for s in range(64):
        B[s] = 0
    mg = eg = ph = pk = 0
    for s, pc in board.piece_map().items():
        p = pc.piece_type if pc.color else pc.piece_type | 8
        B[s] = p
        mg += MG[p][s]
        eg += EG[p][s]
        ph += PH[p]
        key ^= Z[p][s]
        if PKP[p]:
            pk ^= Z[p][s]
        if p & 7 == 6:
            K[p >> 3] = s
    return (0 if board.turn else 1, mg, eg, ph, key, pk, cast, ep, board.halfmove_clock)


def _think(board, moves):
    if len(PKT) > 60000:
        PKT.clear()
    H[:] = [h >> 1 for h in H]
    for k in KILL:
        k[0] = k[1] = 0
    st = _setup(board)
    stm, mg, eg, ph, key, pk, cast, ep, hmc = st
    seen.clear()
    seen.add(key)
    n = min(hmc, len(board.move_stack))
    for _ in range(n):
        board.pop()
        seen.add(_hash(board))

    chk = attacked(K[stm], 1 - stm)
    order = {x & 32767: x >> 15 for x in gen_all(stm, cast, ep, chk)}
    e = TT[key & TTMASK]
    if e is not None and e[0] == key and e[4]:
        order[e[4]] = 16000
    moves.sort(key=lambda m: order.get(m, 0), reverse=True)
    RB[0] = moves[0]

    score = 0
    for depth in range(1, 61):
        if depth >= 4 and abs(score) < MATEB:
            lo, hi = score - 40, score + 40
        else:
            lo, hi = -INF, INF
        while True:
            v = search_root(moves, depth, lo, hi, st)
            bm = RB[0]
            if moves[0] != bm:
                moves.remove(bm)
                moves.insert(0, bm)
            if v <= lo and lo > -INF:
                lo = -INF
            elif v >= hi and hi < INF:
                hi = INF
            else:
                break
        score = v
        if abs(score) > MATEB and depth >= MATE - abs(score) + 1:
            break


def choose(board, seconds):
    global STOP
    t0 = clock()
    STOP = t0 + max(0.005, min(seconds * 0.8, seconds - 0.03))
    legal = {}
    for mv in board.legal_moves:
        legal[mv.from_square | mv.to_square << 6 | (mv.promotion or 0) << 12] = mv
    moves = list(legal)
    if len(moves) == 1:
        return legal[moves[0]]
    first = moves[0]
    RB[0] = first
    try:
        _think(board, moves)
    except Timeout:
        pass
    except Exception:
        pass
    return legal.get(RB[0]) or legal[first]