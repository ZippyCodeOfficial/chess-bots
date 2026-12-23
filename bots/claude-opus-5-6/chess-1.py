import gc
import math
import random
from time import perf_counter

import chess

gc.disable()  # avoid collector pauses while the clock is running

INF = 30000
MATE = 29000
MB = 28000  # scores beyond this are mates

try:
    pop = int.bit_count
except AttributeError:
    def pop(x):
        return bin(x).count("1")

BB = [1 << i for i in range(64)]
DM, DA = chess.BB_DIAG_MASKS, chess.BB_DIAG_ATTACKS
FM, FA = chess.BB_FILE_MASKS, chess.BB_FILE_ATTACKS
RM, RA = chess.BB_RANK_MASKS, chess.BB_RANK_ATTACKS
KN = list(chess.BB_KNIGHT_ATTACKS)
KA = list(chess.BB_KING_ATTACKS)
FILE_A = 0x0101010101010101
FULL = (1 << 64) - 1
NFA = FULL ^ FILE_A
NFH = FULL ^ (FILE_A << 7)
RANK2 = 0xFF00
RANK3 = 0xFF0000
RANK6 = 0xFF0000000000
RANK7 = 0xFF000000000000

PA = [[0] * 64, [0] * 64]
for _q in range(64):
    _b = BB[_q]
    PA[0][_q] = (((_b & NFA) << 7) | ((_b & NFH) << 9)) & FULL
    PA[1][_q] = ((_b & NFA) >> 9) | ((_b & NFH) >> 7)
QL = [DA[q][0] | FA[q][0] | RA[q][0] for q in range(64)]
KZ = [KA[q] | BB[q] for q in range(64)]
DIST = [[max(abs((a & 7) - (b & 7)), abs((a >> 3) - (b >> 3)))
         for b in range(64)] for a in range(64)]
CD = [int(abs((q & 7) - 3.5) + abs((q >> 3) - 3.5)) - 1 for q in range(64)]
FILES = [FILE_A << i for i in range(8)]
ADJ = [(FILES[i - 1] if i else 0) | (FILES[i + 1] if i < 7 else 0) for i in range(8)]
FWD = [[0] * 64, [0] * 64]
PASS = [[0] * 64, [0] * 64]
SH = [[0] * 64, [0] * 64]
for _q in range(64):
    for _t in range(64):
        _df = abs((_q & 7) - (_t & 7))
        _dr = (_t >> 3) - (_q >> 3)
        for _s, _d in ((0, _dr), (1, -_dr)):
            if _d > 0 and _df <= 1:
                PASS[_s][_q] |= BB[_t]
                if _df == 0:
                    FWD[_s][_q] |= BB[_t]
                if _d <= 2:
                    SH[_s][_q] |= BB[_t]

