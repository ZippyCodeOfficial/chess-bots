import gc
import math
import random
import time

import chess

clock = time.perf_counter
FULL = (1 << 64) - 1
BIT = [1 << i for i in range(64)]
FILE_A = 0x0101010101010101
FILE_H = FILE_A << 7
NA = FULL ^ FILE_A
NH = FULL ^ FILE_H
R1 = 0xFF
R8 = 0xFF << 56
R3 = 0xFF << 16
R6 = 0xFF << 40
MATE = 30000
MB = 29000
INF = 32000
MM = 0xFFFFF
HB = 0x80000

try:
    pop = int.bit_count
except AttributeError:
    def pop(x):
        return bin(x).count("1")


# ---------------------------------------------------------------- tables
def _step(s, deltas):
    r = 0
    f, k = s & 7, s >> 3
    for df, dr in deltas:
        a, b = f + df, k + dr
        if 0 <= a < 8 and 0 <= b < 8:
            r |= 1 << (b * 8 + a)
    return r


NATT = [_step(s, ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1),
                  (-1, -2), (-2, -1))) for s in range(64)]
KATT = [_step(s, ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1),
                  (0, -1), (1, -1))) for s in range(64)]
PAWNATT = [[_step(s, ((-1, 1), (1, 1))) for s in range(64)],
           [_step(s, ((-1, -1), (1, -1))) for s in range(64)]]


def _slide(s, occ, dirs):
    r = 0
    for df, dr in dirs:
        a, b = (s & 7) + df, (s >> 3) + dr
        while 0 <= a < 8 and 0 <= b < 8:
            t = 1 << (b * 8 + a)
            r |= t
            if occ & t:
                break
            a += df
            b += dr
    return r


def _table(dirs):
    masks, tabs = [], []
    for s in range(64):
        m = 0
        for df, dr in dirs:
            a, b = (s & 7) + df, (s >> 3) + dr
            while 0 <= a + df < 8 and 0 <= b + dr < 8:
                m |= 1 << (b * 8 + a)
                a += df
                b += dr
        d = {}
        sub = 0
        while True:
            d[sub] = _slide(s, sub, dirs)
            sub = (sub - m) & m
            if not sub:
                break
        masks.append(m)
        tabs.append(d)
    return masks, tabs


_DD = ((1, 1), (1, -1), (-1, 1), (-1, -1))
DM, DT = _table(_DD)
FM, FT = _table(((0, 1), (0, -1)))
RM, RT = _table(((1, 0), (-1, 0)))
DL = [_slide(s, 0, _DD) for s in range(64)]
LL = [_slide(s, 0, ((0, 1), (0, -1), (1, 0), (-1, 0))) for s in range(64)]
QL = [DL[s] | LL[s] for s in range(64)]
KZ = [KATT[s] | BIT[s] for s in range(64)]

FILEM = [FILE_A << f for f in range(8)]
ADJ = [(FILEM[f - 1] if f else 0) | (FILEM[f + 1] if f < 7 else 0)
       for f in range(8)]
FRONT = [[0] * 64, [0] * 64]
PASS = [[0] * 64, [0] * 64]
SH = [[0] * 64, [0] * 64]
for _s in range(64):
    _f, _r = _s & 7, _s >> 3
    _up = _dn = _u2 = _d2 = 0
    for _k in range(8):
        if _k > _r:
            _up |= 0xFF << (8 * _k)
            if _k <= _r + 2:
                _u2 |= 0xFF << (8 * _k)
        if _k < _r:
            _dn |= 0xFF << (8 * _k)
            if _k >= _r - 2:
                _d2 |= 0xFF << (8 * _k)
    _w = FILEM[_f] | ADJ[_f]
    FRONT[0][_s] = _up & FILEM[_f]
    FRONT[1][_s] = _dn & FILEM[_f]
    PASS[0][_s] = _up & _w
    PASS[1][_s] = _dn & _w
    SH[0][_s] = _u2 & _w
    SH[1][_s] = _d2 & _w

KEDGE = [max(3 - (s & 7), (s & 7) - 4) + max(3 - (s >> 3), (s >> 3) - 4)
         for s in range(64)]
DIST = [[max(abs((a & 7) - (b & 7)), abs((a >> 3) - (b >> 3)))
         for b in range(64)] for a in range(64)]

