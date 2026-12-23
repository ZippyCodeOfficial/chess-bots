import gc
import math
import random
import time

import chess

TIME_FRACTION = 0.78
clock = time.perf_counter

INF = 32000
MATE = 30000
MATEB = 29000
MAXPLY = 60

# ---------------------------------------------------------------- tables
_MGV = [0, 82, 337, 365, 477, 1025, 0]
_EGV = [0, 94, 281, 297, 512, 936, 0]

_MGT = [None, [
    0, 0, 0, 0, 0, 0, 0, 0,
    98, 134, 61, 95, 68, 126, 34, -11,
    -6, 7, 26, 31, 65, 56, 25, -20,
    -14, 13, 6, 21, 23, 12, 17, -23,
    -27, -2, -5, 12, 17, 6, 10, -25,
    -26, -4, -4, -10, 3, 3, 33, -12,
    -35, -1, -20, -23, -15, 24, 38, -22,
    0, 0, 0, 0, 0, 0, 0, 0], [
    -167, -89, -34, -49, 61, -97, -15, -107,
    -73, -41, 72, 36, 23, 62, 7, -17,
    -47, 60, 37, 65, 84, 129, 73, 44,
    -9, 17, 19, 53, 37, 69, 18, 22,
    -13, 4, 16, 13, 28, 19, 21, -8,
    -23, -9, 12, 10, 19, 17, 25, -16,
    -29, -53, -12, -3, -1, 18, -14, -19,
    -105, -21, -58, -33, -17, -28, -19, -23], [
    -29, 4, -82, -37, -25, -42, 7, -8,
    -26, 16, -18, -13, 30, 59, 18, -47,
    -16, 37, 43, 40, 35, 50, 37, -2,
    -4, 5, 19, 50, 37, 37, 7, -2,
    -6, 13, 13, 26, 34, 12, 10, 4,
    0, 15, 15, 15, 14, 27, 18, 10,
    4, 15, 16, 0, 7, 21, 33, 1,
    -33, -3, -14, -21, -13, -12, -39, -21], [
    32, 42, 32, 51, 63, 9, 31, 43,
    27, 32, 58, 62, 80, 67, 26, 44,
    -5, 19, 26, 36, 17, 45, 61, 16,
    -24, -11, 7, 26, 24, 35, -8, -20,
    -36, -26, -12, -1, 9, -7, 6, -23,
    -45, -25, -16, -17, 3, 0, -5, -33,
    -44, -16, -20, -9, -1, 11, -6, -71,
    -19, -13, 1, 17, 16, 7, -37, -26], [
    -28, 0, 29, 12, 59, 44, 43, 45,
    -24, -39, -5, 1, -16, 57, 28, 54,
    -13, -17, 7, 8, 29, 56, 47, 57,
    -27, -27, -16, -16, -1, 17, -2, 1,
    -9, -26, -9, -10, -2, -4, 3, -3,
    -14, 2, -11, -2, -5, 2, 14, 5,
    -35, -8, 11, 2, 8, 15, -3, 1,
    -1, -18, -9, 10, -15, -25, -31, -50], [
    -65, 23, 16, -15, -56, -34, 2, 13,
    29, -1, -20, -7, -8, -4, -38, -29,
    -9, 24, 2, -16, -20, 6, 22, -22,
    -17, -20, -12, -27, -30, -25, -14, -36,
    -49, -1, -27, -39, -46, -44, -33, -51,
    -14, -14, -22, -46, -44, -30, -15, -27,
    1, 7, -8, -64, -43, -16, 9, 8,
    -15, 36, 12, -54, 8, -28, 24, 14]]