_MG = [
 [0,0,0,0,0,0,0,0, 98,134,61,95,68,126,34,-11, -6,7,26,31,65,56,25,-20,
  -14,13,6,21,23,12,17,-23, -27,-2,-5,12,17,6,10,-25, -26,-4,-4,-10,3,3,33,-12,
  -35,-1,-20,-23,-15,24,38,-22, 0,0,0,0,0,0,0,0],
 [-167,-89,-34,-49,61,-97,-15,-107, -73,-41,72,36,23,62,7,-17,
  -47,60,37,65,84,129,73,44, -9,17,19,53,37,69,18,22, -13,4,16,13,28,19,21,-8,
  -23,-9,12,10,19,17,25,-16, -29,-53,-12,-3,-1,18,-14,-19,
  -105,-21,-58,-33,-17,-28,-19,-23],
 [-29,4,-82,-37,-25,-42,7,-8, -26,16,-18,-13,30,59,18,-47,
  -16,37,43,40,35,50,37,-2, -4,5,19,50,37,37,7,-2, -6,13,13,26,34,12,10,4,
  0,15,15,15,14,27,18,10, 4,15,16,0,7,21,33,1, -33,-3,-14,-21,-13,-12,-39,-21],
 [32,42,32,51,63,9,31,43, 27,32,58,62,80,67,26,44, -5,19,26,36,17,45,61,16,
  -24,-11,7,26,24,35,-8,-20, -36,-26,-12,-1,9,-7,6,-23,
  -45,-25,-16,-17,3,0,-5,-33, -44,-16,-20,-9,-1,11,-6,-71,
  -19,-13,1,17,16,7,-37,-26],
 [-28,0,29,12,59,44,43,45, -24,-39,-5,1,-16,57,28,54, -13,-17,7,8,29,56,47,57,
  -27,-27,-16,-16,-1,17,-2,1, -9,-26,-9,-10,-2,-4,3,-3, -14,2,-11,-2,-5,2,14,5,
  -35,-8,11,2,8,15,-3,1, -1,-18,-9,10,-15,-25,-31,-50],
 [-65,23,16,-15,-56,-34,2,13, 29,-1,-20,-7,-8,-4,-38,-29,
  -9,24,2,-16,-20,6,22,-22, -17,-20,-12,-27,-30,-25,-14,-36,
  -49,-1,-27,-39,-46,-44,-33,-51, -14,-14,-22,-46,-44,-30,-15,-27,
  1,7,-8,-64,-43,-16,9,8, -15,36,12,-54,8,-28,24,14],
]
_EG = [
 [0,0,0,0,0,0,0,0, 178,173,158,134,147,132,165,187, 94,100,85,67,56,53,82,84,
  32,24,13,5,-2,4,17,17, 13,9,-3,-7,-7,-8,3,-1, 4,7,-6,1,0,-5,-1,-8,
  13,8,8,10,13,0,2,-7, 0,0,0,0,0,0,0,0],
 [-58,-38,-13,-28,-31,-27,-63,-99, -25,-8,-25,-2,-9,-25,-24,-52,
  -24,-20,10,9,-1,-9,-19,-41, -17,3,22,22,22,11,8,-18, -18,-6,16,25,16,17,4,-18,
  -23,-3,-1,15,10,-3,-20,-22, -42,-20,-10,-5,-2,-20,-23,-44,
  -29,-51,-23,-15,-22,-18,-50,-64],
 [-14,-21,-11,-8,-7,-9,-17,-24, -8,-4,7,-12,-3,-13,-4,-14, 2,-8,0,-1,-2,6,0,4,
  -3,9,12,9,14,10,3,2, -6,3,13,19,7,10,-3,-9, -12,-3,8,10,13,3,-7,-15,
  -14,-18,-7,-1,4,-9,-15,-27, -23,-9,-23,-5,-9,-16,-5,-17],
 [13,10,18,15,12,12,8,5, 11,13,13,11,-3,3,8,3, 7,7,7,5,4,-3,-5,-3,
  4,3,13,1,2,1,-1,2, 3,5,8,4,-5,-6,-8,-11, -4,0,-5,-1,-7,-12,-8,-16,
  -6,-6,0,2,-9,-9,-11,-3, -9,2,3,-1,-5,-13,4,-20],
 [-9,22,22,27,27,19,10,20, -17,20,32,41,58,25,30,0, -20,6,9,49,47,35,19,9,
  3,22,24,45,57,40,57,36, -18,28,19,47,31,34,39,23, -16,-27,15,6,9,17,10,5,
  -22,-23,-30,-16,-16,-23,-36,-32, -33,-28,-22,-43,-5,-32,-20,-41],
 [-74,-35,-18,-18,-11,15,4,-17, -12,17,14,17,17,38,23,11,
  10,17,23,15,20,45,44,13, -8,22,24,27,26,33,26,3, -18,-4,21,24,27,23,9,-11,
  -19,-3,11,21,23,16,7,-9, -27,-11,4,13,14,4,-5,-17,
  -53,-34,-21,-11,-28,-14,-24,-43],
]
_VM = (82, 337, 365, 477, 1025, 0)
_VE = (94, 281, 297, 512, 936, 0)
_PH = (0, 1, 1, 2, 4, 0)
S2 = 1 << 20
S4 = 1 << 40
H2 = 1 << 19
H4 = 1 << 39

# packed: mg + eg<<20 + phase<<40 (mg/eg from white's point of view)
PST = []
OT = []  # small quiet move ordering table
for _p in range(12):
    _k = _p % 6
    _row, _o = [], []
    for _q in range(64):
        _i = _q ^ 56 if _p < 6 else _q
        _x = (_VM[_k] + _MG[_k][_i]) + (_VE[_k] + _EG[_k][_i]) * S2
        if _p >= 6:
            _x = -_x
        _row.append(_x + _PH[_k] * S4)
        _o.append(_MG[_k][_i])
    PST.append(_row)
    OT.append(_o)

VT = [100, 320, 330, 500, 950, 20000] * 2 + [0]

_rng = random.Random(20240607)
Z = [[_rng.getrandbits(62) for _ in range(64)] for _ in range(12)]
ZEP = [0] + [_rng.getrandbits(62) for _ in range(63)]
ZC = [_rng.getrandbits(62) for _ in range(16)]
ZS = _rng.getrandbits(62)

CM = [15] * 64
CM[0] = 13
CM[7] = 14
CM[4] = 12
CM[56] = 7
CM[63] = 11
CM[60] = 3

LMR = [[0] * 256 for _ in range(100)]
for _d in range(1, 100):
    for _n in range(1, 256):
        LMR[_d][_n] = int(0.6 + math.log(_d) * math.log(_n) / 2.0)
LMP = (0, 5, 9, 15)

# ---- global state ----
B = [0] * 12
O = [0, 0]
pc = [12] * 64
TT = {}
EC = {}
PC = {}
HI = [[0] * 64 for _ in range(12)]
K1 = [0] * 130
K2 = [0] * 130
seen = set()
nodes = 0
deadline = 0.0
root_best = 0


class Timeout(Exception):
    pass