_MG = [
    [0,0,0,0,0,0,0,0, 98,134,61,95,68,126,34,-11, -6,7,26,31,65,56,25,-20,
     -14,13,6,21,23,12,17,-23, -27,-2,-5,12,17,6,10,-25,
     -26,-4,-4,-10,3,3,33,-12, -35,-1,-20,-23,-15,24,38,-22, 0,0,0,0,0,0,0,0],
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
     1,7,-8,-64,-43,-16,9,8, -15,36,12,-54,8,-28,24,14],
]
_EG = [
    [0,0,0,0,0,0,0,0, 178,173,158,134,147,132,165,187,
     94,100,85,67,56,53,82,84, 32,24,13,5,-2,4,17,17,
     13,9,-3,-7,-7,-8,3,-1, 4,7,-6,1,0,-5,-1,-8,
     13,8,8,10,13,0,2,-7, 0,0,0,0,0,0,0,0],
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
     -27,-11,4,13,14,4,-5,-17, -53,-34,-21,-11,-28,-14,-24,-43],
]
_VM = [82, 337, 365, 477, 1025, 0]
_VE = [94, 281, 297, 512, 936, 0]
_PH = [0, 1, 1, 2, 4, 0]

# score packing: phase << 40 + mg << 20 + eg
PSQ = [[0] * 64 for _ in range(16)]
QO = [[0] * 64 for _ in range(16)]
for _p in range(6):
    for _s in range(64):
        _a = _MG[_p][_s ^ 56]
        _b = _EG[_p][_s ^ 56]
        PSQ[_p + 1][_s] = ((_PH[_p] << 40) + ((_a + _VM[_p]) << 20)
                           + _b + _VE[_p])
        PSQ[_p + 9][_s ^ 56] = ((_PH[_p] << 40) - ((_a + _VM[_p]) << 20)
                                - _b - _VE[_p])
        QO[_p + 1][_s] = _a
        QO[_p + 9][_s ^ 56] = _a

VAL = [0, 100, 320, 330, 500, 950, 0, 0, 0, 100, 320, 330, 500, 950, 0, 0]
CS = [8 + 8 * (i & 7) for i in range(16)]

_rng = random.Random(20240607)
ZOB = [[_rng.getrandbits(60) for _ in range(64)] for _ in range(16)]
ZEP = [0] + [_rng.getrandbits(60) for _ in range(63)]
ZC = [_rng.getrandbits(60) for _ in range(16)]
ZS = _rng.getrandbits(60)
CM = [15] * 64
CM[0] = 13
CM[7] = 14
CM[4] = 12
CM[56] = 7
CM[63] = 11
CM[60] = 3

LMR = [[0] * 64 for _ in range(32)]
for _d in range(1, 32):
    for _m in range(1, 64):
        LMR[_d][_m] = int(0.6 + math.log(_d) * math.log(_m) / 2.2)
LMP = [0, 5, 9, 15, 23]

# ---------------------------------------------------------------- state
bd = [0] * 64
bb = [0] * 16      # 0 / 8: colour occupancy, others: piece code
TTMASK = (1 << 18) - 1
tt = [None] * (TTMASK + 1)
hist = [[0] * 64 for _ in range(16)]
killers = [[0, 0] for _ in range(128)]
seen = set()
pcache = {}
nodes = 0
deadline = 0.0
rootdepth = 1
rootbest = 0


class Timeout(Exception):
    pass


def attacked(s, by):
    o = by << 3
    if NATT[s] & bb[o | 2] or PAWNATT[by ^ 1][s] & bb[o | 1] \
            or KATT[s] & bb[o | 6]:
        return True
    q = bb[o | 5]
    x = bb[o | 3] | q
    if DL[s] & x:
        if DT[s][(bb[0] | bb[8]) & DM[s]] & x:
            return True
    x = bb[o | 4] | q
    if LL[s] & x:
        occ = bb[0] | bb[8]
        if (FT[s][occ & FM[s]] | RT[s][occ & RM[s]]) & x:
            return True
    return False


# ---------------------------------------------------------------- evaluation
PMG = [0, 0, 0, 5, 12, 25, 40, 0]
PEG = [0, 5, 8, 20, 38, 62, 90, 0]


