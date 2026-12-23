import gc
import math
import random
import time

import chess

gc.disable()  # avoid long collector pauses while on the clock
now = time.perf_counter

# ---------------------------------------------------------------- tables
_MGV = (0, 82, 337, 365, 477, 1025, 0)
_EGV = (0, 94, 281, 297, 512, 936, 0)
_MG = [None, [
    0,0,0,0,0,0,0,0, 98,134,61,95,68,126,34,-11, -6,7,26,31,65,56,25,-20,
    -14,13,6,21,23,12,17,-23, -27,-2,-5,12,17,6,10,-25, -26,-4,-4,-10,3,3,33,-12,
    -35,-1,-20,-23,-15,24,38,-22, 0,0,0,0,0,0,0,0], [
    -167,-89,-34,-49,61,-97,-15,-107, -73,-41,72,36,23,62,7,-17,
    -47,60,37,65,84,129,73,44, -9,17,19,53,37,69,18,22,
    -13,4,16,13,28,19,21,-8, -23,-9,12,10,19,17,25,-16,
    -29,-53,-12,-3,-1,18,-14,-19, -105,-21,-58,-33,-17,-28,-19,-23], [
    -29,4,-82,-37,-25,-42,7,-8, -26,16,-18,-13,30,59,18,-47,
    -16,37,43,40,35,50,37,-2, -4,5,19,50,37,37,7,-2,
    -6,13,13,26,34,12,10,4, 0,15,15,15,14,27,18,10,
    4,15,16,0,7,21,33,1, -33,-3,-14,-21,-13,-12,-39,-21], [
    32,42,32,51,63,9,31,43, 27,32,58,62,80,67,26,44,
    -5,19,26,36,17,45,61,16, -24,-11,7,26,24,35,-8,-20,
    -36,-26,-12,-1,9,-7,6,-23, -45,-25,-16,-17,3,0,-5,-33,
    -44,-16,-20,-9,-1,11,-6,-71, -19,-13,1,17,16,7,-37,-26], [
    -28,0,29,12,59,44,43,45, -24,-39,-5,1,-16,57,28,54,
    -13,-17,7,8,29,56,47,57, -27,-27,-16,-16,-1,17,-2,1,
    -9,-26,-9,-10,-2,-4,3,-3, -14,2,-11,-2,-5,2,14,5,
    -35,-8,11,2,8,15,-3,1, -1,-18,-9,10,-15,-25,-31,-50], [
    -65,23,16,-15,-56,-34,2,13, 29,-1,-20,-7,-8,-4,-38,-29,
    -9,24,2,-16,-20,6,22,-22, -17,-20,-12,-27,-30,-25,-14,-36,
    -49,-1,-27,-39,-46,-44,-33,-51, -14,-14,-22,-46,-44,-30,-15,-27,
    1,7,-8,-64,-43,-16,9,8, -15,36,12,-54,8,-28,24,14]]
_EG = [None, [
    0,0,0,0,0,0,0,0, 178,173,158,134,147,132,165,187, 94,100,85,67,56,53,82,84,
    32,24,13,5,-2,4,17,17, 13,9,-3,-7,-7,-8,3,-1, 4,7,-6,1,0,-5,-1,-8,
    13,8,8,10,13,0,2,-7, 0,0,0,0,0,0,0,0], [
    -58,-38,-13,-28,-31,-27,-63,-99, -25,-8,-25,-2,-9,-25,-24,-52,
    -24,-20,10,9,-1,-9,-19,-41, -17,3,22,22,22,11,8,-18,
    -18,-6,16,25,16,17,4,-18, -23,-3,-1,15,10,-3,-20,-22,
    -42,-20,-10,-5,-2,-20,-23,-44, -29,-51,-23,-15,-22,-18,-50,-64], [
    -14,-21,-11,-8,-7,-9,-17,-24, -8,-4,7,-12,-3,-13,-4,-14,
    2,-8,0,-1,-2,6,0,4, -3,9,12,9,14,10,3,2,
    -6,3,13,19,7,10,-3,-9, -12,-3,8,10,13,3,-7,-15,
    -14,-18,-7,-1,4,-9,-15,-27, -23,-9,-23,-5,-9,-16,-5,-17], [
    13,10,18,15,12,12,8,5, 11,13,13,11,-3,3,8,3,
    7,7,7,5,4,-3,-5,-3, 4,3,13,1,2,1,-1,2,
    3,5,8,4,-5,-6,-8,-11, -4,0,-5,-1,-7,-12,-8,-16,
    -6,-6,0,2,-9,-9,-11,-3, -9,2,3,-1,-5,-13,4,-20], [
    -9,22,22,27,27,19,10,20, -17,20,32,41,58,25,30,0,
    -20,6,9,49,47,35,19,9, 3,22,24,45,57,40,57,36,
    -18,28,19,47,31,34,39,23, -16,-27,15,6,9,17,10,5,
    -22,-23,-30,-16,-16,-23,-36,-32, -33,-28,-22,-43,-5,-32,-20,-41], [
    -74,-35,-18,-18,-11,15,4,-17, -12,17,14,17,17,38,23,11,
    10,17,23,15,20,45,44,13, -8,22,24,27,26,33,26,3,
    -18,-4,21,24,27,23,9,-11, -19,-3,11,21,23,16,7,-9,
    -27,-11,4,13,14,4,-5,-17, -53,-34,-21,-11,-28,-14,-24,-43]]


