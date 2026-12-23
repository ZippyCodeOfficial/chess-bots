import gc
import math
import random
import time

import chess

clock = time.perf_counter

# ---------------------------------------------------------------- tables
# piece code = colour (0 white, 8 black) | type (1..6); BB[0], BB[8] = occupancy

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
_PH = [0, 0, 1, 1, 2, 4, 0]
VAL = [100, 100, 320, 335, 500, 950, 20000]

BIT = [1 << i for i in range(64)]
FULL = (1 << 64) - 1
FA = 0x0101010101010101
NOTA = FULL ^ FA
NOTH = FULL ^ (FA << 7)
R3 = 0xFF << 16
R6 = 0xFF << 40
R8 = 0xFF << 56
R1 = 0xFF
NOT18 = FULL ^ R8 ^ R1

_rng = random.Random(20240607)
Z = [[_rng.getrandbits(62) for _ in range(64)] for _ in range(16)]
ZC = [_rng.getrandbits(62) for _ in range(16)]
ZE = [0] + [_rng.getrandbits(62) for _ in range(63)]
ZSIDE = _rng.getrandbits(62)

# packed score: mg + (eg << 16) + (phase << 32), from white's point of view
P = [[0] * 64 for _ in range(16)]
for _k in range(1, 7):
    for _q in range(64):
        _m = _MV[_k] + _MG[_k][_q ^ 56]
        _e = _EV[_k] + _EG[_k][_q ^ 56]
        P[_k][_q] = _m + (_e << 16) + (_PH[_k] << 32)
        _m = _MV[_k] + _MG[_k][_q]
        _e = _EV[_k] + _EG[_k][_q]
        P[8 | _k][_q] = -_m - (_e << 16) + (_PH[_k] << 32)

NATT = list(chess.BB_KNIGHT_ATTACKS)
KATT = list(chess.BB_KING_ATTACKS)
PATT = [None] * 9
PATT[0] = list(chess.BB_PAWN_ATTACKS[chess.WHITE])
PATT[8] = list(chess.BB_PAWN_ATTACKS[chess.BLACK])
DM, DA = chess.BB_DIAG_MASKS, chess.BB_DIAG_ATTACKS
FM, FT = chess.BB_FILE_MASKS, chess.BB_FILE_ATTACKS
RM, RT = chess.BB_RANK_MASKS, chess.BB_RANK_ATTACKS
DFULL = [DA[i][0] for i in range(64)]
OFULL = [FT[i][0] | RT[i][0] for i in range(64)]

CM = [15] * 64
CM[0] = 13
CM[7] = 14
CM[4] = 12
CM[56] = 7
CM[63] = 11
CM[60] = 3

FILES = [FA << i for i in range(8)]
ADJ = [(FILES[i - 1] if i else 0) | (FILES[i + 1] if i < 7 else 0)
       for i in range(8)]
FRONT = [None] * 9
PASS = [None] * 9
SHIELD = [None] * 9
for _c in (0, 8):
    _fr, _pa, _sh = [], [], []
    for _q in range(64):
        _r, _f = _q >> 3, _q & 7
        _ahead = 0
        _near = 0
        for _rr in range(8):
            _dr = (_rr - _r) if _c == 0 else (_r - _rr)
            if _dr > 0:
                _ahead |= 0xFF << (8 * _rr)
                if _dr <= 2:
                    _near |= 0xFF << (8 * _rr)
        _fr.append(_ahead & FILES[_f])
        _pa.append(_ahead & (FILES[_f] | ADJ[_f]))
        _home = _r <= 1 if _c == 0 else _r >= 6
        _sh.append(_near & (FILES[_f] | ADJ[_f]) if _home else 0)
    FRONT[_c], PASS[_c], SHIELD[_c] = _fr, _pa, _sh

DIST = [[max(abs((i >> 3) - (j >> 3)), abs((i & 7) - (j & 7)))
         for j in range(64)] for i in range(64)]
