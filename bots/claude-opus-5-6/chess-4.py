import gc
import math
import random
from time import perf_counter

import chess

# Pieces: white P N B R Q K = 1..6, black = 9..14, empty = 0.  a1 = 0.
INF = 32000
MATE = 30000
MATE_ZONE = 29000


def P(mg, eg):
    return mg * 65536 + eg


_MG = [None, [
    0,0,0,0,0,0,0,0,
    98,134,61,95,68,126,34,-11,
    -6,7,26,31,65,56,25,-20,
    -14,13,6,21,23,12,17,-23,
    -27,-2,-5,12,17,6,10,-25,
    -26,-4,-4,-10,3,3,33,-12,
    -35,-1,-20,-23,-15,24,38,-22,
    0,0,0,0,0,0,0,0], [
    -167,-89,-34,-49,61,-97,-15,-107,
    -73,-41,72,36,23,62,7,-17,
    -47,60,37,65,84,129,73,44,
    -9,17,19,53,37,69,18,22,
    -13,4,16,13,28,19,21,-8,
    -23,-9,12,10,19,17,25,-16,
    -29,-53,-12,-3,-1,18,-14,-19,
    -105,-21,-58,-33,-17,-28,-19,-23], [
    -29,4,-82,-37,-25,-42,7,-8,
    -26,16,-18,-13,30,59,18,-47,
    -16,37,43,40,35,50,37,-2,
    -4,5,19,50,37,37,7,-2,
    -6,13,13,26,34,12,10,4,
    0,15,15,15,14,27,18,10,
    4,15,16,0,7,21,33,1,
    -33,-3,-14,-21,-13,-12,-39,-21], [
    32,42,32,51,63,9,31,43,
    27,32,58,62,80,67,26,44,
    -5,19,26,36,17,45,61,16,
    -24,-11,7,26,24,35,-8,-20,
    -36,-26,-12,-1,9,-7,6,-23,
    -45,-25,-16,-17,3,0,-5,-33,
    -44,-16,-20,-9,-1,11,-6,-71,
    -19,-13,1,17,16,7,-37,-26], [
    -28,0,29,12,59,44,43,45,
    -24,-39,-5,1,-16,57,28,54,
    -13,-17,7,8,29,56,47,57,
    -27,-27,-16,-16,-1,17,-2,1,
    -9,-26,-9,-10,-2,-4,3,-3,
    -14,2,-11,-2,-5,2,14,5,
    -35,-8,11,2,8,15,-3,1,
    -1,-18,-9,10,-15,-25,-31,-50], [
    -65,23,16,-15,-56,-34,2,13,
    29,-1,-20,-7,-8,-4,-38,-29,
    -9,24,2,-16,-20,6,22,-22,
    -17,-20,-12,-27,-30,-25,-14,-36,
    -49,-1,-27,-39,-46,-44,-33,-51,
    -14,-14,-22,-46,-44,-30,-15,-27,
    1,7,-8,-64,-43,-16,9,8,
    -15,36,12,-54,8,-28,24,14]]

_EG = [None, [
    0,0,0,0,0,0,0,0,
    178,173,158,134,147,132,165,187,
    94,100,85,67,56,53,82,84,
    32,24,13,5,-2,4,17,17,
    13,9,-3,-7,-7,-8,3,-1,
    4,7,-6,1,0,-5,-1,-8,
    13,8,8,10,13,0,2,-7,
    0,0,0,0,0,0,0,0], [
    -58,-38,-13,-28,-31,-27,-63,-99,
    -25,-8,-25,-2,-9,-25,-24,-52,
    -24,-20,10,9,-1,-9,-19,-41,
    -17,3,22,22,22,11,8,-18,
    -18,-6,16,25,16,17,4,-18,
    -23,-3,-1,15,10,-3,-20,-22,
    -42,-20,-10,-5,-2,-20,-23,-44,
    -29,-51,-23,-15,-22,-18,-50,-64], [
    -14,-21,-11,-8,-7,-9,-17,-24,
    -8,-4,7,-12,-3,-13,-4,-14,
    2,-8,0,-1,-2,6,0,4,
    -3,9,12,9,14,10,3,2,
    -6,3,13,19,7,10,-3,-9,
    -12,-3,8,10,13,3,-7,-15,
    -14,-18,-7,-1,4,-9,-15,-27,
    -23,-9,-23,-5,-9,-16,-5,-17], [
    13,10,18,15,12,12,8,5,
    11,13,13,11,-3,3,8,3,
    7,7,7,5,4,-3,-5,-3,
    4,3,13,1,2,1,-1,2,
    3,5,8,4,-5,-6,-8,-11,
    -4,0,-5,-1,-7,-12,-8,-16,
    -6,-6,0,2,-9,-9,-11,-3,
    -9,2,3,-1,-5,-13,4,-20], [
    -9,22,22,27,27,19,10,20,
    -17,20,32,41,58,25,30,0,
    -20,6,9,49,47,35,19,9,
    3,22,24,45,57,40,57,36,
    -18,28,19,47,31,34,39,23,
    -16,-27,15,6,9,17,10,5,
    -22,-23,-30,-16,-16,-23,-36,-32,
    -33,-28,-22,-43,-5,-32,-20,-41], [
    -74,-35,-18,-18,-11,15,4,-17,
    -12,17,14,17,17,38,23,11,
    10,17,23,15,20,45,44,13,
    -8,22,24,27,26,33,26,3,
    -18,-4,21,24,27,23,9,-11,
    -19,-3,11,21,23,16,7,-9,
    -27,-11,4,13,14,4,-5,-17,
    -53,-34,-21,-11,-28,-14,-24,-43]]