def _pk(mg, eg):
    return mg * 65536 + eg


# piece codes: white P..K = 1..6, black P..K = 7..12, empty 0
T = [[0] * 64 for _ in range(14)]
QP = [[0] * 64 for _ in range(14)]
for _t in range(1, 7):
    for _s in range(64):
        _i = _s ^ 56
        T[_t][_s] = _pk(_MGV[_t] + _MG[_t][_i], _EGV[_t] + _EG[_t][_i])
        T[_t + 6][_s] = -_pk(_MGV[_t] + _MG[_t][_s], _EGV[_t] + _EG[_t][_s])
        QP[_t][_s] = (_MG[_t][_i] + _EG[_t][_i]) // 2
        QP[_t + 6][_s] = (_MG[_t][_s] + _EG[_t][_s]) // 2

PH = [0, 0, 1, 1, 2, 4, 0, 0, 1, 1, 2, 4, 0, 0]
VT = [100, 100, 325, 335, 500, 950, 10000, 100, 325, 335, 500, 950, 10000, 100]
VO = [160, 160, 480, 496, 800, 1440, 3000, 160, 480, 496, 800, 1440, 3000, 160]

_r = random.Random(20240607)
Z = [[_r.getrandbits(62) for _ in range(64)] for _ in range(14)]
ZC = [_r.getrandbits(62) for _ in range(16)]
ZE = [_r.getrandbits(62) for _ in range(64)] + [0]
ZS = _r.getrandbits(62)

NA = list(chess.BB_KNIGHT_ATTACKS)
KA = list(chess.BB_KING_ATTACKS)
PA = [list(chess.BB_PAWN_ATTACKS[chess.WHITE]),
      list(chess.BB_PAWN_ATTACKS[chess.BLACK])]
DM = list(chess.BB_DIAG_MASKS)
DA = list(chess.BB_DIAG_ATTACKS)
RM = [chess.BB_FILE_MASKS[_s] | chess.BB_RANK_MASKS[_s] for _s in range(64)]
RA = []
for _s in range(64):
    _d = {}
    for _fm, _fa in chess.BB_FILE_ATTACKS[_s].items():
        for _rm, _ra in chess.BB_RANK_ATTACKS[_s].items():
            _d[_fm | _rm] = _fa | _ra
    RA.append(_d)
LINE = [DA[_s][0] | RA[_s][0] for _s in range(64)]

CM = [15] * 64
CM[4] = 12
CM[7] = 14
CM[0] = 13
CM[60] = 3
CM[63] = 11
CM[56] = 7

FULL = (1 << 64) - 1
FILES = [0x0101010101010101 << _f for _f in range(8)]
NOTA = FULL ^ FILES[0]
NOTH = FULL ^ FILES[7]
RANK = [0xFF << (8 * _i) for _i in range(8)]
ADJ = [(FILES[_f - 1] if _f else 0) | (FILES[_f + 1] if _f < 7 else 0)
       for _f in range(8)]
AHEAD = [[0] * 64, [0] * 64]
PASSM = [[0] * 64, [0] * 64]
SHIELD = [[0] * 64, [0] * 64]
for _s in range(64):
    _f, _rk = _s & 7, _s >> 3
    _up = sum(RANK[_i] for _i in range(_rk + 1, 8))
    _dn = sum(RANK[_i] for _i in range(0, _rk))
    AHEAD[0][_s] = _up & FILES[_f]
    AHEAD[1][_s] = _dn & FILES[_f]
    PASSM[0][_s] = _up & (FILES[_f] | ADJ[_f])
    PASSM[1][_s] = _dn & (FILES[_f] | ADJ[_f])
    _near = FILES[_f] | ADJ[_f]
    SHIELD[0][_s] = _near & sum(RANK[_i] for _i in range(_rk + 1, min(8, _rk + 3)))
    SHIELD[1][_s] = _near & sum(RANK[_i] for _i in range(max(0, _rk - 2), _rk))
DIST = [[max(abs((_a & 7) - (_b & 7)), abs((_a >> 3) - (_b >> 3)))
         for _b in range(64)] for _a in range(64)]
CDIST = [max(3 - (_s & 7), (_s & 7) - 4) + max(3 - (_s >> 3), (_s >> 3) - 4)
         for _s in range(64)]
DARK = sum(1 << _s for _s in range(64) if ((_s & 7) + (_s >> 3)) % 2 == 0)