_EGT = [None, [
    0, 0, 0, 0, 0, 0, 0, 0,
    178, 173, 158, 134, 147, 132, 165, 187,
    94, 100, 85, 67, 56, 53, 82, 84,
    32, 24, 13, 5, -2, 4, 17, 17,
    13, 9, -3, -7, -7, -8, 3, -1,
    4, 7, -6, 1, 0, -5, -1, -8,
    13, 8, 8, 10, 13, 0, 2, -7,
    0, 0, 0, 0, 0, 0, 0, 0], [
    -58, -38, -13, -28, -31, -27, -63, -99,
    -25, -8, -25, -2, -9, -25, -24, -52,
    -24, -20, 10, 9, -1, -9, -19, -41,
    -17, 3, 22, 22, 22, 11, 8, -18,
    -18, -6, 16, 25, 16, 17, 4, -18,
    -23, -3, -1, 15, 10, -3, -20, -22,
    -42, -20, -10, -5, -2, -20, -23, -44,
    -29, -51, -23, -15, -22, -18, -50, -64], [
    -14, -21, -11, -8, -7, -9, -17, -24,
    -8, -4, 7, -12, -3, -13, -4, -14,
    2, -8, 0, -1, -2, 6, 0, 4,
    -3, 9, 12, 9, 14, 10, 3, 2,
    -6, 3, 13, 19, 7, 10, -3, -9,
    -12, -3, 8, 10, 13, 3, -7, -15,
    -14, -18, -7, -1, 4, -9, -15, -27,
    -23, -9, -23, -5, -9, -16, -5, -17], [
    13, 10, 18, 15, 12, 12, 8, 5,
    11, 13, 13, 11, -3, 3, 8, 3,
    7, 7, 7, 5, 4, -3, -5, -3,
    4, 3, 13, 1, 2, 1, -1, 2,
    3, 5, 8, 4, -5, -6, -8, -11,
    -4, 0, -5, -1, -7, -12, -8, -16,
    -6, -6, 0, 2, -9, -9, -11, -3,
    -9, 2, 3, -1, -5, -13, 4, -20], [
    -9, 22, 22, 27, 27, 19, 10, 20,
    -17, 20, 32, 41, 58, 25, 30, 0,
    -20, 6, 9, 49, 47, 35, 19, 9,
    3, 22, 24, 45, 57, 40, 57, 36,
    -18, 28, 19, 47, 31, 34, 39, 23,
    -16, -27, 15, 6, 9, 17, 10, 5,
    -22, -23, -30, -16, -16, -23, -36, -32,
    -33, -28, -22, -43, -5, -32, -20, -41], [
    -74, -35, -18, -18, -11, 15, 4, -17,
    -12, 17, 14, 17, 17, 38, 23, 11,
    10, 17, 23, 15, 20, 45, 44, 13,
    -8, 22, 24, 27, 26, 33, 26, 3,
    -18, -4, 21, 24, 27, 23, 9, -11,
    -19, -3, 11, 21, 23, 16, 7, -9,
    -27, -11, 4, 13, 14, 4, -5, -17,
    -53, -34, -21, -11, -28, -14, -24, -43]]

# Pieces: white 1..6, black 9..14, empty 0.  Tables are white-positive.
_Z64 = [0] * 64
BMG = [_Z64[:] for _ in range(16)]
BEG = [_Z64[:] for _ in range(16)]
ORD = [_Z64[:] for _ in range(16)]
for _p in range(1, 7):
    for _s in range(64):
        BMG[_p][_s] = _MGV[_p] + _MGT[_p][_s ^ 56]
        BEG[_p][_s] = _EGV[_p] + _EGT[_p][_s ^ 56]
        BMG[_p | 8][_s] = -(_MGV[_p] + _MGT[_p][_s])
        BEG[_p | 8][_s] = -(_EGV[_p] + _EGT[_p][_s])
        ORD[_p][_s] = _MGT[_p][_s ^ 56]
        ORD[_p | 8][_s] = _MGT[_p][_s]
MG = [x[:] for x in BMG]
EG = [x[:] for x in BEG]

PH = [0, 0, 1, 1, 2, 4, 0, 0, 0, 0, 1, 1, 2, 4, 0, 0]
VAL = [0, 100, 320, 335, 500, 950, 0, 0, 0, 100, 320, 335, 500, 950, 0, 0]

_rng = random.Random(20240607)
Z = [[_rng.getrandbits(60) for _ in range(64)] for _ in range(16)]
ZEP = [_rng.getrandbits(60) for _ in range(64)]
ZC = [_rng.getrandbits(60) for _ in range(16)]
ZSIDE = _rng.getrandbits(60)


def _step(s, deltas):
    f, r = s & 7, s >> 3
    return tuple((r + dr) * 8 + f + df for df, dr in deltas
                 if 0 <= f + df < 8 and 0 <= r + dr < 8)


def _rays(s, dirs):
    out = []
    for df, dr in dirs:
        ray = []
        f, r = (s & 7) + df, (s >> 3) + dr
        while 0 <= f < 8 and 0 <= r < 8:
            ray.append(r * 8 + f)
            f += df
            r += dr
        if ray:
            out.append(tuple(ray))
    return tuple(out)


_RD = ((0, 1), (0, -1), (1, 0), (-1, 0))
_BD = ((1, 1), (1, -1), (-1, 1), (-1, -1))
KN = [_step(s, ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1),
                (-1, -2), (-2, -1))) for s in range(64)]