CDIST = [max(3 - (i & 7), (i & 7) - 4) + max(3 - (i >> 3), (i >> 3) - 4)
         for i in range(64)]

LMR = [[0] * 64 for _ in range(64)]
for _d in range(1, 64):
    for _n in range(1, 64):
        LMR[_d][_n] = int(0.6 + math.log(_d) * math.log(_n) / 2.1)

try:
    popc = int.bit_count
except AttributeError:
    def popc(x):
        return bin(x).count("1")

INF = 1000000
MATE = 100000
MB = 90000

# ---------------------------------------------------------------- state
B = [0] * 64
BB = [0] * 16
TT = {}
EC = {}
PC = {}
HIST = [0] * 1024
KILL = [[0, 0] for _ in range(256)]
PATH = set()
N = 0
STOP = 0.0
XL = 20


class Timeout(Exception):
    pass


def attacked(q, by):
    if NATT[q] & BB[by | 2] or PATT[by ^ 8][q] & BB[by | 1] \
            or KATT[q] & BB[by | 6]:
        return True
    qu = BB[by | 5]
    x = BB[by | 3] | qu
    if x & DFULL[q] and DA[q][DM[q] & (BB[0] | BB[8])] & x:
        return True
    x = BB[by | 4] | qu
    if x & OFULL[q]:
        occ = BB[0] | BB[8]
        if (FT[q][FM[q] & occ] | RT[q][RM[q] & occ]) & x:
            return True
    return False


def make(m, us, ep, cr, h, s):
    f = m & 63
    t = (m >> 6) & 63
    p = B[f]
    c = B[t]
    bt = BIT[t]
    ft = BIT[f] | bt
    zp = Z[p]
    pp = P[p]
    h ^= ZSIDE ^ zp[f] ^ zp[t] ^ ZE[ep]
    s += pp[t] - pp[f]
    B[f] = 0
    B[t] = p
    BB[p] ^= ft
    BB[us] ^= ft
    if c:
        BB[c] ^= bt
        BB[us ^ 8] ^= bt
        h ^= Z[c][t]
        s -= P[c][t]
    if cr:
        n = cr & CM[f] & CM[t]
        if n != cr:
            h ^= ZC[cr] ^ ZC[n]
            cr = n
    nep = 0
    k = p & 7
    if k == 1:
        if m >> 12:
            q = us | (m >> 12)
            B[t] = q
            BB[p] ^= bt
            BB[q] ^= bt
            h ^= zp[t] ^ Z[q][t]
            s += P[q][t] - pp[t]
        elif ep and t == ep:
            v = t ^ 8
            q = (us ^ 8) | 1
            B[v] = 0
            BB[q] ^= BIT[v]
            BB[us ^ 8] ^= BIT[v]
            h ^= Z[q][v]
            s -= P[q][v]
        elif f ^ t == 16:
            mid = (f + t) >> 1
            if PATT[us][mid] & BB[(us ^ 8) | 1]:
                nep = mid
                h ^= ZE[mid]
    elif k == 6 and (t - f == 2 or f - t == 2):
        if t > f:
            rf, rt = t + 1, t - 1
        else:
            rf, rt = t - 2, t + 1
        r = us | 4
        x = BIT[rf] | BIT[rt]
        B[rf] = 0
        B[rt] = r
        BB[r] ^= x
        BB[us] ^= x
        h ^= Z[r][rf] ^ Z[r][rt]
        s += P[r][rt] - P[r][rf]
    return nep, cr, h, s, c