def pawn_eval(wp, bp):
    wa = ((wp & NA) << 7) | ((wp & NH) << 9)
    ba = ((bp & NA) >> 9) | ((bp & NH) >> 7)
    wa &= FULL
    mg = eg = 0
    for c, own, opp, att in ((0, wp, bp, wa), (1, bp, wp, ba)):
        m = e = 0
        x = own
        while x:
            s = x.bit_length() - 1
            x ^= BIT[s]
            if not ADJ[s & 7] & own:
                m -= 8
                e -= 11
            if FRONT[c][s] & own:
                m -= 5
                e -= 14
            elif not PASS[c][s] & opp:
                r = (s >> 3) if c == 0 else 7 - (s >> 3)
                m += PMG[r]
                e += PEG[r]
                if att & BIT[s]:
                    m += 5
                    e += 4 * r
        n = pop(att & own)
        m += 6 * n
        e += 4 * n
        if c:
            mg -= m
            eg -= e
        else:
            mg += m
            eg += e
    wf = bf = 0
    for f in FILEM:
        if not f & wp:
            wf |= f
        if not f & bp:
            bf |= f
    return mg, eg, wa, ba, wf, bf


def evaluate(us, S, alpha, beta):
    eg = ((S + HB) & MM) - HB
    S = (S - eg) >> 20
    mg = ((S + HB) & MM) - HB
    ph = (S - mg) >> 20
    wp = bb[1]
    bp = bb[9]
    pe = pcache.get((wp, bp))
    if pe is None:
        pe = pcache[(wp, bp)] = pawn_eval(wp, bp)
    mg += pe[0]
    eg += pe[1]
    if ph > 24:
        ph = 24
    sc = (mg * ph + eg * (24 - ph)) // 24
    if ph <= 6:
        if sc > 0:
            if not wp:
                if ph <= 1:
                    return 0
                if sc < 450:
                    sc //= 4
            if not bp and sc > 350:
                wk = bb[6].bit_length() - 1
                bk = bb[14].bit_length() - 1
                sc += KEDGE[bk] * 12 + (8 - DIST[wk][bk]) * 8
        elif sc < 0:
            if not bp:
                if ph <= 1:
                    return 0
                if sc > -450:
                    sc = -(-sc // 4)
            if not wp and sc < -350:
                wk = bb[6].bit_length() - 1
                bk = bb[14].bit_length() - 1
                sc -= KEDGE[wk] * 12 + (8 - DIST[wk][bk]) * 8
    if us:
        sc = -sc
    sc += 10
    if sc + 140 <= alpha or sc - 140 >= beta:
        return sc

    occ = bb[0] | bb[8]
    mg = eg = 0
    for o in (0, 8):
        eo = o ^ 8
        if o:
            area = FULL ^ (bb[8] | pe[2])
            fown = pe[5]
            fopp = pe[4]
        else:
            area = FULL ^ (bb[0] | pe[3])
            fown = pe[4]
            fopp = pe[5]
        zone = KZ[bb[eo | 6].bit_length() - 1]
        m = e = u = cnt = 0
        x = bb[o | 2]
        while x:
            s = x.bit_length() - 1
            x ^= BIT[s]
            a = NATT[s]
            n = pop(a & area) - 4
            m += 4 * n
            e += 4 * n
            if a & zone:
                u += 2
                cnt += 1
        x = bb[o | 3]
        if x & (x - 1):
            m += 24
            e += 42
        while x:
            s = x.bit_length() - 1
            x ^= BIT[s]
            a = DT[s][occ & DM[s]]
            n = pop(a & area) - 6
            m += 4 * n
            e += 4 * n
            if a & zone:
                u += 2
                cnt += 1
        x = bb[o | 4]
        while x:
            s = x.bit_length() - 1
            b = BIT[s]
            x ^= b
            a = FT[s][occ & FM[s]] | RT[s][occ & RM[s]]
            n = pop(a & area) - 7
            m += 2 * n
            e += 4 * n
            if fown & b:
                m += 12
                e += 5
                if fopp & b:
                    m += 12
            if a & zone:
                u += 3
                cnt += 1
        x = bb[o | 5]
        while x:
            s = x.bit_length() - 1
            x ^= BIT[s]
            a = (DT[s][occ & DM[s]] | FT[s][occ & FM[s]]
                 | RT[s][occ & RM[s]])
            n = pop(a & area) - 13
            m += n
            e += 2 * n
            if a & zone:
                u += 5
                cnt += 1
        if cnt > 1:
            m += min(150, u * u)
        m += 9 * pop(SH[o >> 3][bb[o | 6].bit_length() - 1] & bb[o | 1])
        if o:
            mg -= m
            eg -= e
        else:
            mg += m
            eg += e
    x = (mg * ph + eg * (24 - ph)) // 24
    return sc - x if us else sc + x


# ---------------------------------------------------------------- move gen
# move: from | to<<6 | promo<<12 | ep<<15 | castle<<16 | double<<17
# ordering score is stored from bit 20 upwards
def gencaps(us, ep, tg):
    L = []
    add = L.append
    o = us << 3
    P = bb[o | 1]
    occ = bb[0] | bb[8]
    if us:
        x1 = ((P & NA) >> 9) & tg
        x2 = ((P & NH) >> 7) & tg
        x3 = (P >> 8) & R1 & ~occ
        d1, d2, d3 = -9, -7, -8
    else:
        x1 = ((P & NA) << 7) & tg
        x2 = ((P & NH) << 9) & tg
        x3 = (P << 8) & R8 & ~occ
        d1, d2, d3 = 7, 9, 8
    while x1:
        t = x1.bit_length() - 1
        x1 ^= BIT[t]
        m = (t - d1) | t << 6
        if t > 55 or t < 8:
            add(((CS[bd[t]] + 39) << 20) | m | 5 << 12)
            add((1 << 20) | m | 2 << 12)
        else:
            add(((CS[bd[t]] - 1) << 20) | m)
    while x2:
        t = x2.bit_length() - 1
        x2 ^= BIT[t]
        m = (t - d2) | t << 6
        if t > 55 or t < 8:
            add(((CS[bd[t]] + 39) << 20) | m | 5 << 12)
            add((1 << 20) | m | 2 << 12)
        else:
            add(((CS[bd[t]] - 1) << 20) | m)
    while x3:
        t = x3.bit_length() - 1
        x3 ^= BIT[t]
        m = (t - d3) | t << 6
        add((47 << 20) | m | 5 << 12)
        add((1 << 20) | m | 2 << 12)
    if ep:
        x = PAWNATT[us ^ 1][ep] & P
        while x:
            f = x.bit_length() - 1
            x ^= BIT[f]
            add((15 << 20) | f | ep << 6 | 1 << 15)
    x = bb[o | 2]
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        a = NATT[f] & tg
        while a:
            t = a.bit_length() - 1
            a ^= BIT[t]
            add(((CS[bd[t]] - 2) << 20) | f | t << 6)
    q = bb[o | 5]
    x = bb[o | 3] | q
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        if DL[f] & tg:
            a = DT[f][occ & DM[f]] & tg
            while a:
                t = a.bit_length() - 1
                a ^= BIT[t]
                add(((CS[bd[t]] - (bd[f] & 7)) << 20) | f | t << 6)
    x = bb[o | 4] | q
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        if LL[f] & tg:
            a = (FT[f][occ & FM[f]] | RT[f][occ & RM[f]]) & tg
            while a:
                t = a.bit_length() - 1
                a ^= BIT[t]
                add(((CS[bd[t]] - (bd[f] & 7)) << 20) | f | t << 6)
    f = bb[o | 6].bit_length() - 1
    a = KATT[f] & tg
    while a:
        t = a.bit_length() - 1
        a ^= BIT[t]
        add(((CS[bd[t]] - 6) << 20) | f | t << 6)
    return L


def genquiets(us, cr, k1, k2):
    L = []
    add = L.append
    o = us << 3
    occ = bb[0] | bb[8]
    e = FULL ^ occ
    P = bb[o | 1]
    h = hist[o | 1]
    q = QO[o | 1]
    if us:
        x = (P >> 8) & e
        y = ((x & R6) >> 8) & e
        x &= ~R1
        d = -8
    else:
        x = (P << 8) & e
        y = ((x & R3) << 8) & e
        x &= ~R8
        d = 8
    while x:
        t = x.bit_length() - 1
        x ^= BIT[t]
        f = t - d
        m = f | t << 6
        if m == k1 or m == k2:
            add((20000 << 20) | m)
        else:
            add(((10000 + h[t] + q[t] - q[f]) << 20) | m)
    while y:
        t = y.bit_length() - 1
        y ^= BIT[t]
        f = t - d - d
        m = f | t << 6 | 4 << 15
        if m == k1 or m == k2:
            add((20000 << 20) | m)
        else:
            add(((10000 + h[t] + q[t] - q[f]) << 20) | m)
    x = bb[o] ^ P
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        p = bd[f]
        k = p & 7
        if k == 2:
            a = NATT[f] & e
        elif k == 3:
            a = DT[f][occ & DM[f]] & e
        elif k == 4:
            a = (FT[f][occ & FM[f]] | RT[f][occ & RM[f]]) & e
        elif k == 5:
            a = (DT[f][occ & DM[f]] | FT[f][occ & FM[f]]
                 | RT[f][occ & RM[f]]) & e
        else:
            a = KATT[f] & e
        if not a:
            continue
        h = hist[p]
        q = QO[p]
        base = 10000 - q[f]
        while a:
            t = a.bit_length() - 1
            a ^= BIT[t]
            m = f | t << 6
            if m == k1 or m == k2:
                add((20000 << 20) | m)
            else:
                add(((base + h[t] + q[t]) << 20) | m)
    if cr:
        if us:
            cr >>= 2
        if cr & 3:
            k = 60 if us else 4
            th = us ^ 1
            if not attacked(k, th):
                if cr & 1 and not bd[k + 1] and not bd[k + 2] \
                        and not attacked(k + 1, th):
                    add((10100 << 20) | k | (k + 2) << 6 | 2 << 15)
                if cr & 2 and not bd[k - 1] and not bd[k - 2] \
                        and not bd[k - 3] and not attacked(k - 1, th):
                    add((10060 << 20) | k | (k - 2) << 6 | 2 << 15)
    return L


def make(m, us, S, key, ep, cr):
    f = m & 63
    t = (m >> 6) & 63
    p = bd[f]
    c = bd[t]
    o = us << 3
    tb = BIT[t]
    ft = BIT[f] | tb
    z = ZOB[p]
    q = PSQ[p]
    key ^= z[f] ^ z[t] ^ ZS ^ ZEP[ep]
    S += q[t] - q[f]
    bb[p] ^= ft
    bb[o] ^= ft
    bd[f] = 0
    bd[t] = p
    if c:
        bb[c] ^= tb
        bb[o ^ 8] ^= tb
        key ^= ZOB[c][t]
        S -= PSQ[c][t]
    ep = 0
    if m >> 12:
        pr = (m >> 12) & 7
        fl = m >> 15
        if pr:
            n = pr | o
            bd[t] = n
            bb[p] ^= tb
            bb[n] ^= tb
            key ^= z[t] ^ ZOB[n][t]
            S += PSQ[n][t] - q[t]
        elif fl == 4:
            mid = (f + t) >> 1
            if PAWNATT[us][mid] & bb[(o ^ 8) | 1]:
                ep = mid
                key ^= ZEP[mid]
        elif fl == 1:
            s = t ^ 8
            n = (o ^ 8) | 1
            bd[s] = 0
            bb[n] ^= BIT[s]
            bb[o ^ 8] ^= BIT[s]
            key ^= ZOB[n][s]
            S -= PSQ[n][s]
        else:
            if t > f:
                a, b = t + 1, t - 1
            else:
                a, b = t - 2, t + 1
            n = o | 4
            bd[a] = 0
            bd[b] = n
            x = BIT[a] | BIT[b]
            bb[n] ^= x
            bb[o] ^= x
            key ^= ZOB[n][a] ^ ZOB[n][b]
            S += PSQ[n][b] - PSQ[n][a]
    if cr:
        n = cr & CM[f] & CM[t]
        if n != cr:
            key ^= ZC[cr] ^ ZC[n]
            cr = n
    return S, key, ep, cr


def unmake(m, us, p, c):
    f = m & 63
    t = (m >> 6) & 63
    o = us << 3
    tb = BIT[t]
    ft = BIT[f] | tb
    if m >> 12:
        pr = (m >> 12) & 7
        fl = m >> 15
        if pr:
            bb[pr | o] ^= tb
            bb[p] ^= tb
        elif fl == 1:
            s = t ^ 8
            n = (o ^ 8) | 1
            bd[s] = n
            bb[n] ^= BIT[s]
            bb[o ^ 8] ^= BIT[s]
        elif fl == 2:
            if t > f:
                a, b = t + 1, t - 1
            else:
                a, b = t - 2, t + 1
            n = o | 4
            bd[b] = 0
            bd[a] = n
            x = BIT[a] | BIT[b]
            bb[n] ^= x
            bb[o] ^= x
    bb[p] ^= ft
    bb[o] ^= ft
    bd[f] = p
    bd[t] = c
    if c:
        bb[c] ^= tb
        bb[o ^ 8] ^= tb


# ---------------------------------------------------------------- search
def qs(us, alpha, beta, S):
    global nodes
    nodes += 1
    if not nodes & 31 and clock() > deadline:
        raise Timeout
    best = evaluate(us, S, alpha, beta)
    if best >= beta:
        return best
    o = us << 3
    eo = o ^ 8
    tg = bb[eo]
    gap = alpha - best - 150
    if best > alpha:
        alpha = best
    if gap > 90:
        tg ^= bb[eo | 1]
        if gap > 330:
            tg ^= bb[eo | 2] | bb[eo | 3]
            if gap > 510:
                tg ^= bb[eo | 4]
                if gap > 1000:
                    tg ^= bb[eo | 5]
    L = gencaps(us, 0, tg)
    if not L:
        return best
    if len(L) > 1:
        L.sort(reverse=True)
    them = us ^ 1
    for m in L:
        f = m & 63
        t = (m >> 6) & 63
        p = bd[f]
        c = bd[t]
        if VAL[c] + 50 < VAL[p] and attacked(t, them):
            continue
        pr = (m >> 12) & 7
        n = pr | o if pr else p
        fb = BIT[f]
        tb = BIT[t]
        bb[p] ^= fb
        bb[n] ^= tb
        bb[o] ^= fb | tb
        bd[f] = 0
        bd[t] = n
        if c:
            bb[c] ^= tb
            bb[eo] ^= tb
        if attacked(bb[o | 6].bit_length() - 1, them):
            v = -INF
        else:
            v = -qs(them, -beta, -alpha,
                    S + PSQ[n][t] - PSQ[p][f] - PSQ[c][t])
        bb[p] ^= fb
        bb[n] ^= tb
        bb[o] ^= fb | tb
        bd[f] = p
        bd[t] = c
        if c:
            bb[c] ^= tb
            bb[eo] ^= tb
        if v > best:
            best = v
            if v > alpha:
                alpha = v
                if v >= beta:
                    break
    return best


def search(us, depth, alpha, beta, ply, S, key, ep, cr, hmc, chk, nullok):
    global nodes
    if hmc >= 100 or key in seen:
        return 0
    if depth <= 0:
        return qs(us, alpha, beta, S)
    if ply >= 80:
        return evaluate(us, S, alpha, beta)
    nodes += 1
    if not nodes & 31 and clock() > deadline:
        raise Timeout
    if alpha < ply - MATE:
        alpha = ply - MATE
    if beta > MATE - ply:
        beta = MATE - ply
    if alpha >= beta:
        return alpha

    pv = beta - alpha > 1
    tm = 0
    e = tt[key & TTMASK]
    if e is not None and e[0] == key:
        tm = e[4]
        if e[1] >= depth and not pv:
            v = e[3]
            if v > MB:
                v -= ply
            elif v < -MB:
                v += ply
            fl = e[2]
            if fl == 0 or (fl == 1 and v >= beta) or (fl == 2 and v <= alpha):
                return v

    them = us ^ 1
    o = us << 3
    eo = o ^ 8
    ev = -INF
    futile = False
    if not chk:
        ev = evaluate(us, S, alpha, beta)
        if not pv:
            if depth <= 4 and ev - 85 * depth >= beta and beta > -MB:
                return ev
            if depth <= 2 and ev + 220 * depth + 60 < alpha:
                v = qs(us, alpha, beta, S)
                if v <= alpha:
                    return v
            if nullok and depth >= 3 and ev >= beta and beta > -MB \
                    and bb[o] ^ bb[o | 1] ^ bb[o | 6]:
                r = 3 + depth // 4 + (1 if ev - beta > 200 else 0)
                v = -search(them, depth - r, -beta, 1 - beta, ply + 1, S,
                            key ^ ZS ^ ZEP[ep], 0, cr, hmc + 1, False, False)
                if v >= beta:
                    return beta if v > MB else v
            futile = (depth <= 3 and alpha < MB
                      and ev + 90 + 110 * depth <= alpha)
    if depth >= 4 and not tm:
        depth -= 1

    seen.add(key)
    kl = killers[ply]
    best = -INF
    bestm = 0
    alpha0 = alpha
    legal = 0
    skipped = False
    cut = False
    bad = []
    tried = []
    stage = 0 if tm else 1
    while stage < 4:
        if stage == 0:
            lst = (tm,)
        elif stage == 1:
            lst = gencaps(us, ep, bb[eo])
            lst.sort(reverse=True)
        elif stage == 2:
            if futile:
                skipped = True
                lst = ()
            else:
                lst = genquiets(us, cr, kl[0], kl[1])
                lst.sort(reverse=True)
        else:
            lst = bad
        cur = stage
        stage += 1
        for m in lst:
            m &= MM
            if cur and m == tm:
                continue
            f = m & 63
            t = (m >> 6) & 63
            p = bd[f]
            c = bd[t]
            isq = not c and not (m >> 12) & 15
            if cur == 1:
                if VAL[c] + 50 < VAL[p] and not (m >> 15) \
                        and attacked(t, them):
                    bad.append(m)
                    continue
            elif cur == 2 and not pv and not chk and depth <= 4 \
                    and legal > LMP[depth] and best > -MB:
                skipped = True
                break
            S2, key2, ep2, cr2 = make(m, us, S, key, ep, cr)
            k = bb[o | 6].bit_length() - 1
            if (chk or p & 7 == 6 or m >> 15 == 1 or QL[k] & BIT[f]) \
                    and attacked(k, them):
                unmake(m, us, p, c)
                continue
            legal += 1
            gives = attacked(bb[eo | 6].bit_length() - 1, us)
            nd = depth - 1
            if gives and ply < 2 * rootdepth:
                nd += 1
            hm2 = 0 if c or p & 7 == 1 else hmc + 1
            if legal == 1:
                v = -search(them, nd, -beta, -alpha, ply + 1, S2, key2, ep2,
                            cr2, hm2, gives, True)
            else:
                r = 0
                if depth >= 3 and not gives and not chk:
                    if isq:
                        if legal > 3:
                            r = LMR[depth if depth < 32 else 31][
                                legal if legal < 64 else 63]
                            if pv:
                                r -= 1
                            if hist[p][t] < 0:
                                r += 1
                            if r > nd - 1:
                                r = nd - 1
                            if r < 0:
                                r = 0
                    elif cur == 3:
                        r = 1
                v = -search(them, nd - r, -alpha - 1, -alpha, ply + 1, S2,
                            key2, ep2, cr2, hm2, gives, True)
                if r and v > alpha:
                    v = -search(them, nd, -alpha - 1, -alpha, ply + 1, S2,
                                key2, ep2, cr2, hm2, gives, True)
                if alpha < v < beta:
                    v = -search(them, nd, -beta, -alpha, ply + 1, S2,
                                key2, ep2, cr2, hm2, gives, True)
            unmake(m, us, p, c)
            if v > best:
                best = v
                if v > alpha:
                    bestm = m
                    alpha = v
                    if v >= beta:
                        if isq:
                            if kl[0] != m:
                                kl[1] = kl[0]
                                kl[0] = m
                            b = min(depth * depth * 8, 1200)
                            h = hist[p]
                            h[t] += b - h[t] * b // 4096
                            for p, t in tried:
                                h = hist[p]
                                h[t] -= b + h[t] * b // 4096
                        cut = True
                        break
            if isq:
                tried.append((p, t))
        if cut:
            break
    seen.discard(key)

    if not legal:
        if skipped:
            return ev
        return ply - MATE if chk else 0
    v = best
    if v > MB:
        v += ply
    elif v < -MB:
        v -= ply
    if best >= beta:
        fl = 1
    elif best > alpha0:
        fl = 0
    else:
        fl = 2
    tt[key & TTMASK] = (key, depth, fl, v, bestm or tm)
    return best


def think(us, S, key, ep, cr, hmc):
    global rootdepth, rootbest
    them = us ^ 1
    o = us << 3
    eo = o ^ 8
    L = sorted(gencaps(us, ep, bb[eo]), reverse=True)
    L += sorted(genquiets(us, cr, 0, 0), reverse=True)
    moves = []
    for m in L:
        m &= MM
        p = bd[m & 63]
        c = bd[(m >> 6) & 63]
        make(m, us, S, key, ep, cr)
        if not attacked(bb[o | 6].bit_length() - 1, them):
            moves.append(m)
        unmake(m, us, p, c)
    if not moves:
        return
    e = tt[key & TTMASK]
    if e is not None and e[0] == key and e[4] in moves:
        moves.remove(e[4])
        moves.insert(0, e[4])
    rootbest = moves[0]
    score = 0
    for d in range(1, 61):
        rootdepth = d
        if d >= 4 and abs(score) < MB:
            lo, hi = score - 35, score + 35
        else:
            lo, hi = -INF, INF
        while True:
            alpha = lo
            best = -INF
            bm = 0
            for i, m in enumerate(list(moves)):
                p = bd[m & 63]
                c = bd[(m >> 6) & 63]
                S2, key2, ep2, cr2 = make(m, us, S, key, ep, cr)
                gives = attacked(bb[eo | 6].bit_length() - 1, us)
                nd = d if gives else d - 1
                hm2 = 0 if c or p & 7 == 1 else hmc + 1
                if i == 0:
                    v = -search(them, nd, -hi, -alpha, 1, S2, key2, ep2,
                                cr2, hm2, gives, True)
                else:
                    r = 0
                    if d >= 4 and i > 5 and not c and not m >> 12 \
                            and not gives:
                        r = 1 if i < 16 else 2
                    v = -search(them, nd - r, -alpha - 1, -alpha, 1, S2,
                                key2, ep2, cr2, hm2, gives, True)
                    if r and v > alpha:
                        v = -search(them, nd, -alpha - 1, -alpha, 1, S2,
                                    key2, ep2, cr2, hm2, gives, True)
                    if alpha < v < hi:
                        v = -search(them, nd, -hi, -alpha, 1, S2, key2,
                                    ep2, cr2, hm2, gives, True)
                unmake(m, us, p, c)
                if v > best:
                    best = v
                    if v > alpha:
                        alpha = v
                        bm = m
                        rootbest = m
                        moves.remove(m)
                        moves.insert(0, m)
                        if v >= hi:
                            break
            if best <= lo and lo > -INF:
                lo = -INF
                continue
            if best >= hi and hi < INF:
                hi = INF
                continue
            break
        score = best
        if bm:
            tt[key & TTMASK] = (key, d, 0, score, bm)
        if abs(score) > MB and MATE - abs(score) <= d:
            break


# ---------------------------------------------------------------- interface
def position_info(board):
    """Return piece list, side, ep, castling rights and hash."""
    us = 0 if board.turn else 1
    key = ZS if us else 0
    pcs = []
    for s, pc in board.piece_map().items():
        p = pc.piece_type | (0 if pc.color else 8)
        pcs.append((s, p))
        key ^= ZOB[p][s]
    r = board.clean_castling_rights()
    cr = 0
    if r:
        if r & BIT[7]:
            cr |= 1
        if r & BIT[0]:
            cr |= 2
        if r & BIT[63]:
            cr |= 4
        if r & BIT[56]:
            cr |= 8
    key ^= ZC[cr] ^ ZC[0]
    # The constant ZC[0] cancels out: incremental updates use differences.
    ep = board.ep_square or 0
    if ep:
        own = board.pawns & board.occupied_co[board.turn]
        if not PAWNATT[us ^ 1][ep] & own:
            ep = 0
    key ^= ZEP[ep]
    return pcs, us, ep, cr, key


def _run(board):
    pcs, us, ep, cr, key = position_info(board)
    S = 0
    for i in range(64):
        bd[i] = 0
    for i in range(16):
        bb[i] = 0
    for s, p in pcs:
        bd[s] = p
        bb[p] |= BIT[s]
        bb[p & 8] |= BIT[s]
        S += PSQ[p][s]
    for h in hist:
        for i in range(64):
            h[i] = int(h[i] / 2)
    for k in killers:
        k[0] = k[1] = 0
    if len(pcache) > 40000:
        pcache.clear()
    hmc = board.halfmove_clock
    seen.clear()
    seen.add(key)
    for _ in range(min(hmc, len(board.move_stack), 100)):
        board.pop()
        seen.add(position_info(board)[4])
    think(us, S, key, ep, cr, hmc)


def choose(board, seconds):
    global deadline, nodes, rootbest
    start = clock()
    gc_on = gc.isenabled()
    if gc_on:
        gc.disable()
    try:
        legal = list(board.legal_moves)
        if len(legal) == 1:
            return legal[0]
        deadline = start + seconds * 0.8
        nodes = 0
        rootbest = 0
        try:
            _run(board)
        except Timeout:
            pass
        except Exception:
            pass
        if rootbest:
            pr = (rootbest >> 12) & 7
            mv = chess.Move(rootbest & 63, (rootbest >> 6) & 63,
                            pr if pr else None)
            if mv in legal:
                return mv
        return legal[0]
    finally:
        if gc_on:
            gc.enable()