_MV = [0, 82, 337, 365, 477, 1025, 0]
_EV = [0, 94, 281, 297, 512, 936, 0]

BASE = [[0] * 64 for _ in range(15)]
for _k in range(1, 7):
    for _s in range(64):
        BASE[_k][_s] = P(_MV[_k] + _MG[_k][_s ^ 56], _EV[_k] + _EG[_k][_s ^ 56])
        BASE[_k + 8][_s] = -P(_MV[_k] + _MG[_k][_s], _EV[_k] + _EG[_k][_s])
PS = [list(x) for x in BASE]

# Packed counters: phase(7) wB(4) bB(4) wP(4) bP(4) wPieces(4) bPieces(4)
PHV = [0] * 15
for _c in (0, 1):
    _o = _c * 8
    _n = 1 << (23 + 4 * _c)
    PHV[_o + 1] = 1 << (15 + 4 * _c)
    PHV[_o + 2] = 1 + _n
    PHV[_o + 3] = 1 + _n + (1 << (7 + 4 * _c))
    PHV[_o + 4] = 2 + _n
    PHV[_o + 5] = 4 + _n
BP = [P(25, 45) * (((i & 15) > 1) - ((i >> 4) > 1)) for i in range(256)]

_rng = random.Random(20240607)
Z = [[_rng.getrandbits(62) for _ in range(64)] for _ in range(15)]
SIDEK = _rng.getrandbits(62)
EPK = [_rng.getrandbits(62) for _ in range(64)] + [0]  # index -1 -> 0
CK = [_rng.getrandbits(62) for _ in range(16)]
CM = [15] * 64
CM[0] = 13
CM[7] = 14
CM[4] = 12
CM[56] = 7
CM[63] = 11
CM[60] = 3


def _ray(s, df, dr):
    f, r = s & 7, s >> 3
    out = []
    while True:
        f += df
        r += dr
        if not (0 <= f < 8 and 0 <= r < 8):
            return tuple(out)
        out.append(r * 8 + f)


def _rays(s, dirs):
    return tuple(x for x in (_ray(s, a, c) for a, c in dirs) if x)


_D = ((1, 1), (1, -1), (-1, 1), (-1, -1))
_O = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIAG = [_rays(s, _D) for s in range(64)]
ORTH = [_rays(s, _O) for s in range(64)]
KI = [tuple(r[0] for r in _rays(s, _D + _O)) for s in range(64)]
_KD = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
KN = [tuple(r[0] for r in _rays(s, _KD)) for s in range(64)]
PATT = [[tuple(r[0] for r in _rays(s, ((-1, d), (1, d)))) for s in range(64)]
        for d in (1, -1)]
# Rays for kinds; steppers are expressed as one-square rays
RAYS = [None, None,
        [tuple((t,) for t in KN[s]) for s in range(64)],
        DIAG, ORTH,
        [DIAG[s] + ORTH[s] for s in range(64)],
        [tuple((t,) for t in KI[s]) for s in range(64)]]
