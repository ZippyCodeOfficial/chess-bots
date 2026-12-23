import gc
import math
import random
from time import perf_counter as clock

import chess

gc.disable()  # avoid collector pauses; the engine creates practically no cycles

INF = 1000000
MATE = 100000
MT = 90000

# ---------------------------------------------------------------- tables
_MGV = [0, 82, 337, 365, 477, 1025, 0]
_EGV = [0, 94, 281, 297, 512, 936, 0]
_PHV = [0, 0, 1, 1, 2, 4, 0]
_Z8 = [0] * 8
_MG = [None,
 _Z8 + [98,134,61,95,68,126,34,-11, -6,7,26,31,65,56,25,-20,
 -14,13,6,21,23,12,17,-23, -27,-2,-5,12,17,6,10,-25,
 -26,-4,-4,-10,3,3,33,-12, -35,-1,-20,-23,-15,24,38,-22] + _Z8,
 [-167,-89,-34,-49,61,-97,-15,-107, -73,-41,72,36,23,62,7,-17,
 -47,60,37,65,84,129,73,44, -9,17,19,53,37,69,18,22,
 -13,4,16,13,28,19,21,-8, -23,-9,12,10,19,17,25,-16,
 -29,-53,-12,-3,-1,18,-14,-19, -105,-21,-58,-33,-17,-28,-19,-23],
 [-29,4,-82,-37,-25,-42,7,-8, -26,16,-18,-13,30,59,18,-47,
 -16,37,43,40,35,50,37,-2, -4,5,19,50,37,37,7,-2,
 -6,13,13,26,34,12,10,4, 0,15,15,15,14,27,18,10,
 4,15,16,0,7,21,33,1, -33,-3,-14,-21,-13,-12,-39,-21],
 [32,42,32,51,63,9,31,43, 27,32,58,62,80,67,26,44,
 -5,19,26,36,17,45,61,16, -24,-11,7,26,24,35,-8,-20,
 -36,-26,-12,-1,9,-7,6,-23, -45,-25,-16,-17,3,0,-5,-33,
 -44,-16,-20,-9,-1,11,-6,-71, -19,-13,1,17,16,7,-37,-26],
 [-28,0,29,12,59,44,43,45, -24,-39,-5,1,-16,57,28,54,
 -13,-17,7,8,29,56,47,57, -27,-27,-16,-16,-1,17,-2,1,
 -9,-26,-9,-10,-2,-4,3,-3, -14,2,-11,-2,-5,2,14,5,
 -35,-8,11,2,8,15,-3,1, -1,-18,-9,10,-15,-25,-31,-50],
 [-65,23,16,-15,-56,-34,2,13, 29,-1,-20,-7,-8,-4,-38,-29,
 -9,24,2,-16,-20,6,22,-22, -17,-20,-12,-27,-30,-25,-14,-36,
 -49,-1,-27,-39,-46,-44,-33,-51, -14,-14,-22,-46,-44,-30,-15,-27,
 1,7,-8,-64,-43,-16,9,8, -15,36,12,-54,8,-28,24,14]]