KI = [_step(s, _RD + _BD) for s in range(64)]
RR = [_rays(s, _RD) for s in range(64)]
BR = [_rays(s, _BD) for s in range(64)]
QR = [RR[s] + BR[s] for s in range(64)]
PCAP = [[_step(s, ((-1, 1), (1, 1))) for s in range(64)],
        [_step(s, ((-1, -1), (1, -1))) for s in range(64)]]
RAYS = [None, None, None, BR, RR, QR]
STEPS = [None, None, KN, None, None, None, KI]

ALN = [bytes(1 if (a & 7 == c & 7 or a >> 3 == c >> 3 or
                   abs((a & 7) - (c & 7)) == abs((a >> 3) - (c >> 3))) else 0
             for c in range(64)) for a in range(64)]
DIST = [[max(abs((a & 7) - (c & 7)), abs((a >> 3) - (c >> 3)))
         for c in range(64)] for a in range(64)]
MAN = [[abs((a & 7) - (c & 7)) + abs((a >> 3) - (c >> 3))
        for c in range(64)] for a in range(64)]
CENT = [max(3 - (s & 7), (s & 7) - 4) + max(3 - (s >> 3), (s >> 3) - 4)
        for s in range(64)]

CM = [15] * 64
CM[7] = 14
CM[0] = 13
CM[4] = 12
CM[63] = 11
CM[56] = 7
CM[60] = 3

LMR = [[0] * 256 for _ in range(80)]
for _d in range(1, 80):
    for _n in range(1, 256):
        LMR[_d][_n] = int(0.6 + math.log(_d) * math.log(_n) / 2.0)

TTSIZE = 1 << 18
TTMASK = TTSIZE - 1
TT = [None] * TTSIZE
PC = {}
HIST = [[0] * 4096, [0] * 4096]
KILL = [[0, 0] for _ in range(MAXPLY + 8)]
REP = set()
DEADLINE = 0.0
BEST = 0


class Timeout(Exception):
    pass


# ---------------------------------------------------------------- board
# pos = (b, stm, cr, ep, key, pk, mg, eg, ph, wk, bk, hmc)
# move = from | to << 6 | promo << 12

def attacked(b, sq, by):
    o = by << 3
    q = o | 5
    x = o | 4
    for ray in RR[sq]:
        for t in ray:
            p = b[t]
            if p:
                if p == x or p == q:
                    return True
                break
    x = o | 3
    for ray in BR[sq]:
        for t in ray:
            p = b[t]
            if p:
                if p == x or p == q:
                    return True
                break
    x = o | 2
    for t in KN[sq]:
        if b[t] == x:
            return True
    x = o | 1
    for t in PCAP[by ^ 1][sq]:
        if b[t] == x:
            return True
    x = o | 6
    for t in KI[sq]:
        if b[t] == x:
            return True
    return False


def make(pos, m):
    b, stm, cr, ep, key, pk, mg, eg, ph, wk, bk, hmc = pos
    f = m & 63
    t = (m >> 6) & 63
    b = b[:]
    p = b[f]
    c = b[t]
    b[f] = 0
    b[t] = p
    zp = Z[p]
    zd = zp[f] ^ zp[t]
    key ^= zd ^ ZSIDE
    x = MG[p]
    mg += x[t] - x[f]
    x = EG[p]
    eg += x[t] - x[f]
    hmc += 1
    if c:
        hmc = 0
        z = Z[c][t]
        key ^= z
        mg -= MG[c][t]
        eg -= EG[c][t]
        ph -= PH[c]
        if c & 7 == 1:
            pk ^= z
    if ep >= 0:
        key ^= ZEP[ep]
    nep = -1
    pt = p & 7
    if pt == 1:
        hmc = 0
        pk ^= zd
        d = t - f
        if d == 16 or d == -16:
            e = p ^ 8
            fl = t & 7
            if (fl and b[t - 1] == e) or (fl != 7 and b[t + 1] == e):
                nep = (f + t) >> 1
                key ^= ZEP[nep]
        elif t == ep:
            cs = t + 8 if stm else t - 8
            c = p ^ 8
            b[cs] = 0
            z = Z[c][cs]
            key ^= z
            pk ^= z
            mg -= MG[c][cs]
            eg -= EG[c][cs]
        elif m > 4095:
            n = (stm << 3) | (m >> 12)
            b[t] = n
            key ^= zp[t] ^ Z[n][t]
            pk ^= zp[t]
            mg += MG[n][t] - MG[p][t]
            eg += EG[n][t] - EG[p][t]
            ph += PH[n]
    elif pt == 6:
        pk ^= zd
        if stm:
            bk = t
        else:
            wk = t
        d = t - f
        if d == 2 or d == -2:
            if d == 2:
                rf = f + 3
                rt = f + 1
            else:
                rf = f - 4
                rt = f - 1
            r = b[rf]
            b[rf] = 0
            b[rt] = r
            key ^= Z[r][rf] ^ Z[r][rt]
            mg += MG[r][rt] - MG[r][rf]
            eg += EG[r][rt] - EG[r][rf]
    if cr:
        n = cr & CM[f] & CM[t]
        if n != cr:
            key ^= ZC[cr] ^ ZC[n]
            cr = n
    return (b, stm ^ 1, cr, nep, key, pk, mg, eg, ph, wk, bk, hmc)