ADJ = [[t in KI[s] for t in range(64)] for s in range(64)]
ALIGN = [[any(t in r for r in DIAG[s] + ORTH[s]) for t in range(64)]
         for s in range(64)]
CD = [max(3 - (s & 7), (s & 7) - 4) + max(3 - (s >> 3), (s >> 3) - 4)
      for s in range(64)]
MD = [[abs((s & 7) - (t & 7)) + abs((s >> 3) - (t >> 3)) for t in range(64)]
      for s in range(64)]
CH = [[max(abs((s & 7) - (t & 7)), abs((s >> 3) - (t >> 3))) for t in range(64)]
      for s in range(64)]

VAL = [0, 1, 3, 3, 5, 9, 0]
DV = [100, 100, 320, 330, 500, 1000, 0, 0, 0, 100, 320, 330, 500, 1000, 0]
CS = [[(10000 + VAL[q & 7] * 160 - (p & 7)) << 15 if (q & 7) < 7 else 0
       for q in range(15)] for p in range(15)]
BADCS = [[(-7500 + VAL[q & 7] * 16 - (p & 7)) << 15 if (q & 7) < 7 else 0
          for q in range(15)] for p in range(15)]
EPCS = (10000 + 160) << 15
PROMOQ = ((12000 << 15) | (5 << 12))
PROMON = ((-7000 * 32768) | (2 << 12))

PRIOR = [[0] * 4096, [0] * 4096]
for _f in range(64):
    for _t in range(64):
        _adv = (_t >> 3) - (_f >> 3)
        PRIOR[0][_f << 6 | _t] = (CD[_f] - CD[_t]) * 8 + _adv * 3
        PRIOR[1][_f << 6 | _t] = (CD[_f] - CD[_t]) * 8 - _adv * 3
HS = [[(PRIOR[c][m] * 32768) | m for m in range(4096)] for c in (0, 1)]

LMR = [[0] * 64 for _ in range(64)]
for _d in range(1, 64):
    for _n in range(1, 64):
        LMR[_d][_n] = int(0.75 + math.log(_d) * math.log(_n) / 2.25)

TT = {}
PC = {}
HIST = set()
K = [4, 60]
KILL1 = [0] * 130
KILL2 = [0] * 130
DEADLINE = 0.0


class Timeout(Exception):
    pass


def attacked(b, s, by):
    if ADJ[s][K[by]]:
        return True
    c = by << 3
    n = c | 2
    for t in KN[s]:
        if b[t] == n:
            return True
    n = c | 1
    for t in PATT[by ^ 1][s]:
        if b[t] == n:
            return True
    qn = c | 5
    n = c | 3
    for ray in DIAG[s]:
        for t in ray:
            q = b[t]
            if q:
                if q == n or q == qn:
                    return True
                break
    n = c | 4
    for ray in ORTH[s]:
        for t in ray:
            q = b[t]
            if q:
                if q == n or q == qn:
                    return True
                break
    return False


def gen_all(b, side, ep, cr, hs):
    out = []
    add = out.append
    opp = side ^ 1
    for f, p in enumerate(b):
        if not p or p >> 3 != side:
            continue
        k = p & 7
        base = f << 6
        if k == 1:
            if side:
                t = f - 8
                last = t < 8
                start = f >= 48
                t2 = f - 16
            else:
                t = f + 8
                last = t > 55
                start = f < 16
                t2 = f + 16
            if not b[t]:
                if last:
                    add(PROMOQ | base | t)
                    add(PROMON | base | t)
                else:
                    add(hs[base | t])
                    if start and not b[t2]:
                        add(hs[base | t2])
            for t in PATT[side][f]:
                q = b[t]
                if q:
                    if q >> 3 != side:
                        if last:
                            add((PROMOQ + (VAL[q & 7] << 19)) | base | t)
                            add(PROMON | base | t)
                        else:
                            add(CS[p][q] | base | t)
                elif t == ep:
                    add(EPCS | base | t)
        else:
            v = VAL[k]
            for ray in RAYS[k][f]:
                for t in ray:
                    q = b[t]
                    if q:
                        if q >> 3 != side:
                            if v > VAL[q & 7] and attacked(b, t, opp):
                                add(BADCS[p][q] | base | t)
                            else:
                                add(CS[p][q] | base | t)
                        break
                    add(hs[base | t])
    if cr:
        if side:
            a = 60
            cr >>= 2
        else:
            a = 4
        if cr & 3 and K[side] == a:
            ks = cr & 1 and not b[a + 1] and not b[a + 2]
            qs_ = cr & 2 and not b[a - 1] and not b[a - 2] and not b[a - 3]
            if (ks or qs_) and not attacked(b, a, opp):
                if ks and not attacked(b, a + 1, opp):
                    add(hs[a << 6 | (a + 2)])
                if qs_ and not attacked(b, a - 1, opp):
                    add(hs[a << 6 | (a - 2)])
    return out