_EG = [None,
 _Z8 + [178,173,158,134,147,132,165,187, 94,100,85,67,56,53,82,84,
 32,24,13,5,-2,4,17,17, 13,9,-3,-7,-7,-8,3,-1,
 4,7,-6,1,0,-5,-1,-8, 13,8,8,10,13,0,2,-7] + _Z8,
 [-58,-38,-13,-28,-31,-27,-63,-99, -25,-8,-25,-2,-9,-25,-24,-52,
 -24,-20,10,9,-1,-9,-19,-41, -17,3,22,22,22,11,8,-18,
 -18,-6,16,25,16,17,4,-18, -23,-3,-1,15,10,-3,-20,-22,
 -42,-20,-10,-5,-2,-20,-23,-44, -29,-51,-23,-15,-22,-18,-50,-64],
 [-14,-21,-11,-8,-7,-9,-17,-24, -8,-4,7,-12,-3,-13,-4,-14,
 2,-8,0,-1,-2,6,0,4, -3,9,12,9,14,10,3,2,
 -6,3,13,19,7,10,-3,-9, -12,-3,8,10,13,3,-7,-15,
 -14,-18,-7,-1,4,-9,-15,-27, -23,-9,-23,-5,-9,-16,-5,-17],
 [13,10,18,15,12,12,8,5, 11,13,13,11,-3,3,8,3,
 7,7,7,5,4,-3,-5,-3, 4,3,13,1,2,1,-1,2,
 3,5,8,4,-5,-6,-8,-11, -4,0,-5,-1,-7,-12,-8,-16,
 -6,-6,0,2,-9,-9,-11,-3, -9,2,3,-1,-5,-13,4,-20],
 [-9,22,22,27,27,19,10,20, -17,20,32,41,58,25,30,0,
 -20,6,9,49,47,35,19,9, 3,22,24,45,57,40,57,36,
 -18,28,19,47,31,34,39,23, -16,-27,15,6,9,17,10,5,
 -22,-23,-30,-16,-16,-23,-36,-32, -33,-28,-22,-43,-5,-32,-20,-41],
 [-74,-35,-18,-18,-11,15,4,-17, -12,17,14,17,17,38,23,11,
 10,17,23,15,20,45,44,13, -8,22,24,27,26,33,26,3,
 -18,-4,21,24,27,23,9,-11, -19,-3,11,21,23,16,7,-9,
 -27,-11,4,13,14,4,-5,-17, -53,-34,-21,-11,-28,-14,-24,-43]]

# Pieces: white 1..6, black -1..-6 (negative list indices are used on purpose).
BIAS = 1 << 19
X0 = BIAS | (BIAS << 20)
_rng = random.Random(20240607)

V = [[0] * 64 for _ in range(13)]    # packed eg | mg<<20 | phase<<40 | bishops
O = [[0] * 64 for _ in range(13)]    # quiet ordering, own perspective
Z = [[0] * 64 for _ in range(13)]    # zobrist; pawn/king key in the high bits
ZP = [[0] * 64 for _ in range(13)]
for _p in range(1, 7):
    for _s in range(64):
        _m = _MGV[_p] + _MG[_p][_s ^ 56]
        _e = _EGV[_p] + _EG[_p][_s ^ 56]
        _c = _PHV[_p] << 40
        V[_p][_s] = _e + (_m << 20) + _c + ((1 << 48) if _p == 3 else 0)
        V[-_p][_s ^ 56] = -_e - (_m << 20) + _c + ((1 << 52) if _p == 3 else 0)
        O[_p][_s] = _MG[_p][_s ^ 56]
        O[-_p][_s ^ 56] = _MG[_p][_s ^ 56]
        for _q in (_p, -_p):
            if _p == 1 or _p == 6:
                ZP[_q][_s] = _rng.getrandbits(60)
            Z[_q][_s] = _rng.getrandbits(64) | (ZP[_q][_s] << 64)
H = [row[:] for row in O]
ZS = _rng.getrandbits(64)
ZEP = [_rng.getrandbits(64) for _ in range(64)] + [0]   # index -1 -> 0
ZC = [_rng.getrandbits(64) for _ in range(16)]

VAL = [0, 100, 320, 335, 500, 950, 0, 0, 950, 500, 335, 320, 100]
MVV = [10 * v for v in VAL]

BPAIR = [0] * 256
for _i in range(256):
    BPAIR[_i] = (28 if (_i & 15) >= 2 else 0) - (28 if (_i >> 4) >= 2 else 0)


def _ray(s, df, dr):
    out = []
    f, r = (s & 7) + df, (s >> 3) + dr
    while 0 <= f < 8 and 0 <= r < 8:
        out.append(r * 8 + f)
        f += df
        r += dr
    return tuple(out)


def _steps(s, ds):
    out = []
    for df, dr in ds:
        f, r = (s & 7) + df, (s >> 3) + dr
        if 0 <= f < 8 and 0 <= r < 8:
            out.append(r * 8 + f)
    return tuple(out)