def unmake(m, us, ep, c):
    f = m & 63
    t = (m >> 6) & 63
    bt = BIT[t]
    p = B[t]
    if m >> 12:
        BB[p] ^= bt
        p = us | 1
        BB[p] ^= bt
    ft = BIT[f] | bt
    B[f] = p
    B[t] = c
    BB[p] ^= ft
    BB[us] ^= ft
    if c:
        BB[c] ^= bt
        BB[us ^ 8] ^= bt
        return
    k = p & 7
    if k == 1:
        if ep and t == ep:
            v = t ^ 8
            q = (us ^ 8) | 1
            B[v] = q
            BB[q] ^= BIT[v]
            BB[us ^ 8] ^= BIT[v]
    elif k == 6 and (t - f == 2 or f - t == 2):
        if t > f:
            rf, rt = t + 1, t - 1
        else:
            rf, rt = t - 2, t + 1
        r = us | 4
        x = BIT[rf] | BIT[rt]
        B[rf] = r
        B[rt] = 0
        BB[r] ^= x
        BB[us] ^= x


def gen_caps(us, ep):
    """Captures and promotions, as (order << 16) | move, sorted best first."""
    out = []
    opp = BB[us ^ 8]
    occ = BB[0] | BB[8]
    tgt = opp | BIT[ep] if ep else opp
    pw = BB[us | 1]
    if us == 0:
        l = ((pw & NOTA) << 7) & tgt
        r = ((pw & NOTH) << 9) & tgt
        u = (pw << 8) & R8 & ~occ
        dl, dr, du = 7, 9, 8
    else:
        l = ((pw & NOTA) >> 9) & tgt
        r = ((pw & NOTH) >> 7) & tgt
        u = (pw >> 8) & R1 & ~occ
        dl, dr, du = -9, -7, -8
    for x, dd in ((l, dl), (r, dr), (u, du)):
        while x:
            t = x.bit_length() - 1
            x ^= BIT[t]
            m = (t - dd) | (t << 6)
            v = (B[t] & 7) * 8
            if t > 55 or t < 8:
                out.append(((v + 72) << 16) | m | (5 << 12))
                out.append(((v + 4) << 16) | m | (2 << 12))
            else:
                out.append(((v or 8) + 7 << 16) | m)
    x = BB[us | 2]
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        a = NATT[f] & opp
        while a:
            t = a.bit_length() - 1
            a ^= BIT[t]
            out.append((((B[t] & 7) * 8 + 6) << 16) | f | (t << 6))
    qu = BB[us | 5]
    x = BB[us | 3] | qu
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        if DFULL[f] & opp:
            a = DA[f][DM[f] & occ] & opp
            if a:
                k = 8 - (B[f] & 7)
                while a:
                    t = a.bit_length() - 1
                    a ^= BIT[t]
                    out.append((((B[t] & 7) * 8 + k) << 16) | f | (t << 6))
    x = BB[us | 4] | qu
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        if OFULL[f] & opp:
            a = (FT[f][FM[f] & occ] | RT[f][RM[f] & occ]) & opp
            if a:
                k = 8 - (B[f] & 7)
                while a:
                    t = a.bit_length() - 1
                    a ^= BIT[t]
                    out.append((((B[t] & 7) * 8 + k) << 16) | f | (t << 6))
    f = BB[us | 6].bit_length() - 1
    a = KATT[f] & opp
    while a:
        t = a.bit_length() - 1
        a ^= BIT[t]
        out.append((((B[t] & 7) * 8 + 2) << 16) | f | (t << 6))
    if len(out) > 1:
        out.sort(reverse=True)
    return out