def gen_caps(b, side, ep):
    """Good captures and queen promotions; None if the king can be taken."""
    out = []
    add = out.append
    opp = side ^ 1
    for f, p in enumerate(b):
        if not p or p >> 3 != side:
            continue
        k = p & 7
        if k == 1:
            if side:
                t = f - 8
                last = t < 8
            else:
                t = f + 8
                last = t > 55
            if last and not b[t]:
                add(PROMOQ | f << 6 | t)
            for t in PATT[side][f]:
                q = b[t]
                if q:
                    if q >> 3 != side:
                        if q & 7 == 6:
                            return None
                        if last:
                            add((PROMOQ + (VAL[q & 7] << 19)) | f << 6 | t)
                        else:
                            add(CS[p][q] | f << 6 | t)
                elif t == ep:
                    add(EPCS | f << 6 | t)
        else:
            for ray in RAYS[k][f]:
                for t in ray:
                    q = b[t]
                    if q:
                        if q >> 3 != side:
                            if q & 7 == 6:
                                return None
                            if VAL[k] <= VAL[q & 7] or not attacked(b, t, opp):
                                add(CS[p][q] | f << 6 | t)
                        break
    return out


def make(b, m, side, S, ph, key, pk, ep, cr):
    f = m >> 6 & 63
    t = m & 63
    p = b[f]
    q = b[t]
    zp = Z[p]
    ps = PS[p]
    key ^= SIDEK ^ zp[f] ^ EPK[ep]
    S -= ps[f]
    b[f] = 0
    if q:
        z = Z[q][t]
        S -= PS[q][t]
        key ^= z
        ph -= PHV[q]
        if q & 7 == 1:
            pk ^= z
    nep = -1
    k = p & 7
    if k == 1:
        pk ^= zp[f]
        if m > 4095:
            ph -= PHV[p]
            p = (m >> 12) | (p & 8)
            ph += PHV[p]
            b[t] = p
            S += PS[p][t]
            key ^= Z[p][t]
        else:
            b[t] = p
            z = zp[t]
            S += ps[t]
            key ^= z
            pk ^= z
            if t == ep:
                c = t ^ 8
                x = b[c]
                b[c] = 0
                z = Z[x][c]
                S -= PS[x][c]
                key ^= z
                pk ^= z
                ph -= PHV[x]
            elif t - f == 16 or f - t == 16:
                mid = (f + t) >> 1
                e = 1 if side else 9
                for x in PATT[side][mid]:
                    if b[x] == e:
                        nep = mid
                        key ^= EPK[mid]
                        break
    else:
        b[t] = p
        S += ps[t]
        key ^= zp[t]
        if k == 6:
            pk ^= zp[f] ^ zp[t]
            K[side] = t
            d = t - f
            if d == 2 or d == -2:
                if d == 2:
                    rf = t + 1
                    rt = t - 1
                else:
                    rf = t - 2
                    rt = t + 1
                r = b[rf]
                b[rf] = 0
                b[rt] = r
                S += PS[r][rt] - PS[r][rf]
                key ^= Z[r][rt] ^ Z[r][rf]
    if cr:
        n = cr & CM[f] & CM[t]
        if n != cr:
            key ^= CK[cr] ^ CK[n]
            cr = n
    return S, ph, key, pk, nep, cr


def unmake(b, m, side, p, q, ep):
    f = m >> 6 & 63
    t = m & 63
    b[f] = p
    b[t] = q
    k = p & 7
    if k == 1:
        if t == ep:
            b[t ^ 8] = 1 if side else 9
    elif k == 6:
        K[side] = f
        d = t - f
        if d == 2:
            b[t + 1] = b[t - 1]
            b[t - 1] = 0
        elif d == -2:
            b[t - 2] = b[t + 1]
            b[t + 1] = 0