_DD = ((1, 1), (1, -1), (-1, 1), (-1, -1))
_OD = ((1, 0), (-1, 0), (0, 1), (0, -1))
_ND = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
DIAG = [tuple(r for r in (_ray(s, *d) for d in _DD) if r) for s in range(64)]
ORTH = [tuple(r for r in (_ray(s, *d) for d in _OD) if r) for s in range(64)]
KNI = [_steps(s, _ND) for s in range(64)]
KIN = [_steps(s, _DD + _OD) for s in range(64)]
LEAP = [None, None, KNI, None, None, None, KIN]
RAYS = [None, None, None, DIAG, ORTH,
        [DIAG[s] + ORTH[s] for s in range(64)], None]
# PCAP[side][sq]: squares a pawn of that side on sq attacks
PCAP = [None,
        [_steps(s, ((-1, 1), (1, 1))) for s in range(64)],
        [_steps(s, ((-1, -1), (1, -1))) for s in range(64)]]
ADJ = [_steps(s, ((-1, 0), (1, 0))) for s in range(64)]
ALN = [[False] * 64 for _ in range(64)]
for _s in range(64):
    for _r in DIAG[_s] + ORTH[_s]:
        for _t in _r:
            ALN[_s][_t] = True
DIST = [[max(abs((i & 7) - (j & 7)), abs((i >> 3) - (j >> 3)))
         for j in range(64)] for i in range(64)]
CDIST = [int(abs((i & 7) - 3.5) + abs((i >> 3) - 3.5)) for i in range(64)]
CM = [15] * 64     # castling masks: WK 1, WQ 2, BK 4, BQ 8
CM[4] = 12
CM[7] = 14
CM[0] = 13
CM[60] = 3
CM[63] = 11
CM[56] = 7
CROOK = {6: (7, 5), 2: (0, 3), 62: (63, 61), 58: (56, 59)}
LMR = [[0] * 256 for _ in range(64)]
for _d in range(1, 64):
    for _n in range(1, 256):
        LMR[_d][_n] = int(0.6 + math.log(_d) * math.log(_n) / 2.1)

# ---------------------------------------------------------------- state
b = [0] * 64
K = [0, 0, 0]          # K[1] white king, K[-1] black king
TT = {}
PC = {}
rep = set()
KILL = [[0, 0] for _ in range(140)]
ROOT = [0]
DL = [0.0]


class Timeout(Exception):
    pass


# ---------------------------------------------------------------- board
def attacked(sq, s):
    """Is sq attacked by side s?"""
    bb = b
    n = 2 * s
    for t in KNI[sq]:
        if bb[t] == n:
            return True
    for t in PCAP[-s][sq]:
        if bb[t] == s:
            return True
    if DIST[K[s]][sq] == 1:
        return True
    q = 5 * s
    n = 3 * s
    for ray in DIAG[sq]:
        for t in ray:
            p = bb[t]
            if p:
                if p == n or p == q:
                    return True
                break
    n = 4 * s
    for ray in ORTH[sq]:
        for t in ray:
            p = bb[t]
            if p:
                if p == n or p == q:
                    return True
                break
    return False


def gen_caps(side, ep):
    bb = b
    out = []
    add = out.append
    mvv = MVV
    pc = PCAP[side]
    up = 8 * side
    for fr, p in enumerate(bb):
        if p:
            q = p * side
            if q > 0:
                if q == 1:
                    for to in pc[fr]:
                        t = bb[to]
                        if t:
                            if t * side < 0:
                                m = fr | (to << 6)
                                if 8 <= to < 56:
                                    add(((mvv[t] - 1) << 16) | m)
                                else:
                                    add(((mvv[t] + 9000) << 16) | m | (5 << 12))
                                    add((5 << 16) | m | (2 << 12))
                        elif to == ep:
                            add((999 << 16) | fr | (to << 6))
                    to = fr + up
                    if (to >= 56 or to < 8) and not bb[to]:
                        m = fr | (to << 6)
                        add((9000 << 16) | m | (5 << 12))
                        add((4 << 16) | m | (2 << 12))
                elif q == 2 or q == 6:
                    for to in LEAP[q][fr]:
                        t = bb[to]
                        if t and t * side < 0:
                            add(((mvv[t] - q) << 16) | fr | (to << 6))
                else:
                    for ray in RAYS[q][fr]:
                        for to in ray:
                            t = bb[to]
                            if t:
                                if t * side < 0:
                                    add(((mvv[t] - q) << 16) | fr | (to << 6))
                                break
    return out