def gencaps(pos):
    b = pos[0]
    stm = pos[1]
    ep = pos[3]
    out = []
    add = out.append
    for f, p in enumerate(b):
        if not p or p >> 3 != stm:
            continue
        pt = p & 7
        if pt == 1:
            for t in PCAP[stm][f]:
                c = b[t]
                if c:
                    if c >> 3 != stm:
                        if 8 <= t < 56:
                            add((((c & 7) * 8 + 7) << 15) | t << 6 | f)
                        else:
                            add((((c & 7) * 8 + 50) << 15) | 5 << 12 | t << 6 | f)
                elif t == ep:
                    add((15 << 15) | t << 6 | f)
            if stm:
                if f < 16 and not b[f - 8]:
                    add((45 << 15) | 5 << 12 | (f - 8) << 6 | f)
            elif f >= 48 and not b[f + 8]:
                add((45 << 15) | 5 << 12 | (f + 8) << 6 | f)
        elif pt == 2 or pt == 6:
            for t in STEPS[pt][f]:
                c = b[t]
                if c and c >> 3 != stm:
                    add((((c & 7) * 8 + 8 - pt) << 15) | t << 6 | f)
        else:
            for ray in RAYS[pt][f]:
                for t in ray:
                    c = b[t]
                    if c:
                        if c >> 3 != stm:
                            add((((c & 7) * 8 + 8 - pt) << 15) | t << 6 | f)
                        break
    out.sort(reverse=True)
    return out


def genquiets(pos, chk, h):
    b = pos[0]
    stm = pos[1]
    out = []
    add = out.append
    for f, p in enumerate(b):
        if not p or p >> 3 != stm:
            continue
        pt = p & 7
        o = ORD[p]
        s = o[f]
        if pt == 1:
            if stm:
                t = f - 8
                if not b[t]:
                    m = t << 6 | f
                    if t < 8:
                        add((-9000 << 15) | 2 << 12 | m)
                    else:
                        add((h[m] + o[t] - s) << 15 | m)
                        if f >= 48 and not b[f - 16]:
                            t = f - 16
                            m = t << 6 | f
                            add((h[m] + o[t] - s) << 15 | m)
            else:
                t = f + 8
                if not b[t]:
                    m = t << 6 | f
                    if t >= 56:
                        add((-9000 << 15) | 2 << 12 | m)
                    else:
                        add((h[m] + o[t] - s) << 15 | m)
                        if f < 16 and not b[f + 16]:
                            t = f + 16
                            m = t << 6 | f
                            add((h[m] + o[t] - s) << 15 | m)
        elif pt == 2 or pt == 6:
            for t in STEPS[pt][f]:
                if not b[t]:
                    m = t << 6 | f
                    add((h[m] + o[t] - s) << 15 | m)
        else:
            for ray in RAYS[pt][f]:
                for t in ray:
                    if b[t]:
                        break
                    m = t << 6 | f
                    add((h[m] + o[t] - s) << 15 | m)
    cr = pos[2]
    if cr and not chk:
        if stm:
            if cr & 4 and not b[61] and not b[62] and not attacked(b, 61, 0):
                m = 62 << 6 | 60
                add((h[m] + 60) << 15 | m)
            if cr & 8 and not b[59] and not b[58] and not b[57] \
                    and not attacked(b, 59, 0):
                m = 58 << 6 | 60
                add((h[m] + 45) << 15 | m)
        else:
            if cr & 1 and not b[5] and not b[6] and not attacked(b, 5, 1):
                m = 6 << 6 | 4
                add((h[m] + 60) << 15 | m)
            if cr & 2 and not b[3] and not b[2] and not b[1] \
                    and not attacked(b, 3, 1):
                m = 2 << 6 | 4
                add((h[m] + 45) << 15 | m)
    out.sort(reverse=True)
    return out


# ---------------------------------------------------------------- evaluation
PMG = (0, 0, 0, 5, 15, 30, 50, 0)
PEG = (0, 5, 10, 25, 45, 70, 90, 0)