def attacked(q, s):
    """Is square q attacked by side s?"""
    o = O[0] | O[1]
    b = s * 6
    qu = B[b + 4]
    return (KN[q] & B[b + 1]
            or PA[s ^ 1][q] & B[b]
            or DA[q][DM[q] & o] & (B[b + 2] | qu)
            or (FA[q][FM[q] & o] | RA[q][RM[q] & o]) & (B[b + 3] | qu)
            or KA[q] & B[b + 5])


def see(f, t, s):
    occ = (O[0] | O[1]) ^ BB[f]
    gain = [VT[pc[t]]]
    cur = VT[pc[f]]
    side = s ^ 1
    qq = B[4] | B[10]
    dg = B[2] | B[8] | qq
    ort = B[3] | B[9] | qq
    fm, rm, dm = FM[t], RM[t], DM[t]
    fa, ra, da = FA[t], RA[t], DA[t]
    att = ((KN[t] & (B[1] | B[7])) | (KA[t] & (B[5] | B[11]))
           | (PA[1][t] & B[0]) | (PA[0][t] & B[6])
           | (da[dm & occ] & dg) | ((fa[fm & occ] | ra[rm & occ]) & ort)) & occ
    while True:
        own = att & O[side]
        if not own:
            break
        i = side * 6
        x = B[i] & own
        while not x:
            i += 1
            x = B[i] & own
        if (i == 5 or i == 11) and att & O[side ^ 1]:
            break
        gain.append(cur - gain[-1])
        cur = VT[i]
        occ ^= x & -x
        att = (att | (da[dm & occ] & dg)
               | ((fa[fm & occ] | ra[rm & occ]) & ort)) & occ
        side ^= 1
    while len(gain) > 1:
        x = gain.pop()
        if x > -gain[-1]:
            gain[-1] = -x
    return gain[0]


PMG = (0, 0, 0, 5, 12, 22, 35, 0)
PEG = (0, 2, 6, 12, 22, 35, 50, 0)


def pawn_eval(wp, bp):
    wa = ((wp & NFA) << 7) | ((wp & NFH) << 9)
    ba = ((bp & NFA) >> 9) | ((bp & NFH) >> 7)
    mg = eg = 0
    passers = []
    for s, own, opp, oa, sg in ((0, wp, bp, wa, 1), (1, bp, wp, ba, -1)):
        x = own
        m = g = 0
        while x:
            f = x.bit_length() - 1
            x ^= BB[f]
            if not ADJ[f & 7] & own:
                m -= 10
                g -= 12
            if FWD[s][f] & own:
                m -= 8
                g -= 18
            elif not PASS[s][f] & opp:
                r = (f >> 3) if s == 0 else 7 - (f >> 3)
                m += PMG[r]
                g += PEG[r]
                stop = f + 8 if s == 0 else f - 8
                promo = (f & 7) + (56 if s == 0 else 0)
                passers.append((s, r, stop, promo))
            if BB[f] & oa:
                m += 6
                g += 5
        mg += sg * m
        eg += sg * g
    res = (mg, eg, wa, ba, passers)
    PC[(wp, bp)] = res
    return res