def gen_quiets(us, cr, chk, k1, k2):
    out = []
    occ = BB[0] | BB[8]
    emp = FULL ^ occ
    hist = HIST
    pw = BB[us | 1]
    if us == 0:
        a = (pw << 8) & emp
        d = ((a & R3) << 8) & emp
        dd = 8
    else:
        a = (pw >> 8) & emp
        d = ((a & R6) >> 8) & emp
        dd = -8
    a &= NOT18
    base = (us | 1) << 6
    while a:
        t = a.bit_length() - 1
        a ^= BIT[t]
        out.append((hist[base | t] << 16) + ((t - dd) | (t << 6)))
    dd += dd
    while d:
        t = d.bit_length() - 1
        d ^= BIT[t]
        out.append((hist[base | t] << 16) + ((t - dd) | (t << 6)))
    x = BB[us] ^ pw
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        p = B[f]
        k = p & 7
        if k == 2:
            a = NATT[f] & emp
        elif k == 3:
            a = DA[f][DM[f] & occ] & emp
        elif k == 4:
            a = (FT[f][FM[f] & occ] | RT[f][RM[f] & occ]) & emp
        elif k == 5:
            a = (DA[f][DM[f] & occ] | FT[f][FM[f] & occ]
                 | RT[f][RM[f] & occ]) & emp
        else:
            a = KATT[f] & emp
        base = p << 6
        while a:
            t = a.bit_length() - 1
            a ^= BIT[t]
            out.append((hist[base | t] << 16) + (f | (t << 6)))
    if cr and not chk:
        if us == 0:
            if cr & 1 and not occ & 0x60 and not attacked(5, 8):
                out.append((2000 << 16) | 4 | (6 << 6))
            if cr & 2 and not occ & 0x0E and not attacked(3, 8):
                out.append((1000 << 16) | 4 | (2 << 6))
        else:
            if cr & 4 and not occ & (0x60 << 56) and not attacked(61, 0):
                out.append((2000 << 16) | 60 | (62 << 6))
            if cr & 8 and not occ & (0x0E << 56) and not attacked(59, 0):
                out.append((1000 << 16) | 60 | (58 << 6))
    if k1:
        for i, y in enumerate(out):
            m = y & 0x7FFF
            if m == k1:
                out[i] = (1 << 50) | m
            elif m == k2:
                out[i] = (1 << 49) | m
    out.sort(reverse=True)
    return out


# ---------------------------------------------------------------- evaluation
PM = [0, 0, 0, 5, 15, 30, 50, 0]
PE = [0, 5, 10, 20, 40, 70, 100, 0]
PK = [0, 0, 0, 1, 2, 4, 6, 0]


def pawn_eval(wp, bp):
    tot = [0, 0]
    passed = ([], [])
    for i, us, own, opp in ((0, 0, wp, bp), (1, 8, bp, wp)):
        mg = eg = 0
        x = own
        while x:
            q = x.bit_length() - 1
            x ^= BIT[q]
            r = q >> 3 if us == 0 else 7 - (q >> 3)
            if not ADJ[q & 7] & own:
                mg -= 10
                eg -= 12
            if FRONT[us][q] & own:
                mg -= 6
                eg -= 18
            elif not PASS[us][q] & opp:
                passed[i].append((q, r))
                mg += PM[r]
                eg += PE[r]
            if PATT[us ^ 8][q] & own:
                mg += 8
                eg += 4
        if i:
            mg, eg = -mg, -eg
        tot[0] += mg
        tot[1] += eg
    wa = ((wp & NOTA) << 7) | ((wp & NOTH) << 9)
    ba = ((bp & NOTA) >> 9) | ((bp & NOTH) >> 7)
    return tot[0], tot[1], wa, ba, passed[0], passed[1]


def side_eval(us, own, opp, ownp, oppp, pa, oa, occ, ok):
    """Mobility, king pressure and piece terms for one side: (mg, eg)."""
    safe = FULL ^ (own | oa)
    zone = KATT[ok]
    un = 0
    mg = eg = 0
    x = BB[us | 2]
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        a = NATT[f]
        n = popc(a & safe) - 4
        mg += 4 * n
        eg += 4 * n
        a &= zone
        if a:
            un += 2 * popc(a)
    x = BB[us | 3]
    if x & (x - 1):
        mg += 25
        eg += 45
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        a = DA[f][DM[f] & occ]
        n = popc(a & safe) - 6
        mg += 5 * n
        eg += 4 * n
        a &= zone
        if a:
            un += 2 * popc(a)
    x = BB[us | 4]
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        a = FT[f][FM[f] & occ] | RT[f][RM[f] & occ]
        n = popc(a & safe) - 7
        mg += 2 * n
        eg += 4 * n
        fl = FILES[f & 7]
        if not fl & ownp:
            if fl & oppp:
                mg += 10
                eg += 5
            else:
                mg += 24
                eg += 8
        a &= zone
        if a:
            un += 3 * popc(a)
    x = BB[us | 5]
    hasq = x
    while x:
        f = x.bit_length() - 1
        x ^= BIT[f]
        a = DA[f][DM[f] & occ] | FT[f][FM[f] & occ] | RT[f][RM[f] & occ]
        n = popc(a & safe) - 13
        mg += n
        eg += 3 * n
        a &= zone
        if a:
            un += 4 * popc(a)
    if un:
        dg = un * un // 4
        if dg > 260:
            dg = 260
        if not hasq:
            dg //= 3
        mg += dg
    a = pa & (opp ^ oppp)
    if a:
        n = popc(a)
        mg += 28 * n
        eg += 22 * n
    a = SHIELD[us][BB[us | 6].bit_length() - 1] & ownp
    if a:
        mg += 9 * popc(a)
    return mg, eg