def pawn_eval(b, wk, bk, pk):
    wp = [s for s in range(8, 56) if b[s] == 1]
    bp = [s for s in range(8, 56) if b[s] == 9]
    # files are shifted by one so that the borders need no special case
    wmin = [9] * 10
    bmax = [-1] * 10
    wc = [0] * 10
    bc = [0] * 10
    for s in wp:
        f = (s & 7) + 1
        r = s >> 3
        wc[f] += 1
        if r < wmin[f]:
            wmin[f] = r
    for s in bp:
        f = (s & 7) + 1
        r = s >> 3
        bc[f] += 1
        if r > bmax[f]:
            bmax[f] = r
    mg = eg = 0
    for s in wp:
        f = (s & 7) + 1
        r = s >> 3
        prot = False
        for t in PCAP[1][s]:
            if b[t] == 1:
                prot = True
        if prot:
            mg += 7
            eg += 5
        elif not wc[f - 1] and not wc[f + 1]:
            mg -= 9
            eg -= 12
        if wc[f] > 1:
            mg -= 4
            eg -= 10
        if bmax[f - 1] <= r and bmax[f] <= r and bmax[f + 1] <= r:
            mg += PMG[r]
            eg += PEG[r]
            if prot:
                eg += 4 * r
            if r > 2:
                eg += (DIST[bk][s + 8] * 5 - DIST[wk][s + 8] * 3) * (r - 2) // 2
    for s in bp:
        f = (s & 7) + 1
        r = s >> 3
        prot = False
        for t in PCAP[0][s]:
            if b[t] == 9:
                prot = True
        if prot:
            mg -= 7
            eg -= 5
        elif not bc[f - 1] and not bc[f + 1]:
            mg += 9
            eg += 12
        if bc[f] > 1:
            mg += 4
            eg += 10
        if wmin[f - 1] >= r and wmin[f] >= r and wmin[f + 1] >= r:
            q = 7 - r
            mg -= PMG[q]
            eg -= PEG[q]
            if prot:
                eg -= 4 * q
            if q > 2:
                eg -= (DIST[wk][s - 8] * 5 - DIST[bk][s - 8] * 3) * (q - 2) // 2
    # king shelter
    kf = wk & 7
    kr = wk >> 3
    if kr < 3:
        for f in range(max(0, kf - 1), min(7, kf + 1) + 1):
            if b[(kr + 1) * 8 + f] == 1:
                mg += 11
            elif b[(kr + 2) * 8 + f] == 1:
                mg += 6
            elif not wc[f + 1]:
                mg -= 14 if bc[f + 1] else 25
    else:
        mg -= 30
    kf = bk & 7
    kr = bk >> 3
    if kr > 4:
        for f in range(max(0, kf - 1), min(7, kf + 1) + 1):
            if b[(kr - 1) * 8 + f] == 9:
                mg -= 11
            elif b[(kr - 2) * 8 + f] == 9:
                mg -= 6
            elif not bc[f + 1]:
                mg += 14 if wc[f + 1] else 25
    else:
        mg += 30
    e = (mg, eg, len(wp), len(bp))
    PC[pk] = e
    return e