PASS_MG = [0, 0, 3, 8, 18, 35, 55, 0]
PASS_EG = [0, 8, 12, 25, 45, 70, 90, 0]


def pawn_eval(b):
    wk, bk = K
    wc = [0] * 10
    bc = [0] * 10
    wmin = [8] * 10
    bmax = [-1] * 10
    wps = []
    bps = []
    for s in range(8, 56):
        p = b[s]
        if p == 1:
            i = (s & 7) + 1
            wps.append(s)
            wc[i] += 1
            if wmin[i] == 8:
                wmin[i] = s >> 3
        elif p == 9:
            i = (s & 7) + 1
            bps.append(s)
            bc[i] += 1
            bmax[i] = s >> 3
    mg = eg = 0
    for i in range(1, 9):
        n = wc[i]
        if n:
            if n > 1:
                mg -= 8 * (n - 1)
                eg -= 18 * (n - 1)
            if not wc[i - 1] and not wc[i + 1]:
                mg -= 10 * n
                eg -= 12 * n
        n = bc[i]
        if n:
            if n > 1:
                mg += 8 * (n - 1)
                eg += 18 * (n - 1)
            if not bc[i - 1] and not bc[i + 1]:
                mg += 10 * n
                eg += 12 * n
    for s in wps:
        i = (s & 7) + 1
        r = s >> 3
        sup = False
        for t in PATT[1][s]:
            if b[t] == 1:
                sup = True
        if sup:
            mg += 7
            eg += 6
        if bmax[i] <= r and bmax[i - 1] <= r and bmax[i + 1] <= r:
            mg += PASS_MG[r]
            eg += PASS_EG[r]
            if sup:
                eg += 3 * r
            if r > 2:
                eg += (r - 2) * (4 * CH[bk][s + 8] - 2 * CH[wk][s + 8])
    for s in bps:
        i = (s & 7) + 1
        r = s >> 3
        sup = False
        for t in PATT[0][s]:
            if b[t] == 9:
                sup = True
        if sup:
            mg -= 7
            eg -= 6
        if wmin[i] >= r and wmin[i - 1] >= r and wmin[i + 1] >= r:
            rr = 7 - r
            mg -= PASS_MG[rr]
            eg -= PASS_EG[rr]
            if sup:
                eg -= 3 * rr
            if rr > 2:
                eg -= (rr - 2) * (4 * CH[wk][s - 8] - 2 * CH[bk][s - 8])
    # king shelter
    i = (wk & 7) + 1
    r = wk >> 3
    for j in (i - 1, i, i + 1):
        if 1 <= j <= 8:
            if not wc[j]:
                mg -= 18 if bc[j] else 28
            elif wmin[j] - r > 2:
                mg -= 9
    i = (bk & 7) + 1
    r = bk >> 3
    for j in (i - 1, i, i + 1):
        if 1 <= j <= 8:
            if not bc[j]:
                mg += 18 if wc[j] else 28
            elif r - bmax[j] > 2:
                mg += 9
    return mg * 65536 + eg