def evaluate(s, key, v):
    ph = (v + H4) >> 40
    v -= ph << 40
    eg = (v + H2) >> 20
    mg = v - (eg << 20)
    wp = B[0]
    bp = B[6]
    pe = PC.get((wp, bp))
    if pe is None:
        pe = pawn_eval(wp, bp)
    pm, pg, wa, ba, passers = pe
    mg += pm
    eg += pg
    occ = O[0] | O[1]
    wk = B[5].bit_length() - 1
    bk = B[11].bit_length() - 1
    mg += 9 * (pop(wp & SH[0][wk]) - pop(bp & SH[1][bk]))
    for b, area, kz, own, opp in ((0, ~(wp | ba), KZ[bk], wp, bp),
                                  (6, ~(bp | wa), KZ[wk], bp, wp)):
        m = g = ku = kn = 0
        x = B[b + 1]
        while x:
            f = x.bit_length() - 1
            x ^= BB[f]
            a = KN[f] & area
            n = 4 * pop(a) - 16
            m += n
            g += n
            a &= kz
            if a:
                kn += 1
                ku += 8 * pop(a)
        x = B[b + 2]
        if x & (x - 1):
            m += 25
            g += 45
        while x:
            f = x.bit_length() - 1
            x ^= BB[f]
            a = DA[f][DM[f] & occ] & area
            n = 4 * pop(a) - 24
            m += n
            g += n
            a &= kz
            if a:
                kn += 1
                ku += 8 * pop(a)
        x = B[b + 3]
        while x:
            f = x.bit_length() - 1
            x ^= BB[f]
            a = (FA[f][FM[f] & occ] | RA[f][RM[f] & occ]) & area
            n = pop(a) - 7
            m += 2 * n
            g += 4 * n
            fl = FILES[f & 7]
            if not fl & own:
                if fl & opp:
                    m += 11
                    g += 6
                else:
                    m += 25
                    g += 10
            a &= kz
            if a:
                kn += 1
                ku += 10 * pop(a)
        x = B[b + 4]
        while x:
            f = x.bit_length() - 1
            x ^= BB[f]
            a = (FA[f][FM[f] & occ] | RA[f][RM[f] & occ] | DA[f][DM[f] & occ]) & area
            n = pop(a) - 13
            m += n
            g += 3 * n
            a &= kz
            if a:
                kn += 1
                ku += 12 * pop(a)
        if kn > 1:
            m += ku * kn // 3
        if b:
            mg -= m
            eg -= g
        else:
            mg += m
            eg += g
    for ps, r, stop, promo in passers:
        if r >= 3:
            w = r - 2
            if ps:
                ok, ek = bk, wk
            else:
                ok, ek = wk, bk
            n = w * (5 * DIST[ek][stop] - 2 * DIST[ok][stop])
            if occ & BB[stop]:
                n -= 7 * w
        else:
            n = 0
            ek = wk if ps else bk
        if ph == 0 and DIST[ek][promo] > min(5, 7 - r) + (1 if s != ps else 0):
            n += 350
        if ps:
            eg -= n
        else:
            eg += n
    if ph > 24:
        ph = 24
    sc = (mg * ph + eg * (24 - ph)) // 24
    if ph <= 8:
        wph = pop(B[1] | B[2]) + 2 * pop(B[3]) + 4 * pop(B[4])
        bph = pop(B[7] | B[8]) + 2 * pop(B[9]) + 4 * pop(B[10])
        if sc > 0:
            sp, lp, sph, lph, lk, sg = wp, bp, wph, bph, bk, 1
        else:
            sp, lp, sph, lph, lk, sg = bp, wp, bph, wph, wk, -1
        if not sp and sph - lph <= 1:
            sc = sc // 8 if sc > 0 else -(-sc // 8)
        elif not lp and lph <= 1 and sph - lph >= 2:
            sc += sg * (12 * CD[lk] + 8 * (7 - DIST[wk][bk]))
        elif ph == 2 and B[2] and B[8]:
            a = B[2].bit_length() - 1
            n = B[8].bit_length() - 1
            if ((a ^ (a >> 3)) ^ (n ^ (n >> 3))) & 1:
                sc = sc * 5 // 8
    if s:
        sc = -sc
    sc += 10
    EC[key] = sc
    return sc


def qs(alpha, beta, s, key, v):
    global nodes
    nodes += 1
    if not nodes & 63 and perf_counter() > deadline:
        raise Timeout
    e = EC.get(key)
    if e is None:
        ph = (v + H4) >> 40
        if ph > 8:
            w = v - (ph << 40)
            eg = (w + H2) >> 20
            mg = w - (eg << 20)
            if ph > 24:
                ph = 24
            e = (mg * ph + eg * (24 - ph)) // 24
            if s:
                e = -e
            if e - 250 >= beta:
                return e - 250
            if e + 250 <= alpha:
                e += 250
            else:
                e = evaluate(s, key, v)
        else:
            e = evaluate(s, key, v)
    if e >= beta:
        return e
    best = e
    th = alpha - e - 150
    if e > alpha:
        alpha = e
    o = s ^ 1
    ob = o * 6
    b = s * 6
    own = O[s]
    opp = O[o]
    occ = own | opp
    tgt = opp
    if th >= 100:
        tgt ^= B[ob]
        if th >= 330:
            tgt ^= B[ob + 1] | B[ob + 2]
            if th >= 500:
                tgt ^= B[ob + 3]
                if th >= 950:
                    tgt ^= B[ob + 4]
    L = []
    P = B[b]
    if s:
        pr = P & RANK2
        pt = opp if pr else tgt
        a1 = ((P & NFA) >> 9) & pt
        a2 = ((P & NFH) >> 7) & pt
        d1, d2 = 9, 7
        pr = (pr >> 8) & ~occ
        d3 = 8
    else:
        pr = P & RANK7
        pt = opp if pr else tgt
        a1 = ((P & NFA) << 7) & pt
        a2 = ((P & NFH) << 9) & pt
        d1, d2 = -7, -9
        pr = (pr << 8) & ~occ
        d3 = -8
    while a1:
        t = a1.bit_length() - 1
        a1 ^= BB[t]
        c = pc[t] - ob
        if t > 55 or t < 8:
            if c < 4:
                c = 4
            L.append(c << 18 | 5 << 15 | 16384 | t << 6 | (t + d1))
        else:
            L.append(c << 18 | 5 << 15 | t << 6 | (t + d1))
    while a2:
        t = a2.bit_length() - 1
        a2 ^= BB[t]
        c = pc[t] - ob
        if t > 55 or t < 8:
            if c < 4:
                c = 4
            L.append(c << 18 | 5 << 15 | 16384 | t << 6 | (t + d2))
        else:
            L.append(c << 18 | 5 << 15 | t << 6 | (t + d2))
    while pr:
        t = pr.bit_length() - 1
        pr ^= BB[t]
        L.append(4 << 18 | 16384 | t << 6 | (t + d3))
    x = own ^ P
    while x:
        f = x.bit_length() - 1
        x ^= BB[f]
        if not (QL[f] | KN[f]) & tgt:
            continue
        k = pc[f] - b
        if k == 1:
            a = KN[f] & tgt
        elif k == 2:
            a = DA[f][DM[f] & occ] & tgt
        elif k == 3:
            a = (FA[f][FM[f] & occ] | RA[f][RM[f] & occ]) & tgt
        elif k == 4:
            a = (FA[f][FM[f] & occ] | RA[f][RM[f] & occ] | DA[f][DM[f] & occ]) & tgt
        else:
            a = KA[f] & tgt
        while a:
            t = a.bit_length() - 1
            a ^= BB[t]
            L.append((pc[t] - ob) << 18 | (5 - k) << 15 | t << 6 | f)
    if not L:
        return best
    L.sort(reverse=True)
    if L[0] >> 18 == 5:
        return 20000  # king capture: the previous move was illegal
    key ^= ZS
    for y in L:
        f = y & 63
        t = (y >> 6) & 63
        p = pc[f]
        c = pc[t]
        promo = y & 16384
        if not promo and VT[p] > VT[c] and see(f, t, s) < 0:
            continue
        bt = BB[t]
        ft = BB[f] | bt
        nk = key ^ Z[p][f]
        nv = v - PST[p][f]
        if promo:
            n = b + 4
            B[p] ^= BB[f]
            B[n] ^= bt
        else:
            n = p
            B[p] ^= ft
        nk ^= Z[n][t]
        nv += PST[n][t]
        O[s] ^= ft
        pc[f] = 12
        pc[t] = n
        if c != 12:
            B[c] ^= bt
            O[o] ^= bt
            nk ^= Z[c][t]
            nv -= PST[c][t]
        sc = -qs(-beta, -alpha, o, nk, nv)
        if promo:
            B[p] ^= BB[f]
            B[n] ^= bt
        else:
            B[p] ^= ft
        O[s] ^= ft
        pc[f] = p
        pc[t] = c
        if c != 12:
            B[c] ^= bt
            O[o] ^= bt
        if sc > best:
            best = sc
            if sc > alpha:
                alpha = sc
                if sc >= beta:
                    break
    return best