def evaluate(us, h, s, a, b):
    v = EC.get(h)
    if v is not None:
        return v
    mg = ((s + 0x8000) & 0xFFFF) - 0x8000
    s = (s - mg) >> 16
    eg = ((s + 0x8000) & 0xFFFF) - 0x8000
    ph = (s - eg) >> 16
    if ph > 24:
        ph = 24
    wp = BB[1]
    bp = BB[9]
    pc = PC.get((wp, bp))
    if pc is None:
        pc = PC[(wp, bp)] = pawn_eval(wp, bp)
    pm, pe, wa, ba, wpass, bpass = pc
    mat = eg
    mg += pm
    eg += pe
    if ph > 6:
        v = (mg * ph + eg * (24 - ph)) // 24
        if us:
            v = -v
        if v - 230 >= b or v + 230 <= a:
            return v
    w = BB[0]
    bl = BB[8]
    occ = w | bl
    wk = BB[6].bit_length() - 1
    bk = BB[14].bit_length() - 1
    m1, e1 = side_eval(0, w, bl, wp, bp, wa, ba, occ, bk)
    m2, e2 = side_eval(8, bl, w, bp, wp, ba, wa, occ, wk)
    mg += m1 - m2
    eg += e1 - e2
    for q, r in wpass:
        k = PK[r]
        if k:
            eg += k * (4 * DIST[bk][q + 8] - 2 * DIST[wk][q + 8])
            if occ & BIT[q + 8]:
                eg -= 4 * k
    for q, r in bpass:
        k = PK[r]
        if k:
            eg -= k * (4 * DIST[wk][q - 8] - 2 * DIST[bk][q - 8])
            if occ & BIT[q - 8]:
                eg += 4 * k
    v = (mg * ph + eg * (24 - ph)) // 24
    if ph <= 10:
        if v > 0:
            if not wp and mat < 400:
                v //= 6
            elif not bp and mat > 400:
                v += 10 * CDIST[bk] + 8 * (7 - DIST[wk][bk])
        elif v < 0:
            if not bp and mat > -400:
                v = -(-v // 6)
            elif not wp and mat < -400:
                v -= 10 * CDIST[wk] + 8 * (7 - DIST[wk][bk])
    if us:
        v = -v
    v += 10
    EC[h] = v
    return v


# ---------------------------------------------------------------- search
def qs(a, b, us, ep, cr, h, s):
    global N
    N += 1
    if not N & 15 and clock() > STOP:
        raise Timeout
    e = TT.get(h)
    if e is not None:
        v = e[2]
        if -MB < v < MB:
            fl = e[1]
            if fl == 0 or (fl == 1 and v >= b) or (fl == 2 and v <= a):
                return v
    st = evaluate(us, h, s, a, b)
    if st >= b:
        return st
    best = st
    if st > a:
        a = st
    them = us ^ 8
    kb = us | 6
    for x in gen_caps(us, ep):
        m = x & 0x7FFF
        t = (m >> 6) & 63
        if not m >> 12:
            vc = VAL[B[t] & 7]
            if st + vc + 130 <= a:
                if st + vc + 130 > best:
                    best = st + vc + 130
                continue
            if VAL[B[m & 63] & 7] > vc + 50 and attacked(t, them):
                continue
        elif (m >> 12) == 2:
            continue
        nep, ncr, nh, ns, c = make(m, us, ep, cr, h, s)
        if attacked(BB[kb].bit_length() - 1, them):
            unmake(m, us, ep, c)
            continue
        v = -qs(-b, -a, them, nep, ncr, nh, ns)
        unmake(m, us, ep, c)
        if v > best:
            best = v
            if v > a:
                a = v
                if v >= b:
                    return v
    return best


LMP = [0, 7, 13, 22]


def search(d, a, b, ply, us, ep, cr, h, s, hm, chk, nullok):
    global N
    if chk and ply < XL:
        d += 1
    if d <= 0 or ply > 100:
        return qs(a, b, us, ep, cr, h, s)
    N += 1
    if not N & 15 and clock() > STOP:
        raise Timeout
    pv = b - a > 1
    ttm = 0
    e = TT.get(h)
    if e is not None:
        ttm = e[3]
        if e[0] >= d and not pv:
            v = e[2]
            if v > MB:
                v -= ply
            elif v < -MB:
                v += ply
            fl = e[1]
            if fl == 0 or (fl == 1 and v >= b) or (fl == 2 and v <= a):
                return v
    them = us ^ 8
    ev = 0
    fut = False
    if not chk:
        ev = evaluate(us, h, s, a, b)
        if not pv and -MB < b < MB:
            if d <= 4 and ev - 85 * d >= b:
                return ev
            if d <= 2 and ev + 220 * d <= a:
                v = qs(a, b, us, ep, cr, h, s)
                if v <= a:
                    return v
            if nullok and d >= 3 and ev >= b and \
                    BB[us] ^ BB[us | 1] ^ BB[us | 6]:
                nh = h ^ ZSIDE ^ ZE[ep]
                if nh not in PATH:
                    nd = d - 3 - d // 4
                    if ev - b > 200:
                        nd -= 1
                    PATH.add(h)
                    if nd <= 0:
                        v = -qs(-b, 1 - b, them, 0, cr, nh, s)
                    else:
                        v = -search(nd, -b, 1 - b, ply + 1, them, 0, cr, nh,
                                    s, hm + 1, False, False)
                    PATH.discard(h)
                    if v >= b:
                        return b if v > MB else v
        fut = d <= 3 and not pv and ev + 60 + 95 * d <= a
    if not ttm and d >= 4:
        d -= 1
    PATH.add(h)
    a0 = a
    best = -INF
    bm = 0
    n = 0
    tried = []
    bad = []
    kl = KILL[ply]
    k1, k2 = kl
    kb = us | 6
    st = 0
    while st < 4:
        if st == 0:
            lst = (ttm,) if ttm else ()
        elif st == 1:
            lst = gen_caps(us, ep)
        elif st == 2:
            if fut and n:
                st += 1
                continue
            lst = gen_quiets(us, cr, chk, k1, k2)
        else:
            lst = bad
        for x in lst:
            m = x & 0x7FFF
            if st:
                if m == ttm:
                    continue
                if st == 1:
                    if not m >> 12:
                        t = (m >> 6) & 63
                        if VAL[B[m & 63] & 7] > VAL[B[t] & 7] + 50 \
                                and attacked(t, them):
                            bad.append(m)
                            continue
                elif st == 2:
                    if n and not chk and not pv and d <= 3 and best > -MB:
                        if fut or n >= LMP[d]:
                            break
                elif n and d <= 2 and not pv and not chk and best > -MB:
                    break
            nep, ncr, nh, ns, c = make(m, us, ep, cr, h, s)
            if attacked(BB[kb].bit_length() - 1, them):
                unmake(m, us, ep, c)
                continue
            n += 1
            gch = attacked(BB[them | 6].bit_length() - 1, us)
            t = (m >> 6) & 63
            quiet = not c and not m >> 12
            nhm = 0 if c or B[t] & 7 == 1 or m >> 12 else hm + 1
            if nh in PATH or (nhm >= 100 and not gch):
                v = 0
            else:
                nd = d - 1
                if n == 1:
                    if nd <= 0 and not gch:
                        v = -qs(-b, -a, them, nep, ncr, nh, ns)
                    else:
                        v = -search(nd, -b, -a, ply + 1, them, nep, ncr, nh,
                                    ns, nhm, gch, True)
                else:
                    r = 0
                    if d >= 3 and n > 3 and st >= 2 and not chk and not gch:
                        r = LMR[d if d < 63 else 63][n if n < 63 else 63]
                        if pv or m == k1 or m == k2:
                            r -= 1
                        if r > nd - 1:
                            r = nd - 1
                        if r < 0:
                            r = 0
                    if nd <= 0 and not gch:
                        v = -qs(-a - 1, -a, them, nep, ncr, nh, ns)
                    else:
                        v = -search(nd - r, -a - 1, -a, ply + 1, them, nep,
                                    ncr, nh, ns, nhm, gch, True)
                        if r and v > a:
                            v = -search(nd, -a - 1, -a, ply + 1, them, nep,
                                        ncr, nh, ns, nhm, gch, True)
                    if a < v < b and pv:
                        if nd <= 0 and not gch:
                            v = -qs(-b, -a, them, nep, ncr, nh, ns)
                        else:
                            v = -search(nd, -b, -a, ply + 1, them, nep, ncr,
                                        nh, ns, nhm, gch, True)
            unmake(m, us, ep, c)
            if v > best:
                best = v
                if v > a:
                    bm = m
                    a = v
                    if v >= b:
                        if quiet:
                            if kl[0] != m:
                                kl[1] = kl[0]
                                kl[0] = m
                            HIST[(B[m & 63] << 6) | t] += d * d
                            for y in tried:
                                HIST[(B[y & 63] << 6) | (y >> 6)] -= d
                        st = 9
                        break
            if quiet:
                tried.append(m)
        st += 1
    PATH.discard(h)
    if not n:
        return ply - MATE if chk else 0
    v = best
    if v > MB:
        v += ply
    elif v < -MB:
        v -= ply
    TT[h] = (d, 1 if best >= b else (0 if best > a0 else 2), v, bm or ttm)
    return best


# ---------------------------------------------------------------- interface
def board_key(board):
    h = 0
    for c, col in ((0, chess.WHITE), (8, chess.BLACK)):
        for k in range(1, 7):
            zz = Z[c | k]
            x = board.pieces_mask(k, col)
            while x:
                q = x.bit_length() - 1
                x ^= BIT[q]
                h ^= zz[q]
    r = board.clean_castling_rights()
    cr = ((1 if r & BIT[7] else 0) | (2 if r & BIT[0] else 0)
          | (4 if r & BIT[63] else 0) | (8 if r & BIT[56] else 0))
    # ZC[0] acts as the base value, matching the incremental updates
    h ^= ZC[cr]
    ep = 0
    us = 0 if board.turn == chess.WHITE else 8
    if us:
        h ^= ZSIDE
    if board.ep_square is not None:
        q = board.ep_square
        if PATT[us ^ 8][q] & board.pieces_mask(chess.PAWN, board.turn):
            ep = q
            h ^= ZE[q]
    return h, us, ep, cr


def think(board, legal, res):
    global N, XL
    for i in range(64):
        B[i] = 0
    for i in range(16):
        BB[i] = 0
    s = 0
    for c, col in ((0, chess.WHITE), (8, chess.BLACK)):
        for k in range(1, 7):
            p = c | k
            x = board.pieces_mask(k, col)
            BB[p] = x
            BB[c] |= x
            while x:
                q = x.bit_length() - 1
                x ^= BIT[q]
                B[q] = p
                s += P[p][q]
    h, us, ep, cr = board_key(board)
    hm = board.halfmove_clock
    if len(TT) > 350000:
        TT.clear()
    if len(EC) > 350000:
        EC.clear()
    if len(PC) > 60000:
        PC.clear()
    for i in range(1024):
        HIST[i] = int(HIST[i] / 4)
    for kl in KILL:
        kl[0] = kl[1] = 0
    PATH.clear()
    PATH.add(h)
    for _ in range(min(hm, len(board.move_stack), 100)):
        board.pop()
        PATH.add(board_key(board)[0])

    e = TT.get(h)
    ttm = e[3] if e is not None else 0
    order = []
    for mv in legal:
        m = mv.from_square | (mv.to_square << 6) | ((mv.promotion or 0) << 12)
        f, t = m & 63, mv.to_square
        if m == ttm:
            k = 1 << 40
        elif B[t] or m >> 12:
            k = (1 << 30) + (B[t] & 7) * 8 - (B[f] & 7) + (m >> 12) * 8
        else:
            pp = P[B[f]]
            dl = ((pp[t] - pp[f] + 0x8000) & 0xFFFF) - 0x8000
            k = HIST[(B[f] << 6) | t] * 64 + (-dl if us else dl)
        order.append((k, m))
    order.sort(reverse=True)
    moves = [m for _, m in order]
    res[0] = moves[0]
    them = us ^ 8
    N = 0
    prev = 0
    for depth in range(1, 60):
        XL = 2 * depth + 6
        if depth >= 4 and abs(prev) < MB:
            a, b = prev - 35, prev + 35
        else:
            a, b = -INF, INF
        while True:
            best = -INF
            bm = 0
            al = a
            for i, m in enumerate(moves):
                nep, ncr, nh, ns, c = make(m, us, ep, cr, h, s)
                gch = attacked(BB[them | 6].bit_length() - 1, us)
                quiet = not c and not m >> 12
                pm = B[(m >> 6) & 63] & 7 == 1
                nhm = 0 if pm or not quiet else hm + 1
                if nh in PATH or (nhm >= 100 and not gch):
                    v = 0
                elif i == 0:
                    v = -search(depth - 1, -b, -al, 1, them, nep, ncr, nh,
                                ns, nhm, gch, True)
                else:
                    r = 0
                    if depth >= 3 and i > 3 and quiet and not gch:
                        r = 2 if depth >= 5 and i > 12 else 1
                    v = -search(depth - 1 - r, -al - 1, -al, 1, them, nep,
                                ncr, nh, ns, nhm, gch, True)
                    if r and v > al:
                        v = -search(depth - 1, -al - 1, -al, 1, them, nep,
                                    ncr, nh, ns, nhm, gch, True)
                    if al < v < b:
                        v = -search(depth - 1, -b, -al, 1, them, nep, ncr,
                                    nh, ns, nhm, gch, True)
                unmake(m, us, ep, c)
                if v > best:
                    best = v
                    bm = m
                    if v > al:
                        al = v
                        res[0] = m
                        if v >= b:
                            break
            if best <= a and a > -INF:
                a = -INF
                continue
            moves.remove(bm)
            moves.insert(0, bm)
            if best >= b and b < INF:
                b = INF
                continue
            break
        prev = best
        TT[h] = (depth, 0, best, bm)
        if abs(best) > MB and depth > MATE - abs(best):
            break


def choose(board, seconds):
    global STOP
    t0 = clock()
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    STOP = t0 + seconds * 0.75
    res = [None]
    was = gc.isenabled()
    gc.disable()
    try:
        think(board, legal, res)
    except Timeout:
        pass
    except Exception:
        pass
    finally:
        if was:
            gc.enable()
    m = res[0]
    if m is not None:
        mv = chess.Move(m & 63, (m >> 6) & 63, (m >> 12) or None)
        if mv in legal:
            return mv
    return legal[0]