def evaluate(pos):
    b, stm, cr, ep, key, pk, mg, eg, ph, wk, bk, hmc = pos
    e = PC.get(pk)
    if e is None:
        e = pawn_eval(b, wk, bk, pk)
    mg += e[0]
    eg += e[1]
    if b.count(3) > 1:
        mg += 22
        eg += 42
    if b.count(11) > 1:
        mg -= 22
        eg -= 42
    if ph >= 24:
        s = mg
    else:
        s = (mg * ph + eg * (24 - ph)) // 24
        if ph <= 10:
            if s > 0:
                if not e[2] and s < 420:
                    s //= 5
                elif s > 300 and not e[3]:
                    s += CENT[bk] * 10 + (14 - MAN[wk][bk]) * 5
            elif s < 0:
                if not e[3] and s > -420:
                    s = -(-s // 5)
                elif s < -300 and not e[2]:
                    s -= CENT[wk] * 10 + (14 - MAN[wk][bk]) * 5
    if hmc > 20:
        s = s * (200 - hmc) // 180
    return 8 - s if stm else s + 8


def set_tables(b, wk, bk):
    """Root-dependent piece-square tables: rook files, outposts, tropism."""
    wf = [False] * 8
    bf = [False] * 8
    for s in range(8, 56):
        if b[s] == 1:
            wf[s & 7] = True
        elif b[s] == 9:
            bf[s & 7] = True
    trop = (0, 0, 5, 3, 4, 6)
    for side in (0, 1):
        own, opp = (wf, bf) if side == 0 else (bf, wf)
        ek = bk if side == 0 else wk
        sg = 1 if side == 0 else -1
        o = side << 3
        epawn = 9 - o
        up = 8 if side == 0 else -8
        for pt in (2, 3, 4, 5):
            p = o | pt
            m = BMG[p][:]
            e = BEG[p][:]
            k = trop[pt]
            for s in range(64):
                d = DIST[s][ek]
                x = (4 - d) * k if d < 4 else 0
                y = 0
                f = s & 7
                if pt == 4:
                    if not own[f]:
                        x += 12
                        y += 6
                        if not opp[f]:
                            x += 12
                            y += 4
                elif pt < 4:
                    r = s >> 3 if side == 0 else 7 - (s >> 3)
                    if 3 <= r <= 5:
                        safe = True
                        for g in (f - 1, f + 1):
                            if 0 <= g < 8:
                                q = (s & 56) + g + up
                                while 0 <= q < 64:
                                    if b[q] == epawn:
                                        safe = False
                                        break
                                    q += up
                        if safe:
                            v = 7
                            for q in PCAP[side ^ 1][s]:
                                if b[q] == (o | 1):
                                    v = 18
                            if pt == 3:
                                v //= 2
                            x += v
                            y += v // 2
                m[s] += sg * x
                e[s] += sg * y
            MG[p] = m
            EG[p] = e


# ---------------------------------------------------------------- search
def qs(pos, alpha, beta, ply):
    if clock() > DEADLINE:
        raise Timeout
    best = evaluate(pos)
    if best >= beta or ply > MAXPLY + 30:
        return best
    if best > alpha:
        alpha = best
    b = pos[0]
    stm = pos[1]
    ep = pos[3]
    opp = stm ^ 1
    k = pos[9 + stm]
    aln = ALN[k]
    base = best + 160
    for x in gencaps(pos):
        m = x & 32767
        f = m & 63
        t = (m >> 6) & 63
        c = b[t]
        p = b[f]
        if m > 4095:
            gain = VAL[c] + 850
        elif c:
            gain = VAL[c]
        else:
            gain = 100
        if base + gain <= alpha:
            if base + gain > best:
                best = base + gain
            continue
        if c and gain + 60 < VAL[p] and attacked(b, t, opp):
            continue
        child = make(pos, m)
        if f == k:
            if attacked(child[0], t, opp):
                continue
        elif aln[f] or t == ep:
            if attacked(child[0], k, opp):
                continue
        s = -qs(child, -beta, -alpha, ply + 1)
        if s > best:
            best = s
            if s > alpha:
                alpha = s
                if s >= beta:
                    return s
    return best


def search(pos, depth, alpha, beta, ply, chk, nullok):
    if clock() > DEADLINE:
        raise Timeout
    key = pos[4]
    if key in REP or pos[11] >= 100:
        return 0
    if ply >= MAXPLY:
        return evaluate(pos)
    if chk:
        depth += 1
    if depth <= 0:
        return qs(pos, alpha, beta, ply)
    # mate distance pruning
    if MATE - ply <= alpha:
        return alpha
    if ply - MATE >= beta:
        return beta

    pv = beta - alpha > 1
    ttm = 0
    ent = TT[key & TTMASK]
    if ent is not None and ent[0] == key:
        ttm = ent[4]
        if not pv and ent[1] >= depth:
            s = ent[3]
            if s > MATEB:
                s -= ply
            elif s < -MATEB:
                s += ply
            fl = ent[2]
            if fl == 0 or (fl == 1 and s >= beta) or (fl == 2 and s <= alpha):
                return s

    b = pos[0]
    stm = pos[1]
    ep = pos[3]
    opp = stm ^ 1
    fut = False
    if not chk:
        ev = evaluate(pos)
        if not pv and -MATEB < beta < MATEB:
            if depth <= 4 and ev - 85 * depth >= beta:
                return ev
            if depth <= 2 and ev + 220 * depth + 60 < alpha:
                s = qs(pos, alpha, beta, ply)
                if s <= alpha:
                    return s
            if nullok and depth >= 3 and ev >= beta:
                o = stm << 3
                if (o | 5) in b or (o | 4) in b or (o | 3) in b or (o | 2) in b:
                    r = 3 + depth // 4 + min((ev - beta) // 200, 2)
                    nk = key ^ ZSIDE
                    if ep >= 0:
                        nk ^= ZEP[ep]
                    child = (b, opp, pos[2], -1, nk, pos[5], pos[6], pos[7],
                             pos[8], pos[9], pos[10], pos[11] + 1)
                    REP.add(key)
                    s = -search(child, depth - r, -beta, 1 - beta, ply + 1,
                                False, False)
                    REP.discard(key)
                    if s >= beta:
                        return beta if s > MATEB else s
        if depth <= 3 and not pv and ev + 70 + 100 * depth <= alpha:
            fut = True
    if not ttm and depth >= 4:
        depth -= 1

    REP.add(key)
    k = pos[9 + stm]
    aln = ALN[k]
    ek = pos[9 + opp]
    h = HIST[stm]
    kl = KILL[ply]
    best = -INF
    bestm = 0
    alpha0 = alpha
    legal = 0
    tried = []
    bad = []
    lmp = 4 + 3 * depth * depth if depth <= 3 and not pv and not chk else 999
    lmr = LMR[depth if depth < 80 else 79]
    cut = False
    for stage in (0, 1, 2, 3):
        if stage == 0:
            if not ttm:
                continue
            lst = (ttm,)
        elif stage == 1:
            lst = gencaps(pos)
        elif stage == 2:
            if fut and legal and best > -MATEB:
                continue
            k1, k2 = kl
            h1 = h[k1]
            h[k1] = h1 + 200000
            h2 = h[k2]
            h[k2] = h2 + 100000
            lst = genquiets(pos, chk, h)
            h[k2] = h2
            h[k1] = h1
        else:
            if depth <= 2 and legal and not pv and not chk and best > -MATEB:
                break
            lst = bad
        for x in lst:
            m = x & 32767
            if stage and m == ttm:
                continue
            f = m & 63
            t = (m >> 6) & 63
            if stage == 1:
                c = b[t]
                if c and VAL[c] + 60 < VAL[b[f]] and attacked(b, t, opp):
                    bad.append(x)
                    continue
                quiet = False
            elif stage == 2:
                if legal and best > -MATEB and (fut or len(tried) >= lmp):
                    break
                quiet = m < 4096
            elif stage == 0:
                quiet = m < 4096 and not b[t] and not (
                    t == ep and b[f] & 7 == 1)
            else:
                quiet = False
            child = make(pos, m)
            nb = child[0]
            if f == k:
                if attacked(nb, t, opp):
                    continue
            elif chk or aln[f] or t == ep:
                if attacked(nb, k, opp):
                    continue
            legal += 1
            gives = attacked(nb, ek, stm)
            if legal == 1:
                s = -search(child, depth - 1, -beta, -alpha, ply + 1,
                            gives, True)
            else:
                r = 0
                if depth >= 3 and legal > 3 and not chk and not gives:
                    if quiet:
                        r = lmr[legal if legal < 256 else 255]
                        if pv:
                            r -= 1
                        if m == kl[0] or m == kl[1] or h[m] > 1200:
                            r -= 1
                        elif h[m] < -600:
                            r += 1
                        if r > depth - 2:
                            r = depth - 2
                        if r < 0:
                            r = 0
                    elif stage == 3:
                        r = 1
                s = -search(child, depth - 1 - r, -alpha - 1, -alpha,
                            ply + 1, gives, True)
                if r and s > alpha:
                    s = -search(child, depth - 1, -alpha - 1, -alpha,
                                ply + 1, gives, True)
                if pv and alpha < s < beta:
                    s = -search(child, depth - 1, -beta, -alpha, ply + 1,
                                gives, True)
            if s > best:
                best = s
                if s > alpha:
                    alpha = s
                    bestm = m
                    if s >= beta:
                        if quiet:
                            if kl[0] != m:
                                kl[1] = kl[0]
                                kl[0] = m
                            bn = min(depth * depth * 8, 800)
                            h[m] += bn - h[m] * bn // 4096
                            for q in tried:
                                h[q] -= bn + h[q] * bn // 4096
                        cut = True
                        break
            if quiet:
                tried.append(m)
        if cut:
            break
    REP.discard(key)
    if not legal:
        return ply - MATE if chk else 0
    s = best
    if s > MATEB:
        s += ply
    elif s < -MATEB:
        s -= ply
    TT[key & TTMASK] = (key, depth,
                        1 if best >= beta else (0 if best > alpha0 else 2),
                        s, bestm or ttm)
    return best


def root(pos, moves, depth, alpha, beta, chk):
    global BEST
    b = pos[0]
    stm = pos[1]
    best = -INF
    for i, m in enumerate(moves):
        child = make(pos, m)
        gives = attacked(child[0], child[10 - stm], stm)
        if i == 0:
            s = -search(child, depth - 1, -beta, -alpha, 1, gives, True)
        else:
            r = 0
            if depth >= 4 and i >= 5 and not chk and not gives \
                    and m < 4096 and not b[(m >> 6) & 63]:
                r = 1 if i < 15 else 2
            s = -search(child, depth - 1 - r, -alpha - 1, -alpha, 1,
                        gives, True)
            if r and s > alpha:
                s = -search(child, depth - 1, -alpha - 1, -alpha, 1,
                            gives, True)
            if alpha < s < beta:
                s = -search(child, depth - 1, -beta, -alpha, 1, gives, True)
        if s > best:
            best = s
            if s > alpha:
                alpha = s
                BEST = m
                if s >= beta:
                    break
    return best


# ---------------------------------------------------------------- interface
def read_board(board):
    b = [0] * 64
    key = 0
    for s, pc in board.piece_map().items():
        p = pc.piece_type if pc.color else pc.piece_type | 8
        b[s] = p
        key ^= Z[p][s]
    stm = 0 if board.turn else 1
    if stm:
        key ^= ZSIDE
    c = board.clean_castling_rights()
    cr = 0
    if c & chess.BB_H1:
        cr |= 1
    if c & chess.BB_A1:
        cr |= 2
    if c & chess.BB_H8:
        cr |= 4
    if c & chess.BB_A8:
        cr |= 8
    # ZC is only xored in relative form, so anchor it to "no rights"
    key ^= ZC[cr] ^ ZC[0]
    ep = -1
    e = board.ep_square
    if e is not None:
        own = (stm << 3) | 1
        for t in PCAP[stm ^ 1][e]:
            if b[t] == own:
                ep = e
        if ep >= 0:
            key ^= ZEP[ep]
    return b, stm, cr, ep, key


def think(board, table):
    global BEST
    b, stm, cr, ep, key = read_board(board)
    wk = b.index(6)
    bk = b.index(14)
    set_tables(b, wk, bk)
    pk = mg = eg = ph = 0
    for s, p in enumerate(b):
        if p:
            mg += MG[p][s]
            eg += EG[p][s]
            ph += PH[p]
            if p & 7 == 1 or p & 7 == 6:
                pk ^= Z[p][s]
    hmc = board.halfmove_clock
    pos = (b, stm, cr, ep, key, pk, mg, eg, ph, wk, bk, hmc)

    if len(PC) > 20000:
        PC.clear()
    for h in HIST:
        h[:] = [x // 2 if x > 0 else -(-x // 2) for x in h]
    for kl in KILL:
        kl[0] = kl[1] = 0

    ent = TT[key & TTMASK]
    ttm = ent[4] if ent is not None and ent[0] == key else 0

    def score(m):
        if m == ttm:
            return 1 << 30
        f = m & 63
        t = (m >> 6) & 63
        p = b[f]
        v = ORD[p][t] - ORD[p][f]
        if b[t]:
            v += 1000 + VAL[b[t]] * 8 - VAL[p]
        if m > 4095:
            v += 5000 if m >> 12 == 5 else -5000
        return v

    moves = sorted(table, key=score, reverse=True)
    BEST = moves[0]

    # earlier positions of the game since the last irreversible move
    REP.clear()
    REP.add(key)
    for _ in range(min(hmc, len(board.move_stack))):
        board.pop()
        REP.add(read_board(board)[4])

    chk = attacked(b, pos[9 + stm], stm ^ 1)
    prev = 0
    for depth in range(1, 50):
        if depth >= 4 and abs(prev) < MATEB:
            w = 30
            alpha = prev - w
            beta = prev + w
        else:
            w = 0
            alpha = -INF
            beta = INF
        while True:
            s = root(pos, moves, depth, alpha, beta, chk)
            if moves[0] != BEST:
                moves.remove(BEST)
                moves.insert(0, BEST)
            if s <= alpha and alpha > -INF:
                w *= 4
                alpha = s - w if w < 600 else -INF
            elif s >= beta and beta < INF:
                w *= 4
                beta = s + w if w < 600 else INF
            else:
                break
        prev = s
        TT[key & TTMASK] = (key, depth, 0, s, BEST)
        if abs(s) > MATEB and MATE - abs(s) <= depth:
            break


def choose(board, seconds):
    global DEADLINE, BEST
    start = clock()
    DEADLINE = start + seconds * TIME_FRACTION
    gc.disable()  # avoid collection pauses while the clock is running
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    table = {}
    for mv in legal:
        table[mv.from_square | mv.to_square << 6 |
              (mv.promotion or 0) << 12] = mv
    BEST = 0
    try:
        think(board, table)
    except Timeout:
        pass
    except Exception:
        pass
    mv = table.get(BEST)
    return mv if mv is not None else legal[0]