if hasattr(int, "bit_count"):
    popc = int.bit_count
else:
    def popc(x):
        return bin(x).count("1")

MOBN = [_pk(4 * (_i - 4), 4 * (_i - 4)) for _i in range(9)]
MOBB = [_pk(4 * (_i - 6), 4 * (_i - 6)) for _i in range(15)]
MOBR = [_pk(2 * (_i - 7), 4 * (_i - 7)) for _i in range(16)]
MOBQ = [_pk(1 * (_i - 13), 2 * (_i - 13)) for _i in range(30)]
KD = [_pk(min(300, _i * _i * 6 // 5), 0) for _i in range(100)]
SHB = [_pk(9 * min(_i, 3), 0) for _i in range(10)]
PASS_MG = (0, 0, 3, 8, 20, 40, 60, 0)
PASS_EG = (0, 8, 12, 25, 45, 75, 110, 0)
BPAIR = _pk(25, 45)
SEMI = _pk(13, 6)
OPEN = _pk(14, 4)

LMR = [[0] * 128 for _ in range(64)]
for _d in range(1, 64):
    for _c in range(1, 128):
        LMR[_d][_c] = int(0.5 + math.log(_d) * math.log(_c) / 2.0)
LMP = (0, 6, 11, 19, 30)

INF = 32000
MATE = 30000
MB = 29000

# ---------------------------------------------------------------- state
B = [0] * 64
BB = [0] * 14
OC = [0, 0]
TT = {}
EC = {}
PC = {}
PATH = set()
HH = [[0] * 64 for _ in range(14)]
K1 = [0] * 256
K2 = [0] * 256
NODES = 0
DEAD = 0.0
ROOTBEST = 0


class Stop(Exception):
    pass


# ---------------------------------------------------------------- basics
def attacked(sq, by):
    o = 6 * by
    if NA[sq] & BB[o + 2] or PA[1 - by][sq] & BB[o + 1] or KA[sq] & BB[o + 6]:
        return True
    q = BB[o + 5]
    ln = LINE[sq]
    x = BB[o + 3] | q
    if x & ln and DA[sq][DM[sq] & (OC[0] | OC[1])] & x:
        return True
    x = BB[o + 4] | q
    if x & ln and RA[sq][RM[sq] & (OC[0] | OC[1])] & x:
        return True
    return False


def make(m, side, key, S, ph, ep, cr):
    fr = m & 63
    to = (m >> 6) & 63
    p = B[fr]
    c = B[to]
    zp = Z[p]
    tp = T[p]
    key ^= ZS ^ ZE[ep] ^ zp[fr] ^ zp[to]
    S += tp[to] - tp[fr]
    tb = 1 << to
    x = tb | (1 << fr)
    BB[p] ^= x
    OC[side] ^= x
    B[fr] = 0
    B[to] = p
    nep = 64
    if c:
        BB[c] ^= tb
        OC[1 - side] ^= tb
        key ^= Z[c][to]
        S -= T[c][to]
        ph -= PH[c]
    if p == 1 or p == 7:
        if to == ep:
            cs = to - 8 + 16 * side
            cp = 7 - 6 * side
            B[cs] = 0
            x = 1 << cs
            BB[cp] ^= x
            OC[1 - side] ^= x
            key ^= Z[cp][cs]
            S -= T[cp][cs]
            c = 13
        elif m >> 12:
            q = p + (m >> 12) - 1
            BB[p] ^= tb
            BB[q] ^= tb
            B[to] = q
            key ^= zp[to] ^ Z[q][to]
            S += T[q][to] - tp[to]
            ph += PH[q]
        elif to - fr == 16 or fr - to == 16:
            mid = (fr + to) >> 1
            if PA[side][mid] & BB[7 - 6 * side]:
                nep = mid
    elif p == 6 or p == 12:
        d = to - fr
        if d == 2 or d == -2:
            if d == 2:
                rf = to + 1
                rt = to - 1
            else:
                rf = to - 2
                rt = to + 1
            r = p - 2
            x = (1 << rf) | (1 << rt)
            B[rf] = 0
            B[rt] = r
            BB[r] ^= x
            OC[side] ^= x
            key ^= Z[r][rf] ^ Z[r][rt]
            S += T[r][rt] - T[r][rf]
    if cr:
        n = cr & CM[fr] & CM[to]
        if n != cr:
            key ^= ZC[cr] ^ ZC[n]
            cr = n
    return key ^ ZE[nep], S, ph, nep, cr, c


def unmake(m, side, c):
    fr = m & 63
    to = (m >> 6) & 63
    p = B[to]
    tb = 1 << to
    if m >> 12:
        BB[p] ^= tb
        p = 1 + 6 * side
        BB[p] ^= tb
    x = tb | (1 << fr)
    BB[p] ^= x
    OC[side] ^= x
    B[fr] = p
    if c == 13:
        B[to] = 0
        cs = to - 8 + 16 * side
        cp = 7 - 6 * side
        B[cs] = cp
        x = 1 << cs
        BB[cp] ^= x
        OC[1 - side] ^= x
    else:
        B[to] = c
        if c:
            BB[c] ^= tb
            OC[1 - side] ^= tb
        elif p == 6 or p == 12:
            d = to - fr
            if d == 2 or d == -2:
                if d == 2:
                    rf = to + 1
                    rt = to - 1
                else:
                    rf = to - 2
                    rt = to + 1
                r = p - 2
                x = (1 << rf) | (1 << rt)
                B[rt] = 0
                B[rf] = r
                BB[r] ^= x
                OC[side] ^= x


def gen_caps(side, ep):
    out = []
    own = OC[side]
    en = OC[1 - side]
    occ = own | en
    o = 6 * side
    P = BB[o + 1]
    tgt = en | (1 << ep) if ep < 64 else en
    if side == 0:
        groups = ((((P & NOTA) << 7) & tgt, 7), (((P & NOTH) << 9) & tgt, 9),
                  (((P & RANK[6]) << 8) & ~occ, 8))
    else:
        groups = ((((P & NOTA) >> 9) & tgt, -9), (((P & NOTH) >> 7) & tgt, -7),
                  (((P & RANK[1]) >> 8) & ~occ, -8))
    for x, d in groups:
        while x:
            l = x & -x
            x ^= l
            to = l.bit_length() - 1
            m = (to - d) | (to << 6)
            if to > 55 or to < 8:
                out.append(((1400 + VO[B[to]]) << 16) | m | 20480)
            else:
                out.append(((VO[B[to]] - 1) << 16) | m)
    x = own ^ P
    while x:
        l = x & -x
        x ^= l
        fr = l.bit_length() - 1
        t = B[fr] - o
        if t == 2:
            a = NA[fr] & en
        elif t == 3:
            a = DA[fr][DM[fr] & occ] & en
        elif t == 4:
            a = RA[fr][RM[fr] & occ] & en
        elif t == 5:
            a = (DA[fr][DM[fr] & occ] | RA[fr][RM[fr] & occ]) & en
        else:
            a = KA[fr] & en
        while a:
            l = a & -a
            a ^= l
            to = l.bit_length() - 1
            out.append(((VO[B[to]] - t) << 16) | fr | (to << 6))
    return out


def gen_quiets(side, cr, inchk, k1, k2):
    out = []
    own = OC[side]
    occ = own | OC[1 - side]
    emp = FULL ^ occ
    o = 6 * side
    P = BB[o + 1]
    if side == 0:
        s = (P << 8) & emp
        d = ((s & RANK[2]) << 8) & emp
        s &= ~RANK[7]
        groups = ((s, 8), (d, 16))
    else:
        s = (P >> 8) & emp
        d = ((s & RANK[5]) >> 8) & emp
        s &= ~RANK[0]
        groups = ((s, -8), (d, -16))
    h = HH[o + 1]
    q = QP[o + 1]
    for x, d in groups:
        while x:
            l = x & -x
            x ^= l
            to = l.bit_length() - 1
            fr = to - d
            m = fr | (to << 6)
            sc = h[to] + q[to] - q[fr]
            if m == k1 or m == k2:
                sc += 100000
            out.append((sc << 16) | m)
    x = own ^ P
    while x:
        l = x & -x
        x ^= l
        fr = l.bit_length() - 1
        p = B[fr]
        t = p - o
        if t == 2:
            a = NA[fr] & emp
        elif t == 3:
            a = DA[fr][DM[fr] & occ] & emp
        elif t == 4:
            a = RA[fr][RM[fr] & occ] & emp
        elif t == 5:
            a = (DA[fr][DM[fr] & occ] | RA[fr][RM[fr] & occ]) & emp
        else:
            a = KA[fr] & emp
        h = HH[p]
        q = QP[p]
        b = q[fr]
        while a:
            l = a & -a
            a ^= l
            to = l.bit_length() - 1
            m = fr | (to << 6)
            sc = h[to] + q[to] - b
            if m == k1 or m == k2:
                sc += 100000
            out.append((sc << 16) | m)
    if cr and not inchk:
        if side == 0:
            if cr & 1 and not occ & 0x60 and not attacked(5, 1):
                out.append((60 << 16) | 4 | (6 << 6))
            if cr & 2 and not occ & 0x0E and not attacked(3, 1):
                out.append((40 << 16) | 4 | (2 << 6))
        else:
            if cr & 4 and not occ & (0x60 << 56) and not attacked(61, 0):
                out.append((60 << 16) | 60 | (62 << 6))
            if cr & 8 and not occ & (0x0E << 56) and not attacked(59, 0):
                out.append((40 << 16) | 60 | (58 << 6))
    return out


def see(fr, to, side):
    occ = (OC[0] | OC[1]) ^ (1 << fr)
    gain = [VT[B[to]]]
    av = VT[B[fr]]
    qq = BB[5] | BB[11]
    bq = BB[3] | BB[9] | qq
    rq = BB[4] | BB[10] | qq
    att = ((NA[to] & (BB[2] | BB[8])) | (PA[1][to] & BB[1]) |
           (PA[0][to] & BB[7]) | (KA[to] & (BB[6] | BB[12])))
    da = DA[to]
    dm = DM[to]
    ra = RA[to]
    rm = RM[to]
    s = 1 - side
    while True:
        a = (att | (da[dm & occ] & bq) | (ra[rm & occ] & rq)) & occ & OC[s]
        if not a:
            break
        o = 6 * s
        x = 0
        t = 0
        for t in (1, 2, 3, 4, 5, 6):
            x = a & BB[o + t]
            if x:
                break
        gain.append(av - gain[-1])
        av = VT[t]
        occ ^= x & -x
        s = 1 - s
    i = len(gain) - 1
    while i:
        if gain[i] > -gain[i - 1]:
            gain[i - 1] = -gain[i]
        i -= 1
    return gain[0]


# ---------------------------------------------------------------- evaluation
def pawn_eval(wp, bp):
    wa = ((wp & NOTA) << 7) | ((wp & NOTH) << 9)
    ba = ((bp & NOTA) >> 9) | ((bp & NOTH) >> 7)
    tot = 0
    passers = []
    for side in (0, 1):
        own, opp, oa = (wp, bp, wa) if side == 0 else (bp, wp, ba)
        mg = eg = 0
        x = own
        while x:
            l = x & -x
            x ^= l
            sq = l.bit_length() - 1
            f = sq & 7
            r = sq >> 3
            if side:
                r = 7 - r
            if not own & ADJ[f]:
                mg -= 11
                eg -= 13
            elif oa & l:
                mg += 7 + r
                eg += 4 + r
            if own & AHEAD[side][sq]:
                mg -= 7
                eg -= 18
            elif not opp & PASSM[side][sq]:
                mg += PASS_MG[r]
                eg += PASS_EG[r]
                if oa & l:
                    eg += 4 * r
                passers.append((side, sq, r))
        if side:
            tot -= _pk(mg, eg)
        else:
            tot += _pk(mg, eg)
    return tot, wa, ba, passers


def evaluate(side, S, ph, key, alpha, beta):
    e = EC.get(key)
    if e is not None:
        return e
    wp = BB[1]
    bp = BB[7]
    pk = wp | (bp << 64)
    pe = PC.get(pk)
    if pe is None:
        pe = PC[pk] = pawn_eval(wp, bp)
    S += pe[0]
    p = ph if ph < 24 else 24
    if ph > 6:
        eg = ((S + 32768) & 65535) - 32768
        v = (((S - eg) >> 16) * p + eg * (24 - p)) // 24
        if side:
            v = -v
        if v - 230 >= beta or v + 230 <= alpha:
            return v
    elif ph <= 1 and not pk:
        EC[key] = 0
        return 0
    occ = OC[0] | OC[1]
    wk = BB[6].bit_length() - 1
    bk = BB[12].bit_length() - 1
    for s in (0, 1):
        o = 6 * s
        if s == 0:
            area = FULL ^ (OC[0] | pe[2])
            zone = KA[bk]
            own = wp
            opp = bp
            k = wk
        else:
            area = FULL ^ (OC[1] | pe[1])
            zone = KA[wk]
            own = bp
            opp = wp
            k = bk
        t = SHB[popc(SHIELD[s][k] & own)]
        n = u = 0
        x = BB[o + 2]
        while x:
            l = x & -x
            x ^= l
            a = NA[l.bit_length() - 1]
            t += MOBN[popc(a & area)]
            if a & zone:
                n += 1
                u += 2
        x = BB[o + 3]
        if x & (x - 1):
            t += BPAIR
        while x:
            l = x & -x
            x ^= l
            sq = l.bit_length() - 1
            a = DA[sq][DM[sq] & occ]
            t += MOBB[popc(a & area)]
            if a & zone:
                n += 1
                u += 2
        x = BB[o + 4]
        while x:
            l = x & -x
            x ^= l
            sq = l.bit_length() - 1
            a = RA[sq][RM[sq] & occ]
            t += MOBR[popc(a & area)]
            if a & zone:
                n += 1
                u += 3
            f = FILES[sq & 7]
            if not f & own:
                t += SEMI
                if not f & opp:
                    t += OPEN
        x = BB[o + 5]
        while x:
            l = x & -x
            x ^= l
            sq = l.bit_length() - 1
            a = DA[sq][DM[sq] & occ] | RA[sq][RM[sq] & occ]
            t += MOBQ[popc(a & area)]
            if a & zone:
                n += 1
                u += 5
        if n > 1:
            t += KD[u]
        if s:
            S -= t
        else:
            S += t
    for s, sq, r in pe[3]:
        if r >= 3:
            if s == 0:
                st = sq + 8
                d = DIST[bk][st] * 5 - DIST[wk][st] * 3
            else:
                st = sq - 8
                d = DIST[wk][st] * 5 - DIST[bk][st] * 3
            d *= r - 2
            if (occ >> st) & 1:
                d -= PASS_EG[r] // 2
            if s:
                S -= d
            else:
                S += d
    eg = ((S + 32768) & 65535) - 32768
    v = (((S - eg) >> 16) * p + eg * (24 - p)) // 24
    if ph <= 10 and v:
        if v > 0:
            w, lo, wpw, lpw, lk = 0, 6, wp, bp, bk
        else:
            w, lo, wpw, lpw, lk = 6, 0, bp, wp, wk
        if not wpw:
            df = (3 * (popc(BB[w + 2] | BB[w + 3]) - popc(BB[lo + 2] | BB[lo + 3]))
                  + 5 * (popc(BB[w + 4]) - popc(BB[lo + 4]))
                  + 9 * (popc(BB[w + 5]) - popc(BB[lo + 5])))
            if df <= 3:
                v = v // 8 if v > 0 else -(-v // 8)
        elif (ph == 2 and popc(BB[3]) == 1 and popc(BB[9]) == 1
              and bool(BB[3] & DARK) != bool(BB[9] & DARK)):
            v = v // 2 if v > 0 else -(-v // 2)
        if not lpw and (v > 300 or v < -300):
            md = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
            b = CDIST[lk] * 12 + (14 - md) * 5
            v += b if v > 0 else -b
    if side:
        v = -v
    v += 10
    EC[key] = v
    return v


# ---------------------------------------------------------------- search
def qs(alpha, beta, ply, side, key, S, ph, ep, cr, inchk):
    global NODES
    NODES += 1
    if not NODES & 15 and now() > DEAD:
        raise Stop
    e = TT.get(key)
    if e is not None:
        s = e[2]
        if s > MB:
            s -= ply
        elif s < -MB:
            s += ply
        f = e[1]
        if f == 0 or (f == 1 and s >= beta) or (f == 2 and s <= alpha):
            return s
    if ply > 90:
        return evaluate(side, S, ph, key, alpha, beta)
    xs = 1 - side
    if inchk:
        st = best = -MATE + ply
        lst = gen_caps(side, ep)
        lst = [x + (200000 << 16) for x in lst]
        lst += gen_quiets(side, cr, True, 0, 0)
    else:
        st = best = evaluate(side, S, ph, key, alpha, beta)
        if best >= beta:
            return best
        if best > alpha:
            alpha = best
        lst = gen_caps(side, ep)
    if not lst:
        return best
    lst.sort(reverse=True)
    ksq = BB[6 + 6 * side].bit_length() - 1
    line = LINE[ksq]
    xk = 12 - 6 * side
    for x in lst:
        m = x & 32767
        fr = m & 63
        to = (m >> 6) & 63
        if not inchk and m < 4096:
            vv = VT[B[to]]
            s = st + vv + 160
            if s <= alpha:
                if s > best:
                    best = s
                continue
            if VT[B[fr]] > vv + 20 and see(fr, to, side) < 0:
                continue
        nk, nS, nph, nep, ncr, c = make(m, side, key, S, ph, ep, cr)
        if ((inchk or c == 13 or fr == ksq or (line >> fr) & 1)
                and attacked(to if fr == ksq else ksq, xs)):
            unmake(m, side, c)
            continue
        chk = attacked(BB[xk].bit_length() - 1, side)
        s = -qs(-beta, -alpha, ply + 1, xs, nk, nS, nph, nep, ncr, chk)
        unmake(m, side, c)
        if s > best:
            best = s
            if s > alpha:
                alpha = s
                if s >= beta:
                    break
    return best


def search(depth, alpha, beta, ply, side, key, S, ph, ep, cr, hm, nul):
    global NODES
    if key in PATH or hm >= 100:
        return 0
    xs = 1 - side
    ksq = BB[6 + 6 * side].bit_length() - 1
    inchk = attacked(ksq, xs)
    if inchk and ply < 50:
        depth += 1
    if depth <= 0:
        return qs(alpha, beta, ply, side, key, S, ph, ep, cr, inchk)
    NODES += 1
    if not NODES & 15 and now() > DEAD:
        raise Stop
    if ply > 70:
        return evaluate(side, S, ph, key, alpha, beta)
    pv = beta - alpha > 1
    ttm = 0
    e = TT.get(key)
    if e is not None:
        ttm = e[3]
        if e[0] >= depth and not pv:
            s = e[2]
            if s > MB:
                s -= ply
            elif s < -MB:
                s += ply
            f = e[1]
            if f == 0 or (f == 1 and s >= beta) or (f == 2 and s <= alpha):
                return s
    fut = False
    if not inchk:
        ev = evaluate(side, S, ph, key, alpha, beta)
        if not pv and -MB < beta < MB:
            if depth <= 4 and ev - 85 * depth >= beta:
                return ev
            if depth <= 2 and ev + 220 * depth < alpha:
                s = qs(alpha, beta, ply, side, key, S, ph, ep, cr, False)
                if s <= alpha:
                    return s
            if (nul and depth >= 2 and ev >= beta
                    and OC[side] ^ BB[1 + 6 * side] ^ BB[6 + 6 * side]):
                r = 3 + depth // 4 + (1 if ev - beta > 200 else 0)
                s = -search(depth - r, -beta, -beta + 1, ply + 1, xs,
                            key ^ ZS ^ ZE[ep], S, ph, 64, cr, hm + 1, False)
                if s >= beta:
                    return s if s < MB else beta
        if depth <= 3 and ev + 70 + 95 * depth <= alpha and alpha > -MB:
            fut = True
    if not ttm and depth >= 4:
        depth -= 1

    PATH.add(key)
    best = -INF
    bm = 0
    a0 = alpha
    cnt = 0
    tried = []
    bad = []
    line = LINE[ksq]
    cut = False
    for stage in (0, 1, 2, 3):
        if stage == 0:
            if not ttm:
                continue
            lst = (ttm,)
        elif stage == 1:
            lst = gen_caps(side, ep)
            lst.sort(reverse=True)
        elif stage == 2:
            if fut and cnt and best > -MB:
                continue
            lst = gen_quiets(side, cr, inchk, K1[ply], K2[ply])
            lst.sort(reverse=True)
        else:
            lst = bad
        for x in lst:
            m = x & 32767
            fr = m & 63
            to = (m >> 6) & 63
            if stage:
                if m == ttm:
                    continue
                if stage == 1:
                    if (m < 4096 and VT[B[fr]] > VT[B[to]] + 20
                            and see(fr, to, side) < 0):
                        bad.append(m)
                        continue
                elif cnt and not inchk and best > -MB:
                    if stage == 2:
                        if fut or (not pv and depth <= 4 and cnt > LMP[depth]):
                            break
                    elif not pv and depth <= 2:
                        break
                isq = stage == 2
            else:
                isq = m < 4096 and not B[to]
            p = B[fr]
            nk, nS, nph, nep, ncr, c = make(m, side, key, S, ph, ep, cr)
            if ((inchk or c == 13 or fr == ksq or (line >> fr) & 1)
                    and attacked(to if fr == ksq else ksq, xs)):
                unmake(m, side, c)
                continue
            cnt += 1
            nh = 0 if (c or p == 1 or p == 7) else hm + 1
            nd = depth - 1
            if cnt == 1:
                s = -search(nd, -beta, -alpha, ply + 1, xs, nk, nS, nph,
                            nep, ncr, nh, True)
            else:
                r = 0
                if depth >= 3 and cnt > 3 and stage >= 2 and not inchk:
                    r = LMR[depth if depth < 63 else 63][cnt if cnt < 127 else 127]
                    if pv or x >= 6000000000:
                        r -= 1
                    if r > nd - 1:
                        r = nd - 1
                    if r < 0:
                        r = 0
                s = -search(nd - r, -alpha - 1, -alpha, ply + 1, xs, nk, nS,
                            nph, nep, ncr, nh, True)
                if r and s > alpha:
                    s = -search(nd, -alpha - 1, -alpha, ply + 1, xs, nk, nS,
                                nph, nep, ncr, nh, True)
                if pv and alpha < s < beta:
                    s = -search(nd, -beta, -alpha, ply + 1, xs, nk, nS,
                                nph, nep, ncr, nh, True)
            unmake(m, side, c)
            if s > best:
                best = s
                if s > alpha:
                    alpha = s
                    bm = m
                    if s >= beta:
                        if isq:
                            if K1[ply] != m:
                                K2[ply] = K1[ply]
                                K1[ply] = m
                            b = depth * depth
                            v = HH[p][to] + b
                            HH[p][to] = v if v < 4000 else 4000
                            for q, t in tried:
                                v = HH[q][t] - b
                                HH[q][t] = v if v > -4000 else -4000
                        cut = True
                        break
            if isq:
                tried.append((p, to))
        if cut:
            break
    PATH.discard(key)
    if not cnt:
        return -MATE + ply if inchk else 0
    s = best
    if s > MB:
        s += ply
    elif s < -MB:
        s -= ply
    TT[key] = (depth, 1 if best >= beta else (0 if best > a0 else 2), s, bm or ttm)
    return best


# ---------------------------------------------------------------- root
def setup(board):
    """Load a chess.Board into the engine state."""
    for i in range(64):
        B[i] = 0
    OC[0] = OC[1] = 0
    key = S = ph = 0
    for s in (0, 1):
        color = s == 0
        for t in range(1, 7):
            x = int(board.pieces_mask(t, color))
            p = t + 6 * s
            BB[p] = x
            OC[s] |= x
            while x:
                l = x & -x
                x ^= l
                sq = l.bit_length() - 1
                B[sq] = p
                key ^= Z[p][sq]
                S += T[p][sq]
                ph += PH[p]
    cr = 0
    if board.has_kingside_castling_rights(chess.WHITE):
        cr |= 1
    if board.has_queenside_castling_rights(chess.WHITE):
        cr |= 2
    if board.has_kingside_castling_rights(chess.BLACK):
        cr |= 4
    if board.has_queenside_castling_rights(chess.BLACK):
        cr |= 8
    side = 0 if board.turn == chess.WHITE else 1
    ep = 64
    if board.ep_square is not None:
        if PA[1 - side][board.ep_square] & BB[1 + 6 * side]:
            ep = board.ep_square
    # ZC[15] is the implicit base, so incremental updates stay consistent
    key ^= ZC[cr] ^ ZE[ep]
    if side:
        key ^= ZS
    return side, key, S, ph, ep, cr


def root_search(depth, alpha, beta, moves, st, hm):
    global ROOTBEST
    side, key, S, ph, ep, cr = st
    xs = 1 - side
    best = -INF
    cnt = 0
    for m in list(moves):
        fr = m & 63
        to = (m >> 6) & 63
        p = B[fr]
        quiet = m < 4096 and not B[to]
        nk, nS, nph, nep, ncr, c = make(m, side, key, S, ph, ep, cr)
        nh = 0 if (c or p == 1 or p == 7) else hm + 1
        cnt += 1
        nd = depth - 1
        if cnt == 1:
            s = -search(nd, -beta, -alpha, 1, xs, nk, nS, nph, nep, ncr, nh, True)
        else:
            r = 1 if (depth >= 3 and cnt > 4 and quiet) else 0
            if r and depth >= 5 and cnt > 14:
                r = 2
            s = -search(nd - r, -alpha - 1, -alpha, 1, xs, nk, nS, nph, nep,
                        ncr, nh, True)
            if r and s > alpha:
                s = -search(nd, -alpha - 1, -alpha, 1, xs, nk, nS, nph, nep,
                            ncr, nh, True)
            if alpha < s < beta:
                s = -search(nd, -beta, -alpha, 1, xs, nk, nS, nph, nep,
                            ncr, nh, True)
        unmake(m, side, c)
        if s > best:
            best = s
            if s > alpha:
                alpha = s
                ROOTBEST = m
                moves.remove(m)
                moves.insert(0, m)
                if s >= beta:
                    break
    return best


def think(board, codes):
    global NODES, ROOTBEST
    NODES = 0
    if len(TT) > 400000:
        TT.clear()
    if len(EC) > 400000:
        EC.clear()
    if len(PC) > 100000:
        PC.clear()
    for row in HH:
        row[:] = [v // 2 for v in row]
    for i in range(256):
        K1[i] = K2[i] = 0
    PATH.clear()
    hm = board.halfmove_clock
    old = board.copy()
    for _ in range(min(hm, len(old.move_stack))):
        old.pop()
        PATH.add(setup(old)[1])
    st = setup(board)
    side, key = st[0], st[1]
    PATH.add(key)

    e = TT.get(key)
    ttm = e[3] if e is not None else 0

    def order(m):
        if m == ttm:
            return 1000000
        fr = m & 63
        to = (m >> 6) & 63
        p = B[fr]
        sc = QP[p][to] - QP[p][fr]
        if B[to]:
            sc += 1000 + VO[B[to]] - (p - 6 * side)
            if VT[p] > VT[B[to]] + 20 and see(fr, to, side) < 0:
                sc -= 5000
        if m >> 12 == 5:
            sc += 3000
        elif m >> 12:
            sc -= 6000
        return sc

    moves = sorted(codes, key=order, reverse=True)
    ROOTBEST = moves[0]
    score = 0
    for depth in range(1, 60):
        if depth >= 4 and abs(score) < MB:
            w = 35
            lo, hi = score - w, score + w
        else:
            w = 0
            lo, hi = -INF, INF
        while True:
            s = root_search(depth, lo, hi, moves, st, hm)
            if s <= lo and lo > -INF:
                w *= 4
                lo = s - w if w < 600 else -INF
            elif s >= hi and hi < INF:
                w *= 4
                hi = s + w if w < 600 else INF
            else:
                break
        score = s
        if abs(score) > MB and depth >= MATE - abs(score):
            break


def choose(board, seconds):
    global DEAD, ROOTBEST
    start = now()
    DEAD = start + seconds * 0.78
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    table = {}
    for mv in legal:
        table[mv.from_square | (mv.to_square << 6) |
              ((mv.promotion or 0) << 12)] = mv
    ROOTBEST = 0
    try:
        think(board, list(table))
    except Stop:
        pass
    except Exception:
        pass
    mv = table.get(ROOTBEST)
    return mv if mv is not None else legal[0]