def evaluate(b, side, S, ph, pk):
    x = PC.get(pk)
    if x is None:
        x = PC[pk] = pawn_eval(b)
    S += x + BP[(ph >> 7) & 255]
    eg = ((S + 32768) & 65535) - 32768
    mg = (S - eg) >> 16
    p = ph & 127
    if p >= 24:
        v = mg
    else:
        v = (mg * p + eg * (24 - p)) // 24
        if p <= 8:
            if v > 0:
                if v < 400:
                    if not (ph >> 15) & 15:
                        v //= 4
                elif not (ph >> 19) & 15:
                    v += CD[K[1]] * 10 + (14 - MD[K[0]][K[1]]) * 4
            else:
                if v > -400:
                    if not (ph >> 19) & 15:
                        v = -(-v // 4)
                elif not (ph >> 15) & 15:
                    v -= CD[K[0]] * 10 + (14 - MD[K[0]][K[1]]) * 4
    return 10 - v if side else v + 10


def qsearch(b, alpha, beta, ply, side, S, ph, key, pk, ep, cr):
    if perf_counter() > DEADLINE:
        raise Timeout
    e = TT.get(key)
    if e is not None:
        v = e[2]
        if -MATE_ZONE < v < MATE_ZONE:
            fl = e[1]
            if fl == 0 or (fl == 1 and v >= beta) or (fl == 2 and v <= alpha):
                return v
    best = stand = evaluate(b, side, S, ph, pk)
    if best >= beta or ply > 110:
        return best
    a0 = alpha
    if best > alpha:
        alpha = best
    moves = gen_caps(b, side, ep)
    if moves is None:
        return MATE - ply
    moves.sort(reverse=True)
    bm = 0
    for m in moves:
        m &= 32767
        q = b[m & 63]
        if m < 4096:
            v = stand + DV[q] + 130
            if v <= alpha:
                if v > best:
                    best = v
                continue
        p = b[m >> 6 & 63]
        s2, h2, k2, pk2, e2, c2 = make(b, m, side, S, ph, key, pk, ep, cr)
        v = -qsearch(b, -beta, -alpha, ply + 1, side ^ 1,
                     s2, h2, k2, pk2, e2, c2)
        unmake(b, m, side, p, q, ep)
        if v > best:
            best = v
            if v > alpha:
                alpha = v
                bm = m
                if v >= beta:
                    break
    if e is None and -MATE_ZONE < best < MATE_ZONE:
        TT[key] = (0, 1 if best >= beta else (0 if best > a0 else 2), best, bm)
    return best


def bump(hs, m, bonus):
    sc = hs[m] >> 15
    sc += bonus - sc * abs(bonus) // 6000
    hs[m] = (sc * 32768) | m


def search(b, d, alpha, beta, ply, side, S, ph, key, pk, ep, cr, hm, nullok):
    if hm >= 100 or key in HIST:
        return 0
    opp = side ^ 1
    chk = attacked(b, K[side], opp)
    if chk:
        d += 1
    if d <= 0:
        return qsearch(b, alpha, beta, ply, side, S, ph, key, pk, ep, cr)
    if perf_counter() > DEADLINE:
        raise Timeout
    if ply > 100:
        return evaluate(b, side, S, ph, pk)
    pv = beta - alpha > 1
    ttm = 0
    e = TT.get(key)
    if e is not None:
        ed, fl, v, ttm = e
        if ed >= d and not pv:
            if v > MATE_ZONE:
                v -= ply
            elif v < -MATE_ZONE:
                v += ply
            if fl == 0 or (fl == 1 and v >= beta) or (fl == 2 and v <= alpha):
                return v
    ev = 0
    prune = False
    if not chk and not pv:
        ev = evaluate(b, side, S, ph, pk)
        if -MATE_ZONE < alpha and beta < MATE_ZONE:
            if d <= 3 and ev - 85 * d >= beta:
                return ev
            if d <= 2 and ev + 260 * d < alpha:
                v = qsearch(b, alpha, beta, ply, side, S, ph, key, pk, ep, cr)
                if v <= alpha:
                    return v
            if (nullok and d >= 3 and ev >= beta
                    and (ph >> (23 + 4 * side)) & 15):
                v = -search(b, d - 3 - d // 4, -beta, 1 - beta, ply + 1, opp,
                            S, ph, key ^ SIDEK ^ EPK[ep], pk, -1, cr,
                            hm + 1, False)
                if v >= beta:
                    return v if v < MATE_ZONE else beta
            prune = d <= 3
    if not ttm and d >= 4:
        d -= 1
    futile = prune and ev + 90 + 110 * d <= alpha
    lmp = 3 + 2 * d * d
    hs = HS[side]
    best = -INF
    bm = 0
    n = 0
    a0 = alpha
    quiets = []
    align = ALIGN[K[side]]
    HIST.add(key)
    for stage in (0, 1):
        if stage == 0:
            if not ttm:
                continue
            lst = (ttm,)
        else:
            lst = gen_all(b, side, ep, cr, hs)
            k1 = KILL2[ply]
            if k1:
                x = hs[k1]
                if x in lst:
                    lst[lst.index(x)] = (8990 << 15) | k1
            k1 = KILL1[ply]
            if k1:
                x = hs[k1]
                if x in lst:
                    lst[lst.index(x)] = (9000 << 15) | k1
            lst.sort(reverse=True)
        for mm in lst:
            m = mm & 32767
            if stage and m == ttm:
                continue
            f = m >> 6 & 63
            p = b[f]
            q = b[m & 63]
            quiet = not q and m < 4096
            if quiet and prune and n and best > -MATE_ZONE:
                if futile or len(quiets) >= lmp:
                    continue
            s2, h2, k2, pk2, e2, c2 = make(b, m, side, S, ph, key, pk, ep, cr)
            pt = p & 7
            if chk or pt == 6 or align[f] or (pt == 1 and m & 63 == ep):
                if attacked(b, K[side], opp):
                    unmake(b, m, side, p, q, ep)
                    continue
            n += 1
            nhm = 0 if q or pt == 1 else hm + 1
            if n == 1:
                v = -search(b, d - 1, -beta, -alpha, ply + 1, opp,
                            s2, h2, k2, pk2, e2, c2, nhm, True)
            else:
                r = 0
                if d >= 3 and n > 3 and not chk and (quiet or mm < 0):
                    r = LMR[d if d < 63 else 63][n if n < 63 else 63]
                    if pv or mm > 294000000:  # PV node or killer move
                        r -= 1
                    if r > d - 2:
                        r = d - 2
                    if r < 0:
                        r = 0
                v = -search(b, d - 1 - r, -alpha - 1, -alpha, ply + 1, opp,
                            s2, h2, k2, pk2, e2, c2, nhm, True)
                if r and v > alpha:
                    v = -search(b, d - 1, -alpha - 1, -alpha, ply + 1, opp,
                                s2, h2, k2, pk2, e2, c2, nhm, True)
                if alpha < v < beta:
                    v = -search(b, d - 1, -beta, -alpha, ply + 1, opp,
                                s2, h2, k2, pk2, e2, c2, nhm, True)
            unmake(b, m, side, p, q, ep)
            if v > best:
                best = v
                if v > alpha:
                    alpha = v
                    bm = m
                    if v >= beta:
                        if quiet:
                            if KILL1[ply] != m:
                                KILL2[ply] = KILL1[ply]
                                KILL1[ply] = m
                            bonus = min(16 * d * d, 1500)
                            bump(hs, m, bonus)
                            for x in quiets:
                                bump(hs, x, -bonus)
                        break
            if quiet:
                quiets.append(m)
        else:
            continue
        break
    HIST.discard(key)
    if not n:
        return ply - MATE if chk else 0
    v = best
    if v > MATE_ZONE:
        v += ply
    elif v < -MATE_ZONE:
        v -= ply
    TT[key] = (d, 1 if best >= beta else (0 if best > a0 else 2), v, bm or ttm)
    return best


def load(board):
    """Return (squares, key, ep, castling) of a python-chess board."""
    b = [0] * 64
    key = 0
    for s, pc in board.piece_map().items():
        p = pc.piece_type if pc.color else pc.piece_type | 8
        b[s] = p
        key ^= Z[p][s]
    side = 0 if board.turn else 1
    if side:
        key ^= SIDEK
    cr = 0
    if board.castling_rights:
        if board.has_kingside_castling_rights(chess.WHITE):
            cr |= 1
        if board.has_queenside_castling_rights(chess.WHITE):
            cr |= 2
        if board.has_kingside_castling_rights(chess.BLACK):
            cr |= 4
        if board.has_queenside_castling_rights(chess.BLACK):
            cr |= 8
    key ^= CK[cr]
    ep = -1
    if board.ep_square is not None:
        own = 9 if side else 1
        for x in PATT[side ^ 1][board.ep_square]:
            if b[x] == own:
                ep = board.ep_square
                key ^= EPK[ep]
                break
    return b, key, ep, cr


def tune_tables(b):
    """Adapt piece-square tables to the root pawn structure and kings."""
    wf = [0] * 8
    bf = [0] * 8
    wcol = [0, 0]
    bcol = [0, 0]
    for s in range(64):
        c = ((s >> 3) + s) & 1
        if b[s] == 1:
            wf[s & 7] += 1
            wcol[c] += 1
        elif b[s] == 9:
            bf[s & 7] += 1
            bcol[c] += 1
    wd = CH[K[0]]
    bd = CH[K[1]]
    for s in range(64):
        f = s & 7
        c = ((s >> 3) + s) & 1
        w = 0 if wf[f] else (P(24, 10) if bf[f] else P(40, 14))
        x = 0 if bf[f] else (P(24, 10) if wf[f] else P(40, 14))
        PS[4][s] = BASE[4][s] + w + P(2 * (4 - bd[s]), 0)
        PS[12][s] = BASE[12][s] - x - P(2 * (4 - wd[s]), 0)
        PS[2][s] = BASE[2][s] + P(3 * (4 - bd[s]), 0)
        PS[10][s] = BASE[10][s] - P(3 * (4 - wd[s]), 0)
        PS[5][s] = BASE[5][s] + P(4 * (4 - bd[s]), 0)
        PS[13][s] = BASE[13][s] - P(4 * (4 - wd[s]), 0)
        PS[3][s] = BASE[3][s] + P(3, 5) * (3 - wcol[c])
        PS[11][s] = BASE[11][s] - P(3, 5) * (3 - bcol[c])


def think(board, legal, result):
    side = 0 if board.turn else 1
    opp = side ^ 1
    b, key, ep, cr = load(board)
    K[0] = b.index(6)
    K[1] = b.index(14)
    hm = board.halfmove_clock

    if len(TT) > 200000:
        TT.clear()
    if len(PC) > 40000:
        PC.clear()
    for c in (0, 1):
        pr = PRIOR[c]
        HS[c][:] = [(((x >> 15) // 2 + pr[m]) * 32768) | m
                    for m, x in enumerate(HS[c])]
    for i in range(130):
        KILL1[i] = KILL2[i] = 0

    HIST.clear()
    HIST.add(key)
    left = hm
    while left > 0 and board.move_stack:
        board.pop()
        HIST.add(load(board)[1])
        left -= 1

    tune_tables(b)
    S = ph = pk = 0
    for s in range(64):
        p = b[s]
        if p:
            S += PS[p][s]
            ph += PHV[p]
            if p & 7 == 1 or p & 7 == 6:
                pk ^= Z[p][s]

    e = TT.get(key)
    ttm = e[3] if e else 0
    hs = HS[side]
    scored = []
    back = {}
    for mv in legal:
        m = mv.from_square << 6 | mv.to_square
        q = b[mv.to_square]
        p = b[mv.from_square]
        if mv.promotion:
            m |= mv.promotion << 12
            sc = 12000 if mv.promotion == 5 else -7000
        elif q:
            if VAL[p & 7] > VAL[q & 7] and attacked(b, mv.to_square, opp):
                sc = -7000
            else:
                sc = CS[p][q] >> 15
        else:
            sc = hs[m] >> 15
        if m == ttm:
            sc = 30000
        back[m] = mv
        scored.append((sc, m))
    scored.sort(reverse=True)
    order = [m for _, m in scored]
    result[0] = back[order[0]]

    chk = attacked(b, K[side], opp)
    for depth in range(1, 60):
        alpha = -INF
        best = order[0]
        for i, m in enumerate(order):
            p = b[m >> 6 & 63]
            q = b[m & 63]
            s2, h2, k2, pk2, e2, c2 = make(b, m, side, S, ph, key, pk, ep, cr)
            nhm = 0 if q or p & 7 == 1 else hm + 1
            if i == 0:
                v = -search(b, depth - 1, -INF, INF, 1, opp,
                            s2, h2, k2, pk2, e2, c2, nhm, True)
            else:
                r = 0
                if depth >= 3 and i > 4 and not q and m < 4096 and not chk:
                    r = 1 if i < 16 or depth < 5 else 2
                v = -search(b, depth - 1 - r, -alpha - 1, -alpha, 1, opp,
                            s2, h2, k2, pk2, e2, c2, nhm, True)
                if r and v > alpha:
                    v = -search(b, depth - 1, -alpha - 1, -alpha, 1, opp,
                                s2, h2, k2, pk2, e2, c2, nhm, True)
                if v > alpha:
                    v = -search(b, depth - 1, -INF, -alpha, 1, opp,
                                s2, h2, k2, pk2, e2, c2, nhm, True)
            unmake(b, m, side, p, q, ep)
            if v > alpha:
                alpha = v
                best = m
                result[0] = back[m]
        order.remove(best)
        order.insert(0, best)
        TT[key] = (depth, 0, alpha, best)
        if alpha > MATE_ZONE and depth >= MATE - alpha:
            break
        if alpha < -MATE_ZONE and depth >= MATE + alpha + 2:
            break


def choose(board, seconds):
    global DEADLINE
    start = perf_counter()
    DEADLINE = start + min(0.75 * seconds, seconds - 0.04)
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    result = [legal[0]]
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        think(board, legal, result)
    except Timeout:
        pass
    except Exception:
        pass
    finally:
        if was_enabled:
            gc.enable()
    return result[0]