def gen_quiets(side, cr, incheck):
    bb = b
    out = []
    add = out.append
    up = 8 * side
    for fr, p in enumerate(bb):
        if p:
            q = p * side
            if q > 0:
                h = H[p]
                base = O[p][fr]
                if q == 1:
                    to = fr + up
                    if not bb[to] and 8 <= to < 56:
                        add(((h[to] - base) << 16) | fr | (to << 6))
                        if (fr >> 3) == (1 if side > 0 else 6):
                            to += up
                            if not bb[to]:
                                add(((h[to] - base) << 16) | fr | (to << 6))
                elif q == 2 or q == 6:
                    for to in LEAP[q][fr]:
                        if not bb[to]:
                            add(((h[to] - base) << 16) | fr | (to << 6))
                else:
                    for ray in RAYS[q][fr]:
                        for to in ray:
                            if bb[to]:
                                break
                            add(((h[to] - base) << 16) | fr | (to << 6))
    if cr and not incheck:
        if side > 0:
            k = 4
            c = cr & 3
        else:
            k = 60
            c = cr >> 2
        if c & 1 and not bb[k + 1] and not bb[k + 2] \
                and not attacked(k + 1, -side):
            add((60 << 16) | k | ((k + 2) << 6))
        if c & 2 and not bb[k - 1] and not bb[k - 2] and not bb[k - 3] \
                and not attacked(k - 1, -side):
            add((50 << 16) | k | ((k - 2) << 6))
    return out


# ---------------------------------------------------------------- evaluation
PMG = [0, 0, 2, 5, 15, 30, 45, 0]
PEG = [0, 6, 10, 25, 45, 75, 100, 0]


def pawn_eval(pk):
    mg = eg = 0
    wp = []
    bp = []
    # arrays are offset by one so that files -1 and 8 exist
    wn = [0] * 10
    bn = [0] * 10
    wmin = [9] * 10
    bmax = [-1] * 10
    for s, p in enumerate(b):
        if p == 1:
            f = (s & 7) + 1
            r = s >> 3
            wp.append((s, f, r))
            wn[f] += 1
            if r < wmin[f]:
                wmin[f] = r
        elif p == -1:
            f = (s & 7) + 1
            r = s >> 3
            bp.append((s, f, r))
            bn[f] += 1
            if r > bmax[f]:
                bmax[f] = r
    wk = K[1]
    bk = K[-1]
    for s, f, r in wp:
        if not wn[f - 1] and not wn[f + 1]:
            mg -= 11
            eg -= 12
        if bmax[f] <= r and bmax[f - 1] <= r and bmax[f + 1] <= r:
            mg += PMG[r]
            eg += PEG[r]
            if r >= 3:
                eg += (r - 2) * (4 * DIST[bk][s + 8] - 2 * DIST[wk][s + 8])
    for s, f, r in bp:
        if not bn[f - 1] and not bn[f + 1]:
            mg += 11
            eg += 12
        if wmin[f] >= r and wmin[f - 1] >= r and wmin[f + 1] >= r:
            q = 7 - r
            mg -= PMG[q]
            eg -= PEG[q]
            if q >= 3:
                eg -= (q - 2) * (4 * DIST[wk][s - 8] - 2 * DIST[bk][s - 8])
    for f in range(1, 9):
        if wn[f] > 1:
            mg -= 8 * (wn[f] - 1)
            eg -= 18 * (wn[f] - 1)
        if bn[f] > 1:
            mg += 8 * (bn[f] - 1)
            eg += 18 * (bn[f] - 1)
    # king shelter
    kf = min(max((wk & 7) + 1, 2), 7)
    for f in (kf - 1, kf, kf + 1):
        if not wn[f]:
            mg -= 16
            if not bn[f]:
                mg -= 8
    kf = min(max((bk & 7) + 1, 2), 7)
    for f in (kf - 1, kf, kf + 1):
        if not bn[f]:
            mg += 16
            if not wn[f]:
                mg += 8
    e = (mg, eg, len(wp), len(bp))
    PC[pk] = e
    return e