def gen(s, cr, ep, chk, k1, k2):
    """Pseudo-legal moves, each with its ordering score above bit 15, sorted."""
    o = s ^ 1
    b = s * 6
    ob = o * 6
    own = O[s]
    opp = O[o]
    occ = own | opp
    emp = ~occ
    L = []
    add = L.append
    P = B[b]
    pt = opp | BB[ep] if ep else opp
    if s:
        a1 = ((P & NFA) >> 9) & pt
        a2 = ((P & NFH) >> 7) & pt
        d1, d2, d3 = 9, 7, 8
        one = (P >> 8) & emp
        two = ((one & RANK6) >> 8) & emp
    else:
        a1 = ((P & NFA) << 7) & pt
        a2 = ((P & NFH) << 9) & pt
        d1, d2, d3 = -7, -9, -8
        one = (P << 8) & emp
        two = ((one & RANK3) << 8) & emp
    for a, d in ((a1, d1), (a2, d2)):
        while a:
            t = a.bit_length() - 1
            a ^= BB[t]
            c = pc[t]
            c = 0 if c == 12 else c - ob
            m = t << 6 | (t + d)
            if t > 55 or t < 8:
                add((262144 + 48 + c) << 15 | 16384 | m)
                add(100 << 15 | 4096 | m)
            else:
                add((262144 + c * 8 + 5) << 15 | m)
    h = HI[b]
    ot = OT[b]
    while one:
        t = one.bit_length() - 1
        one ^= BB[t]
        m = t << 6 | (t + d3)
        if t > 55 or t < 8:
            add((262144 + 40) << 15 | 16384 | m)
            add(100 << 15 | 4096 | m)
        elif m == k1:
            add(131073 << 15 | m)
        elif m == k2:
            add(131072 << 15 | m)
        else:
            add((40000 + h[t] + ot[t] - ot[t + d3]) << 15 | m)
    d3 += d3
    while two:
        t = two.bit_length() - 1
        two ^= BB[t]
        m = t << 6 | (t + d3)
        if m == k1:
            add(131073 << 15 | m)
        elif m == k2:
            add(131072 << 15 | m)
        else:
            add((40000 + h[t] + ot[t] - ot[t + d3]) << 15 | m)
    x = own ^ P
    while x:
        f = x.bit_length() - 1
        x ^= BB[f]
        p = pc[f]
        k = p - b
        if k == 1:
            a = KN[f]
        elif k == 2:
            a = DA[f][DM[f] & occ]
        elif k == 3:
            a = FA[f][FM[f] & occ] | RA[f][RM[f] & occ]
        elif k == 4:
            a = FA[f][FM[f] & occ] | RA[f][RM[f] & occ] | DA[f][DM[f] & occ]
        else:
            a = KA[f]
        c = a & opp
        while c:
            t = c.bit_length() - 1
            c ^= BB[t]
            q = pc[t]
            if VT[q] >= VT[p] or see(f, t, s) >= 0:
                add((262144 + (q - ob) * 8 + 5 - k) << 15 | t << 6 | f)
            else:
                add((200 + (q - ob) * 8 + 5 - k) << 15 | t << 6 | f)
        a &= emp
        h = HI[p]
        ot = OT[p]
        z = 40000 - ot[f]
        while a:
            t = a.bit_length() - 1
            a ^= BB[t]
            m = t << 6 | f
            if m == k1:
                add(131073 << 15 | m)
            elif m == k2:
                add(131072 << 15 | m)
            else:
                add((z + h[t] + ot[t]) << 15 | m)
    if cr and not chk:
        if s:
            if cr & 4 and not occ & 0x6000000000000000 and not attacked(61, 0):
                add(45000 << 15 | 62 << 6 | 60)
            if cr & 8 and not occ & 0x0E00000000000000 and not attacked(59, 0):
                add(45000 << 15 | 58 << 6 | 60)
        else:
            if cr & 1 and not occ & 0x60 and not attacked(5, 1):
                add(45000 << 15 | 6 << 6 | 4)
            if cr & 2 and not occ & 0x0E and not attacked(3, 1):
                add(45000 << 15 | 2 << 6 | 4)
    L.sort(reverse=True)
    return L