def evaluate(x, pk, side):
    e = PC.get(pk) or pawn_eval(pk)
    ph = (x >> 40) & 255
    if ph > 24:
        ph = 24
    s = ((((x >> 20) & 0xFFFFF) - BIAS + e[0]) * ph
         + ((x & 0xFFFFF) - BIAS + e[1]) * (24 - ph)) // 24 + BPAIR[x >> 48]
    if ph <= 12:
        if s > 0:
            if not e[2] and s < 450:
                s //= 4
            elif not e[3] and s > 400:
                s += 10 * CDIST[K[-1]] + 5 * (7 - DIST[K[1]][K[-1]])
        else:
            if not e[3] and s > -450:
                s = -(-s // 4)
            elif not e[2] and s < -400:
                s -= 10 * CDIST[K[1]] + 5 * (7 - DIST[K[1]][K[-1]])
    return s + 10 if side > 0 else 10 - s


# ---------------------------------------------------------------- search
def qs(a, be, side, ep, x, pk):
    if clock() > DL[0]:
        raise Timeout
    st = evaluate(x, pk, side)
    if st >= be:
        return st
    best = st
    if st > a:
        a = st
    moves = gen_caps(side, ep)
    if not moves:
        return best
    moves.sort(reverse=True)
    bb = b
    ks = K[side]
    aln = ALN[ks]
    incheck = attacked(ks, -side)
    for m in moves:
        fr = m & 63
        to = (m >> 6) & 63
        pr = (m >> 12) & 7
        p = bb[fr]
        cap = bb[to]
        isep = to == ep and p == side
        if not pr:
            g = st + (100 if isep else VAL[cap]) + 160
            if g <= a:
                if g > best:
                    best = g
                continue
        elif pr == 2:
            continue
        if VAL[p] > VAL[cap] + 50 and attacked(to, -side):
            continue
        vp = V[p]
        nx = x - vp[fr] - V[cap][to]
        npk = pk ^ ZP[p][fr] ^ ZP[cap][to]
        np = p
        if pr:
            np = pr * side
        elif isep:
            cs = to - 8 * side
            bb[cs] = 0
            nx -= V[-side][cs]
            npk ^= ZP[-side][cs]
        nx += V[np][to]
        npk ^= ZP[np][to]
        bb[fr] = 0
        bb[to] = np
        isk = fr == ks
        if isk:
            K[side] = to
        if (incheck or isk or isep or aln[fr]) and attacked(K[side], -side):
            v = None
        else:
            v = -qs(-be, -a, -side, -1, nx, npk)
        bb[fr] = p
        bb[to] = cap
        if isk:
            K[side] = fr
        elif isep:
            bb[cs] = -side
        if v is None:
            continue
        if v > best:
            best = v
            if v > a:
                a = v
                if v >= be:
                    break
    return best


def search(d, a, be, ply, side, ep, cr, x, key, hmc, nullok):
    if clock() > DL[0]:
        raise Timeout
    if ply:
        if key in rep:
            return 0
        if ply > 100:
            return evaluate(x, key >> 64, side)
    ks = K[side]
    incheck = attacked(ks, -side)
    if incheck:
        d += 1
    if hmc >= 100 and ply and not incheck:
        return 0
    if d <= 0:
        return qs(a, be, side, ep, x, key >> 64)
    pv = be - a > 1
    ttm = 0
    e = TT.get(key)
    if e:
        ttm = e[3]
        if not pv and e[0] >= d and hmc < 90:
            s = e[1]
            if s > MT:
                s -= ply
            elif s < -MT:
                s += ply
            fl = e[2]
            if fl == 0 or (fl == 1 and s <= a) or (fl == 2 and s >= be):
                return s
    fut = False
    fv = 0
    if not incheck and not pv and -MT < a and be < MT:
        ev = evaluate(x, key >> 64, side)
        if d <= 3 and ev - 90 * d >= be:
            return ev
        if d <= 2 and ev + 280 * d <= a:
            v = qs(a, be, side, ep, x, key >> 64)
            if v <= a:
                return v
        if nullok and d >= 2 and ev >= be and ((x >> 40) & 255) >= 6:
            rep.add(key)
            v = -search(d - 3 - d // 4, -be, 1 - be, ply + 1, -side, -1, cr,
                        x, key ^ ZS ^ ZEP[ep], hmc + 1, False)
            rep.discard(key)
            if v >= be:
                return v if v < MT else be
        if d <= 3:
            fv = ev + 60 + 90 * d
            fut = fv <= a
    if not ttm and d >= 4:
        d -= 1

    rep.add(key)
    bb = b
    aln = ALN[ks]
    a0 = a
    best = -INF
    bm = 0
    legal = 0
    bad = []
    tried = []
    kl = KILL[ply]
    ply1 = ply + 1
    kbase = key ^ ZS ^ ZEP[ep] ^ ZC[cr]
    lmp = 4 + 3 * d * d if (d <= 3 and not pv and not incheck) else 999
    cut = False
    for stage in (0, 1, 2, 3):
        if stage == 0:
            if not ttm:
                continue
            moves = (ttm,)
        elif stage == 1:
            moves = gen_caps(side, ep)
            moves.sort(reverse=True)
        elif stage == 2:
            if fut and legal:
                if fv > best:
                    best = fv
                continue
            moves = gen_quiets(side, cr, incheck)
            k1, k2 = kl
            if k1:
                for i, m in enumerate(moves):
                    q = m & 0xFFFF
                    if q == k1:
                        moves[i] = m + (1 << 41)
                    elif q == k2:
                        moves[i] = m + (1 << 40)
            moves.sort(reverse=True)
        else:
            moves = bad
        for m in moves:
            m &= 0xFFFF
            if stage and m == ttm:
                continue
            fr = m & 63
            to = (m >> 6) & 63
            pr = m >> 12
            p = bb[fr]
            cap = bb[to]
            if stage == 1:
                if VAL[p] > VAL[cap] + 50 and attacked(to, -side):
                    bad.append(m)
                    continue
            elif stage == 2 and legal:
                if fut:
                    if fv > best:
                        best = fv
                    break
                if legal > lmp and best > -MT:
                    break
            t = p * side
            np = p
            nep = -1
            isep = False
            castle = None
            ncr = cr & CM[fr] & CM[to]
            zp = Z[p]
            vp = V[p]
            nx = x + vp[to] - vp[fr] - V[cap][to]
            nk = kbase ^ zp[fr] ^ zp[to] ^ Z[cap][to] ^ ZC[ncr]
            nh = 0 if (cap or t == 1) else hmc + 1
            if t == 1:
                if to == ep:
                    isep = True
                    cs = to - 8 * side
                    bb[cs] = 0
                    nx -= V[-side][cs]
                    nk ^= Z[-side][cs]
                elif pr:
                    np = pr * side
                    nx += V[np][to] - vp[to]
                    nk ^= zp[to] ^ Z[np][to]
                elif to - fr == 16 * side:
                    for s in ADJ[to]:
                        if bb[s] == -side:
                            nep = fr + 8 * side
                            nk ^= ZEP[nep]
                            break
            elif t == 6:
                K[side] = to
                if to - fr == 2 or fr - to == 2:
                    castle = CROOK[to]
                    rf, rt = castle
                    r = 4 * side
                    bb[rf] = 0
                    bb[rt] = r
                    nx += V[r][rt] - V[r][rf]
                    nk ^= Z[r][rt] ^ Z[r][rf]
            bb[fr] = 0
            bb[to] = np
            if (incheck or t == 6 or isep or aln[fr]) \
                    and attacked(K[side], -side):
                v = None
            else:
                legal += 1
                quiet = not (cap or pr or isep)
                if legal == 1:
                    v = -search(d - 1, -be, -a, ply1, -side, nep, ncr,
                                nx, nk, nh, True)
                else:
                    r = 0
                    if d >= 3 and legal > 3 and not incheck \
                            and (quiet or stage == 3):
                        r = LMR[d if d < 64 else 63][legal]
                        if pv and r:
                            r -= 1
                        if r > d - 2:
                            r = d - 2
                    v = -search(d - 1 - r, -a - 1, -a, ply1, -side, nep, ncr,
                                nx, nk, nh, True)
                    if r and v > a:
                        v = -search(d - 1, -a - 1, -a, ply1, -side, nep, ncr,
                                    nx, nk, nh, True)
                    if a < v < be:
                        v = -search(d - 1, -be, -a, ply1, -side, nep, ncr,
                                    nx, nk, nh, True)
            bb[fr] = p
            bb[to] = cap
            if isep:
                bb[cs] = -side
            elif t == 6:
                K[side] = fr
                if castle:
                    rf, rt = castle
                    bb[rt] = 0
                    bb[rf] = 4 * side
            if v is None:
                continue
            if v > best:
                best = v
                if v > a:
                    a = v
                    bm = m
                    if ply == 0:
                        ROOT[0] = m
                    if v >= be:
                        if quiet:
                            if kl[0] != m:
                                kl[1] = kl[0]
                                kl[0] = m
                            h = H[p]
                            if h[to] < 20000:
                                h[to] += d * d
                            for q, s in tried:
                                H[q][s] -= d
                        cut = True
                        break
            if quiet:
                tried.append((p, to))
        if cut:
            break
    rep.discard(key)
    if not legal:
        return ply - MATE if incheck else 0
    s = best
    if s > MT:
        s += ply
    elif s < -MT:
        s -= ply
    TT[key] = (d, s, 2 if best >= be else (0 if best > a0 else 1), bm or ttm)
    return best


# ---------------------------------------------------------------- interface
def _state(board):
    """Return (piece list, x, key, ep, castling, side) for a chess.Board."""
    arr = [0] * 64
    x = X0
    key = 0
    for s, pc in board.piece_map().items():
        p = pc.piece_type if pc.color else -pc.piece_type
        arr[s] = p
        x += V[p][s]
        key ^= Z[p][s]
    side = 1 if board.turn else -1
    if side < 0:
        key ^= ZS
    cr = 0
    if board.castling_rights:
        if board.has_kingside_castling_rights(True):
            cr |= 1
        if board.has_queenside_castling_rights(True):
            cr |= 2
        if board.has_kingside_castling_rights(False):
            cr |= 4
        if board.has_queenside_castling_rights(False):
            cr |= 8
    ep = -1
    if board.ep_square is not None:
        for s in ADJ[board.ep_square - 8 * side]:
            if arr[s] == side:
                ep = board.ep_square
                break
    key ^= ZC[cr] ^ ZEP[ep]
    return arr, x, key, ep, cr, side


def _think(board):
    if len(TT) > 200000:
        TT.clear()
    if len(PC) > 60000:
        PC.clear()
    arr, x, key, ep, cr, side = _state(board)
    hmc = board.halfmove_clock
    rep.clear()
    for _ in range(min(hmc, len(board.move_stack), 100)):
        board.pop()
        rep.add(_state(board)[2])
    b[:] = arr
    K[1] = arr.index(6)
    K[-1] = arr.index(-6)
    for i in range(13):
        h = H[i]
        o = O[i]
        for j in range(64):
            if h[j] != o[j]:
                h[j] = o[j] + (h[j] - o[j]) // 4
    for k in KILL:
        k[0] = k[1] = 0
    score = 0
    try:
        for depth in range(1, 60):
            if depth >= 4 and abs(score) < MT:
                lo = score - 35
                hi = score + 35
            else:
                lo = -INF
                hi = INF
            while True:
                score = search(depth, lo, hi, 0, side, ep, cr, x, key, hmc,
                               False)
                if score <= lo and lo > -INF:
                    lo = -INF
                elif score >= hi and hi < INF:
                    hi = INF
                else:
                    break
            if abs(score) > MT and depth > MATE - abs(score) + 1:
                break
    except Timeout:
        pass


def choose(board, seconds):
    t0 = clock()
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    DL[0] = t0 + seconds * 0.78
    ROOT[0] = 0
    try:
        _think(board)
    except Exception:
        pass
    m = ROOT[0]
    if m:
        mv = chess.Move(m & 63, (m >> 6) & 63, (m >> 12) or None)
        if mv in legal:
            return mv
    return legal[0]