def make(m, s, cr, ep, key, v):
    f = m & 63
    t = (m >> 6) & 63
    p = pc[f]
    c = pc[t]
    bt = BB[t]
    ft = BB[f] | bt
    zp = Z[p]
    sp = PST[p]
    key ^= zp[f] ^ zp[t] ^ ZS ^ ZEP[ep]
    v += sp[t] - sp[f]
    B[p] ^= ft
    O[s] ^= ft
    pc[f] = 12
    pc[t] = p
    if c != 12:
        B[c] ^= bt
        O[s ^ 1] ^= bt
        key ^= Z[c][t]
        v -= PST[c][t]
    nep = 0
    k = p - s * 6
    if k == 0:
        pr = m >> 12
        if pr:
            q = p + pr
            B[p] ^= bt
            B[q] ^= bt
            pc[t] = q
            key ^= zp[t] ^ Z[q][t]
            v += PST[q][t] - sp[t]
        elif ep and t == ep:
            cs = t + 8 if s else t - 8
            q = 6 - p
            B[q] ^= BB[cs]
            O[s ^ 1] ^= BB[cs]
            pc[cs] = 12
            key ^= Z[q][cs]
            v -= PST[q][cs]
        elif t - f == 16 or f - t == 16:
            mid = (f + t) >> 1
            if PA[s][mid] & B[6 - p]:
                nep = mid
                key ^= ZEP[mid]
    elif k == 5 and (t - f == 2 or f - t == 2):
        if t > f:
            rf, rt = t + 1, t - 1
        else:
            rf, rt = t - 2, t + 1
        r = p - 2
        x = BB[rf] | BB[rt]
        B[r] ^= x
        O[s] ^= x
        pc[rf] = 12
        pc[rt] = r
        key ^= Z[r][rf] ^ Z[r][rt]
        v += PST[r][rt] - PST[r][rf]
    if cr:
        n = cr & CM[f] & CM[t]
        if n != cr:
            key ^= ZC[cr] ^ ZC[n]
            cr = n
    return p, c, cr, nep, key, v


def unmake(m, s, p, c):
    f = m & 63
    t = (m >> 6) & 63
    bt = BB[t]
    ft = BB[f] | bt
    pr = m >> 12
    if pr:
        B[p + pr] ^= bt
        B[p] ^= bt
    B[p] ^= ft
    O[s] ^= ft
    pc[f] = p
    pc[t] = c
    if c != 12:
        B[c] ^= bt
        O[s ^ 1] ^= bt
        return
    k = p - s * 6
    if k == 0:
        if (t - f) & 7:
            cs = t + 8 if s else t - 8
            q = 6 - p
            B[q] ^= BB[cs]
            O[s ^ 1] ^= BB[cs]
            pc[cs] = q
    elif k == 5 and (t - f == 2 or f - t == 2):
        if t > f:
            rf, rt = t + 1, t - 1
        else:
            rf, rt = t - 2, t + 1
        r = p - 2
        x = BB[rf] | BB[rt]
        B[r] ^= x
        O[s] ^= x
        pc[rt] = 12
        pc[rf] = r


def search(d, alpha, beta, ply, s, cr, ep, key, v, hm, chk, nul):
    global nodes
    if hm >= 100 or key in seen:
        return 0
    if chk:
        d += 1
    if d <= 0 or ply >= 90:
        return qs(alpha, beta, s, key, v)
    nodes += 1
    if not nodes & 63 and perf_counter() > deadline:
        raise Timeout
    if alpha < ply - MATE:
        alpha = ply - MATE
    if beta > MATE - ply - 1:
        beta = MATE - ply - 1
    if alpha >= beta:
        return alpha
    pv = beta - alpha > 1
    te = TT.get(key)
    tm = 0
    if te is not None:
        td, tf, tv, tm = te
        if td >= d and not pv:
            if tv > MB:
                tv -= ply
            elif tv < -MB:
                tv += ply
            if tf == 0 or (tf == 1 and tv >= beta) or (tf == 2 and tv <= alpha):
                return tv
    o = s ^ 1
    b = s * 6
    e = 0
    if not chk:
        e = EC.get(key)
        if e is None:
            e = evaluate(s, key, v)
        if not pv and -MB < beta < MB:
            if d <= 4 and e - 90 * d >= beta:
                return e
            if d <= 2 and e + 250 * d <= alpha:
                sc = qs(alpha, beta, s, key, v)
                if sc <= alpha:
                    return sc
            if nul and d >= 2 and e >= beta and O[s] ^ B[b] ^ B[b + 5]:
                sc = -search(d - 3 - d // 4, -beta, 1 - beta, ply + 1, o, cr, 0,
                             key ^ ZS ^ ZEP[ep], v, hm + 1, False, False)
                if sc >= beta:
                    return sc if sc < MB else beta
    if not tm and d >= 4:
        d -= 1
    fut = not chk and d <= 3 and e + 80 + 90 * d <= alpha
    seen.add(key)
    best = -INF
    bm = 0
    a0 = alpha
    n = 0
    quiets = []
    if tm:
        ml = [tm]
        full = False
    else:
        ml = gen(s, cr, ep, chk, K1[ply], K2[ply])
        full = True
    i = 0
    kb = b + 5
    okb = o * 6 + 5
    while True:
        if i >= len(ml):
            if full:
                break
            ml = gen(s, cr, ep, chk, K1[ply], K2[ply])
            full = True
            i = 0
            continue
        y = ml[i]
        i += 1
        m = y & 32767
        if full and m == tm:
            continue
        f = m & 63
        t = (m >> 6) & 63
        p = pc[f]
        epc = ep and t == ep and p == b
        quiet = pc[t] == 12 and m < 4096 and not epc
        if best > -MB and not chk:
            if quiet:
                if fut or (d <= 3 and not pv and n >= LMP[d]):
                    continue
            elif d <= 3 and not pv and full and (y >> 15) < 1000:
                continue
        p, c, ncr, nep, nk, nv = make(m, s, cr, ep, key, v)
        ks = B[kb].bit_length() - 1
        if (chk or p == kb or epc or BB[f] & QL[ks]) and attacked(ks, o):
            unmake(m, s, p, c)
            continue
        gc_ = bool(attacked(B[okb].bit_length() - 1, s))
        nh = 0 if (c != 12 or p == b) else hm + 1
        n += 1
        if n == 1:
            sc = -search(d - 1, -beta, -alpha, ply + 1, o, ncr, nep, nk, nv,
                         nh, gc_, True)
        else:
            r = 0
            if n > 3 and d >= 3 and quiet and not chk and not gc_:
                r = LMR[d if d < 99 else 99][n if n < 255 else 255]
                if pv or (y >> 15) >= 131072:
                    r -= 1
                if r > d - 2:
                    r = d - 2
                if r < 0:
                    r = 0
            sc = -search(d - 1 - r, -alpha - 1, -alpha, ply + 1, o, ncr, nep,
                         nk, nv, nh, gc_, True)
            if r and sc > alpha:
                sc = -search(d - 1, -alpha - 1, -alpha, ply + 1, o, ncr, nep,
                             nk, nv, nh, gc_, True)
            if pv and alpha < sc < beta:
                sc = -search(d - 1, -beta, -alpha, ply + 1, o, ncr, nep,
                             nk, nv, nh, gc_, True)
        unmake(m, s, p, c)
        if sc > best:
            best = sc
            if sc > alpha:
                alpha = sc
                bm = m
                if sc >= beta:
                    if quiet:
                        if K1[ply] != m:
                            K2[ply] = K1[ply]
                            K1[ply] = m
                        bon = 16 * d * d
                        if bon > 2000:
                            bon = 2000
                        h = HI[p]
                        h[t] += bon - h[t] * bon // 16384
                        for q, u in quiets:
                            h = HI[q]
                            h[u] -= bon + h[u] * bon // 16384
                    break
        if quiet:
            quiets.append((p, t))
    seen.discard(key)
    if n == 0:
        return ply - MATE if chk else 0
    if best >= beta:
        fl = 1
    elif best > a0:
        fl = 0
    else:
        fl = 2
    sv = best
    if sv > MB:
        sv += ply
    elif sv < -MB:
        sv -= ply
    TT[key] = (d - 1 if chk else d, fl, sv, bm or tm)
    return best


def root_search(d, alpha, beta, ml, s, cr, ep, key, v, hm):
    global root_best
    o = s ^ 1
    best = -INF
    for i, m in enumerate(ml):
        p, c, ncr, nep, nk, nv = make(m, s, cr, ep, key, v)
        gc_ = bool(attacked(B[o * 6 + 5].bit_length() - 1, s))
        nh = 0 if (c != 12 or p == s * 6) else hm + 1
        if i == 0:
            sc = -search(d - 1, -beta, -alpha, 1, o, ncr, nep, nk, nv, nh, gc_, True)
        else:
            r = 0
            if i >= 4 and d >= 3 and c == 12 and m < 4096 and not gc_:
                r = 1 if i < 15 or d < 5 else 2
            sc = -search(d - 1 - r, -alpha - 1, -alpha, 1, o, ncr, nep, nk, nv,
                         nh, gc_, True)
            if r and sc > alpha:
                sc = -search(d - 1, -alpha - 1, -alpha, 1, o, ncr, nep, nk, nv,
                             nh, gc_, True)
            if alpha < sc < beta:
                sc = -search(d - 1, -beta, -alpha, 1, o, ncr, nep, nk, nv,
                             nh, gc_, True)
        unmake(m, s, p, c)
        if sc > best:
            best = sc
            if sc > alpha:
                alpha = sc
                root_best = m
                if sc >= beta:
                    break
    return best


def load(board):
    """Fill the global state from a chess.Board."""
    for i in range(12):
        B[i] = 0
    O[0] = O[1] = 0
    for i in range(64):
        pc[i] = 12
    key = 0
    v = 0
    for col, base in ((chess.WHITE, 0), (chess.BLACK, 6)):
        for k in range(6):
            x = int(board.pieces_mask(k + 1, col))
            p = base + k
            B[p] = x
            O[base // 6] |= x
            while x:
                q = x.bit_length() - 1
                x ^= BB[q]
                pc[q] = p
                key ^= Z[p][q]
                v += PST[p][q]
    s = 0 if board.turn == chess.WHITE else 1
    if s:
        key ^= ZS
    cr = 0
    if board.has_kingside_castling_rights(chess.WHITE):
        cr |= 1
    if board.has_queenside_castling_rights(chess.WHITE):
        cr |= 2
    if board.has_kingside_castling_rights(chess.BLACK):
        cr |= 4
    if board.has_queenside_castling_rights(chess.BLACK):
        cr |= 8
    # make() only toggles differences, so rights are hashed absolutely here
    key ^= ZC[cr]
    ep = board.ep_square or 0
    if ep and not PA[s ^ 1][ep] & B[s * 6]:
        ep = 0
    key ^= ZEP[ep]
    return s, cr, ep, key, v


def choose(board, seconds):
    global deadline, nodes, root_best
    t0 = perf_counter()
    deadline = t0 + min(0.155, seconds * 0.775)
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    lm = {}
    for mv in legal:
        pr = mv.promotion
        if pr in (chess.ROOK, chess.BISHOP):
            continue
        lm[mv.from_square | mv.to_square << 6 | ((pr - 1) << 12 if pr else 0)] = mv
    root_best = 0
    try:
        if len(TT) > 300000:
            TT.clear()
        if len(EC) > 300000:
            EC.clear()
        if len(PC) > 50000:
            PC.clear()
        nodes = 0
        for i in range(130):
            K1[i] = K2[i] = 0
        for h in HI:
            h[:] = [x // 2 for x in h]
        seen.clear()
        hm = board.halfmove_clock
        back = min(hm, len(board.move_stack), 100)
        if back:
            b2 = board.copy()
            for _ in range(back):
                b2.pop()
                seen.add(load(b2)[3])
        s, cr, ep, key, v = load(board)
        seen.add(key)
        chk = bool(attacked(B[s * 6 + 5].bit_length() - 1, s ^ 1))
        ml = [y & 32767 for y in gen(s, cr, ep, chk, 0, 0)]
        ml = [m for m in ml if m in lm]
        have = set(ml)
        ml += [m for m in lm if m not in have]
        te = TT.get(key)
        if te is not None and te[3] in lm:
            ml.remove(te[3])
            ml.insert(0, te[3])
        root_best = ml[0]
        score = 0
        for d in range(1, 60):
            if d >= 4 and abs(score) < MB:
                w = 30
                lo, hi = score - w, score + w
            else:
                w = INF
                lo, hi = -INF, INF
            while True:
                sc = root_search(d, lo, hi, ml, s, cr, ep, key, v, hm)
                if ml[0] != root_best:
                    ml.remove(root_best)
                    ml.insert(0, root_best)
                if sc <= lo and lo > -INF:
                    w *= 4
                    lo = sc - w if w < 1000 else -INF
                elif sc >= hi and hi < INF:
                    w *= 4
                    hi = sc + w if w < 1000 else INF
                else:
                    break
            score = sc
            if abs(score) > MB and MATE - abs(score) <= d:
                break
            if perf_counter() > deadline:
                break
    except Timeout:
        pass
    except Exception:
        pass
    mv = lm.get(root_best)
    return mv if mv is not None else legal[0]