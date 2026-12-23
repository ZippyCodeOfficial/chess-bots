import gc
import math
import random
from time import perf_counter

import chess

TIME_FRACTION = 0.77
MATE = 30000
MATEZ = 29000
INF = 32000
FULL = (1 << 64) - 1
NOTA = FULL ^ 0x0101010101010101
NOTH = FULL ^ 0x8080808080808080

popcount = chess.popcount
NA = list(chess.BB_KNIGHT_ATTACKS)
KA = list(chess.BB_KING_ATTACKS)
DM = chess.BB_DIAG_MASKS
DA = chess.BB_DIAG_ATTACKS
FM = chess.BB_FILE_MASKS
FA = chess.BB_FILE_ATTACKS
RM = chess.BB_RANK_MASKS
RA = chess.BB_RANK_ATTACKS
BIT = [1 << i for i in range(64)] + [0]
# PA[c][s]: squares attacked by a pawn of colour offset c (0 white, 8 black)
PA = [None] * 9
PA[0] = list(chess.BB_PAWN_ATTACKS[chess.WHITE])
PA[8] = list(chess.BB_PAWN_ATTACKS[chess.BLACK])
DFULL = [DA[s][0] for s in range(64)]
RFULL = [FA[s][0] | RA[s][0] for s in range(64)]
QFULL = [DFULL[s] | RFULL[s] for s in range(64)]
KZ = [KA[s] | BIT[s] for s in range(64)]
FILES = [0x0101010101010101 << f for f in range(8)]
ADJ = [(FILES[f - 1] if f else 0) | (FILES[f + 1] if f < 7 else 0)
       for f in range(8)]

BETW = [[0] * 64 for _ in range(64)]
for _s in range(64):
    for _df, _dr in ((1, 0), (-1, 0), (0, 1), (0, -1),
                     (1, 1), (1, -1), (-1, 1), (-1, -1)):
        _f, _r, _acc = (_s & 7) + _df, (_s >> 3) + _dr, 0
        while 0 <= _f < 8 and 0 <= _r < 8:
            _t = _r * 8 + _f
            BETW[_s][_t] = _acc
            _acc |= 1 << _t
            _f += _df
            _r += _dr

PASSW = [0] * 64
PASSB = [0] * 64
SHW = [0] * 64
SHB = [0] * 64
for _s in range(64):
    _fl = FILES[_s & 7] | ADJ[_s & 7]
    for _r in range(8):
        _m = _fl & (0xFF << (8 * _r))
        if _r > (_s >> 3):
            PASSW[_s] |= _m
            if _r <= (_s >> 3) + 2:
                SHW[_s] |= _m
        if _r < (_s >> 3):
            PASSB[_s] |= _m
            if _r >= (_s >> 3) - 2:
                SHB[_s] |= _m

_MG = [
    [0]*8 + [98,134,61,95,68,126,34,-11, -6,7,26,31,65,56,25,-20,
     -14,13,6,21,23,12,17,-23, -27,-2,-5,12,17,6,10,-25,
     -26,-4,-4,-10,3,3,33,-12, -35,-1,-20,-23,-15,24,38,-22] + [0]*8,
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
    [0]*8 + [178,173,158,134,147,132,165,187, 94,100,85,67,56,53,82,84,
     32,24,13,5,-2,4,17,17, 13,9,-3,-7,-7,-8,3,-1,
     4,7,-6,1,0,-5,-1,-8, 13,8,8,10,13,0,2,-7] + [0]*8,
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
_MV = [82, 337, 365, 477, 1025, 0]
_EV = [94, 281, 297, 512, 936, 0]
_PHV = [0, 1, 1, 2, 4, 0]

# Packed (phase << 32) + (mg << 16) + eg, from White's point of view
PSQ = [[0] * 64 for _ in range(16)]
for _p in range(6):
    for _s in range(64):
        PSQ[_p + 1][_s] = ((_PHV[_p] << 32)
                           + ((_MV[_p] + _MG[_p][_s ^ 56]) * 65536)
                           + _EV[_p] + _EG[_p][_s ^ 56])
        PSQ[_p + 9][_s] = ((_PHV[_p] << 32)
                           - ((_MV[_p] + _MG[_p][_s]) * 65536)
                           - _EV[_p] - _EG[_p][_s])

_rng = random.Random(20240607)
Z = [[_rng.getrandbits(62) for _ in range(64)] for _ in range(16)]
ZC = [_rng.getrandbits(62) for _ in range(16)]
ZE = [_rng.getrandbits(62) for _ in range(64)] + [0]
ZS = _rng.getrandbits(62)

CM = [15] * 64
CM[0] = 13
CM[7] = 14
CM[4] = 12
CM[56] = 7
CM[63] = 11
CM[60] = 3

VAL = [100, 100, 320, 330, 500, 950, 0, 0]
# Capture ordering score, already shifted above the move bits
CAPS = [[0] * 16 for _ in range(16)]
for _v in range(16):
    for _a in range(16):
        CAPS[_v][_a] = ((max(_v & 7, 1) * 8) + 7 - (_a & 7)) << 16
PROMO = (45 << 16) | (5 << 12)

LMR = [[0] * 256 for _ in range(80)]
for _d in range(1, 80):
    for _n in range(1, 256):
        LMR[_d][_n] = int(0.5 + math.log(_d) * math.log(_n) / 2.0)

CENTER = [max(3 - (s & 7), (s & 7) - 4) + max(3 - (s >> 3), (s >> 3) - 4)
          for s in range(64)]
PASSMG = [0, 0, 3, 8, 18, 35, 60, 0]
PASSEG = [0, 5, 10, 25, 45, 75, 110, 0]

# Engine state
B = [0] * 64
BB = [0] * 16      # 1..6 white pieces, 7 all white, 9..14 black, 15 all black
H = [[0] * 64 for _ in range(16)]
KILL = [[0, 0] for _ in range(140)]
TT = {}
EC = {}
PH = {}
SEEN = set()
NODES = 0
DEADLINE = 0.0
ROOTBEST = 0


class TimeUp(Exception):
    pass


def attacked(s, o):
    """Is square s attacked by the side with colour offset o?"""
    if NA[s] & BB[o + 2] or PA[8 - o][s] & BB[o + 1] or KA[s] & BB[o + 6]:
        return True
    q = BB[o + 5]
    x = (BB[o + 3] | q) & DFULL[s]
    if x and DA[s][DM[s] & (BB[7] | BB[15])] & x:
        return True
    x = (BB[o + 4] | q) & RFULL[s]
    if x:
        occ = BB[7] | BB[15]
        if (RA[s][RM[s] & occ] | FA[s][FM[s] & occ]) & x:
            return True
    return False


def evasion_mask(k, o):
    occ = BB[7] | BB[15]
    q = BB[o + 5]
    ch = ((NA[k] & BB[o + 2]) | (PA[8 - o][k] & BB[o + 1])
          | (DA[k][DM[k] & occ] & (BB[o + 3] | q))
          | ((RA[k][RM[k] & occ] | FA[k][FM[k] & occ]) & (BB[o + 4] | q)))
    if not ch:
        return 0
    if ch & (ch - 1):
        return 1 << 64
    return ch | BETW[k][ch.bit_length() - 1]


def gen_caps(c, ep):
    opp = BB[15 - c]
    occ = opp | BB[7 + c]
    out = []
    add = out.append
    P = BB[c + 1]
    tg = opp | BIT[ep]
    if c == 0:
        sets = ((((P & NOTA) << 7) & tg, 7), (((P & NOTH) << 9) & tg, 9),
                (((P & 0x00FF000000000000) << 8) & ~occ, 8))
    else:
        sets = ((((P & NOTA) >> 9) & tg, -9), (((P & NOTH) >> 7) & tg, -7),
                (((P & 0xFF00) >> 8) & ~occ, -8))
    for b, d in sets:
        while b:
            l = b & -b
            b ^= l
            t = l.bit_length() - 1
            if t > 55 or t < 8:
                add((CAPS[B[t]][1] + PROMO) | (t << 6) | (t - d))
            else:
                add(CAPS[B[t]][1] | (t << 6) | (t - d))
    b = BB[c + 2]
    while b:
        l = b & -b
        b ^= l
        f = l.bit_length() - 1
        a = NA[f] & opp
        while a:
            l = a & -a
            a ^= l
            t = l.bit_length() - 1
            add(CAPS[B[t]][2] | (t << 6) | f)
    q = BB[c + 5]
    b = BB[c + 3] | q
    while b:
        l = b & -b
        b ^= l
        f = l.bit_length() - 1
        if DFULL[f] & opp:
            a = DA[f][DM[f] & occ] & opp
            while a:
                l = a & -a
                a ^= l
                t = l.bit_length() - 1
                add(CAPS[B[t]][B[f]] | (t << 6) | f)
    b = BB[c + 4] | q
    while b:
        l = b & -b
        b ^= l
        f = l.bit_length() - 1
        if RFULL[f] & opp:
            a = (RA[f][RM[f] & occ] | FA[f][FM[f] & occ]) & opp
            while a:
                l = a & -a
                a ^= l
                t = l.bit_length() - 1
                add(CAPS[B[t]][B[f]] | (t << 6) | f)
    f = BB[c + 6].bit_length() - 1
    a = KA[f] & opp
    while a:
        l = a & -a
        a ^= l
        t = l.bit_length() - 1
        add(CAPS[B[t]][6] | (t << 6) | f)
    return out


def gen_quiets(c, cr, chk):
    occ = BB[7] | BB[15]
    empty = FULL ^ occ
    out = []
    add = out.append
    P = BB[c + 1]
    h = H[c + 1]
    if c == 0:
        one = (P << 8) & empty
        two = ((one & 0xFF0000) << 8) & empty
        d = 8
    else:
        one = (P >> 8) & empty
        two = ((one & 0xFF0000000000) >> 8) & empty
        d = -8
    while one:
        l = one & -one
        one ^= l
        t = l.bit_length() - 1
        if t > 55 or t < 8:
            add((2 << 12) | (t << 6) | (t - d))
        else:
            add((h[t] << 16) | (t << 6) | (t - d))
    d += d
    while two:
        l = two & -two
        two ^= l
        t = l.bit_length() - 1
        add((h[t] << 16) | (t << 6) | (t - d))
    for pt in (2, 3, 4, 5, 6):
        b = BB[c + pt]
        h = H[c + pt]
        while b:
            l = b & -b
            b ^= l
            f = l.bit_length() - 1
            if pt == 2:
                a = NA[f] & empty
            elif pt == 3:
                a = DA[f][DM[f] & occ] & empty
            elif pt == 4:
                a = (RA[f][RM[f] & occ] | FA[f][FM[f] & occ]) & empty
            elif pt == 5:
                a = (DA[f][DM[f] & occ] | RA[f][RM[f] & occ]
                     | FA[f][FM[f] & occ]) & empty
            else:
                a = KA[f] & empty
            while a:
                l = a & -a
                a ^= l
                t = l.bit_length() - 1
                add((h[t] << 16) | (t << 6) | f)
    if cr and not chk:
        h = H[c + 6]
        if c == 0:
            if cr & 1 and not occ & 0x60 and not attacked(5, 8):
                add(((h[6] + 50) << 16) | (6 << 6) | 4)
            if cr & 2 and not occ & 0x0E and not attacked(3, 8):
                add(((h[2] + 50) << 16) | (2 << 6) | 4)
        else:
            if cr & 4 and not occ & (0x60 << 56) and not attacked(61, 0):
                add(((h[62] + 50) << 16) | (62 << 6) | 60)
            if cr & 8 and not occ & (0x0E << 56) and not attacked(59, 0):
                add(((h[58] + 50) << 16) | (58 << 6) | 60)
    return out


def make(m, c, key, v, cr, ep, chk):
    """Play m. Returns (v, key, cr, ep, captured), or None if illegal."""
    fr = m & 63
    to = (m >> 6) & 63
    p = B[fr]
    cap = B[to]
    pt = p & 7
    tb = BIT[to]
    fb = BIT[fr]
    mb = fb | tb
    ps = PSQ[p]
    z = Z[p]
    v += ps[to] - ps[fr]
    key ^= z[fr] ^ z[to] ^ ZS ^ ZE[ep]
    B[fr] = 0
    B[to] = p
    BB[p] ^= mb
    BB[c + 7] ^= mb
    nep = 64
    if cap:
        BB[cap] ^= tb
        BB[15 - c] ^= tb
        v -= PSQ[cap][to]
        key ^= Z[cap][to]
    test = chk or fb & QFULL[BB[c + 6].bit_length() - 1]
    if pt == 1:
        if to == ep:
            s = to - 8 if c == 0 else to + 8
            x = 9 - c
            B[s] = 0
            BB[x] ^= BIT[s]
            BB[15 - c] ^= BIT[s]
            v -= PSQ[x][s]
            key ^= Z[x][s]
            test = True
        elif m & 0x7000:
            x = c + ((m >> 12) & 7)
            B[to] = x
            BB[p] ^= tb
            BB[x] ^= tb
            v += PSQ[x][to] - ps[to]
            key ^= z[to] ^ Z[x][to]
        elif to - fr == 16 or fr - to == 16:
            e = (to + fr) >> 1
            if PA[c][e] & BB[9 - c]:
                nep = e
                key ^= ZE[e]
    elif pt == 6:
        test = True
        if to - fr == 2 or fr - to == 2:
            if to > fr:
                rf, rt = to + 1, to - 1
            else:
                rf, rt = to - 2, to + 1
            x = c + 4
            B[rf] = 0
            B[rt] = x
            rb = BIT[rf] | BIT[rt]
            BB[x] ^= rb
            BB[c + 7] ^= rb
            v += PSQ[x][rt] - PSQ[x][rf]
            key ^= Z[x][rt] ^ Z[x][rf]
    if cr:
        n = cr & CM[fr] & CM[to]
        if n != cr:
            key ^= ZC[cr] ^ ZC[n]
            cr = n
    if test and attacked(BB[c + 6].bit_length() - 1, 8 - c):
        unmake(m, c, p, cap, ep)
        return None
    return v, key, cr, nep, cap


def unmake(m, c, p, cap, ep):
    fr = m & 63
    to = (m >> 6) & 63
    tb = BIT[to]
    mb = BIT[fr] | tb
    if m & 0x7000:
        BB[B[to]] ^= tb
        BB[p] ^= tb
    B[fr] = p
    B[to] = cap
    BB[p] ^= mb
    BB[c + 7] ^= mb
    if cap:
        BB[cap] ^= tb
        BB[15 - c] ^= tb
    pt = p & 7
    if pt == 1:
        if to == ep:
            s = to - 8 if c == 0 else to + 8
            B[s] = 9 - c
            BB[9 - c] ^= BIT[s]
            BB[15 - c] ^= BIT[s]
    elif pt == 6 and (to - fr == 2 or fr - to == 2):
        if to > fr:
            rf, rt = to + 1, to - 1
        else:
            rf, rt = to - 2, to + 1
        x = c + 4
        B[rt] = 0
        B[rf] = x
        rb = BIT[rf] | BIT[rt]
        BB[x] ^= rb
        BB[c + 7] ^= rb


def pawn_eval(wp, bp):
    mg = eg = 0
    wa = ((wp & NOTA) << 7) | ((wp & NOTH) << 9)
    ba = ((bp & NOTA) >> 9) | ((bp & NOTH) >> 7)
    n = popcount(wp & wa) - popcount(bp & ba)
    mg += 7 * n
    eg += 5 * n
    for own, opp, sign, mask in ((wp, bp, 1, PASSW), (bp, wp, -1, PASSB)):
        b = own
        while b:
            l = b & -b
            b ^= l
            s = l.bit_length() - 1
            f = s & 7
            if not ADJ[f] & own:
                mg -= 10 * sign
                eg -= 12 * sign
            if mask[s] & FILES[f] & own:
                mg -= 8 * sign
                eg -= 16 * sign
            elif not mask[s] & opp:
                r = s >> 3 if sign == 1 else 7 - (s >> 3)
                mg += PASSMG[r] * sign
                eg += PASSEG[r] * sign
    return mg, eg


def evaluate(c, v, key, alpha, beta):
    e = EC.get(key)
    if e is not None:
        return e
    eg = ((v + 0x8000) & 0xFFFF) - 0x8000
    t = (v - eg) >> 16
    mg = ((t + 0x8000) & 0xFFFF) - 0x8000
    ph = (t - mg) >> 16
    if ph > 24:
        ph = 24
    wp = BB[1]
    bp = BB[9]
    pk = (wp, bp)
    pe = PH.get(pk)
    if pe is None:
        pe = PH[pk] = pawn_eval(wp, bp)
    raw = eg
    mg += pe[0]
    eg += pe[1]
    x = BB[3]
    if x & (x - 1):
        mg += 25
        eg += 45
    x = BB[11]
    if x & (x - 1):
        mg -= 25
        eg -= 45
    wk = BB[6].bit_length() - 1
    bk = BB[14].bit_length() - 1
    if ph <= 10:
        if raw > 0:
            lead, lp, op, lk = raw, wp, bp, bk
        else:
            lead, lp, op, lk = -raw, bp, wp, wk
        if not lp and lead < 400:
            # The side ahead has no pawns and too little extra to win
            s = (mg * ph + eg * (24 - ph)) // 192
            return -s if c else s
        if not op and lead > 350:
            dist = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
            x = 12 * CENTER[lk] + 5 * (14 - dist)
            if raw > 0:
                eg += x
            else:
                eg -= x
    s = (mg * ph + eg * (24 - ph)) // 24
    if c:
        s = -s
    s += 10
    if s - 200 >= beta or s + 200 <= alpha:
        return s

    occ = BB[7] | BB[15]
    pawns = wp | bp
    wa = ((wp & NOTA) << 7) | ((wp & NOTH) << 9)
    ba = ((bp & NOTA) >> 9) | ((bp & NOTH) >> 7)
    mg = 10 * (popcount(SHW[wk] & wp) - popcount(SHB[bk] & bp))
    eg = 0
    for o in (0, 8):
        if o:
            area = FULL ^ (BB[15] | wa)
            zone = KZ[wk]
            own = bp
        else:
            area = FULL ^ (BB[7] | ba)
            zone = KZ[bk]
            own = wp
        m = g = u = 0
        b = BB[o + 2]
        while b:
            l = b & -b
            b ^= l
            a = NA[l.bit_length() - 1]
            n = 4 * popcount(a & area) - 16
            m += n
            g += n
            a &= zone
            if a:
                u += 2 + popcount(a)
        b = BB[o + 3]
        while b:
            l = b & -b
            b ^= l
            f = l.bit_length() - 1
            a = DA[f][DM[f] & occ]
            n = 4 * popcount(a & area) - 24
            m += n
            g += n
            a &= zone
            if a:
                u += 2 + popcount(a)
        b = BB[o + 4]
        while b:
            l = b & -b
            b ^= l
            f = l.bit_length() - 1
            a = RA[f][RM[f] & occ] | FA[f][FM[f] & occ]
            n = popcount(a & area) - 6
            m += 2 * n
            g += 4 * n
            x = FILES[f & 7]
            if not x & own:
                m += 12
                g += 6
                if not x & pawns:
                    m += 12
                    g += 4
            a &= zone
            if a:
                u += 3 + popcount(a)
        b = BB[o + 5]
        while b:
            l = b & -b
            b ^= l
            f = l.bit_length() - 1
            a = DA[f][DM[f] & occ] | RA[f][RM[f] & occ] | FA[f][FM[f] & occ]
            n = popcount(a & area) - 13
            m += n
            g += 2 * n
            a &= zone
            if a:
                u += 4 + popcount(a)
        u = u * u // 2
        m += u if u < 250 else 250
        if o:
            mg -= m
            eg -= g
        else:
            mg += m
            eg += g
    x = (mg * ph + eg * (24 - ph)) // 24
    s += -x if c else x
    EC[key] = s
    return s


def qsearch(alpha, beta, c, key, v, cr, ep):
    global NODES
    NODES += 1
    if not NODES & 63 and perf_counter() > DEADLINE:
        raise TimeUp
    best = stand = evaluate(c, v, key, alpha, beta)
    if best >= beta:
        return best
    if best > alpha:
        alpha = best
    moves = gen_caps(c, ep)
    if len(moves) > 1:
        moves.sort(reverse=True)
    o = 8 - c
    for m in moves:
        to = (m >> 6) & 63
        p = B[m & 63]
        gain = VAL[B[to] & 7]
        if m & 0x7000:
            gain += 800
        elif VAL[p & 7] > gain + 50 and attacked(to, o):
            continue
        x = stand + gain + 150
        if x <= alpha:
            if x > best:
                best = x
            continue
        r = make(m, c, key, v, cr, ep, False)
        if r is None:
            continue
        nv, nk, ncr, nep, cap = r
        s = -qsearch(-beta, -alpha, o, nk, nv, ncr, nep)
        unmake(m, c, p, cap, ep)
        if s > best:
            best = s
            if s > alpha:
                alpha = s
                if s >= beta:
                    break
    return best


def search(alpha, beta, depth, ply, c, key, v, cr, ep, half, chk, nullok):
    global NODES, ROOTBEST
    if chk:
        depth += 1
    if depth <= 0:
        return qsearch(alpha, beta, c, key, v, cr, ep)
    NODES += 1
    if not NODES & 63 and perf_counter() > DEADLINE:
        raise TimeUp
    if ply:
        if half >= 100:
            return 0
        if ply >= 60:
            return evaluate(c, v, key, alpha, beta)
        if alpha < ply - MATE:
            alpha = ply - MATE
        if beta > MATE - ply - 1:
            beta = MATE - ply - 1
        if alpha >= beta:
            return alpha
    pv = beta - alpha > 1
    ttm = 0
    e = TT.get(key)
    if e is not None:
        d, fl, s, ttm = e
        if d >= depth and not pv and ply:
            if s > MATEZ:
                s -= ply
            elif s < -MATEZ:
                s += ply
            if (fl == 0 or (fl == 1 and s >= beta)
                    or (fl == 2 and s <= alpha)):
                return s
    o = 8 - c
    fut = False
    fv = 0
    if not pv and not chk:
        ev = evaluate(c, v, key, alpha, beta)
        if -MATEZ < beta < MATEZ:
            if depth <= 3 and ev - 90 * depth >= beta:
                return ev
            if depth <= 2 and ev + 250 * depth < alpha:
                s = qsearch(alpha, beta, c, key, v, cr, ep)
                if s <= alpha:
                    return s
            if (nullok and depth >= 2 and ev >= beta
                    and BB[c + 2] | BB[c + 3] | BB[c + 4] | BB[c + 5]):
                R = 2 + depth // 4 + (1 if ev - beta > 200 else 0)
                s = -search(-beta, 1 - beta, depth - 1 - R, ply + 1, o,
                            key ^ ZS ^ ZE[ep], v, cr, 64, half + 1,
                            False, False)
                if s >= beta:
                    return s if s < MATEZ else beta
        if depth <= 2:
            fv = ev + 60 + 100 * depth
            fut = fv <= alpha and alpha > -MATEZ
    if not ttm and depth >= 4:
        depth -= 1

    SEEN.add(key)
    em = evasion_mask(BB[c + 6].bit_length() - 1, o) if chk else 0
    best = -INF
    bestm = 0
    alpha0 = alpha
    n = 0
    bad = []
    tried = []
    kl = KILL[ply]
    lmp = 5 + 3 * depth * depth if (not pv and not chk and depth <= 3) else 999
    cut = False
    for stage in (0, 1, 2, 3):
        if stage == 0:
            if not ttm:
                continue
            moves = (ttm,)
        elif stage == 1:
            moves = gen_caps(c, ep)
            moves.sort(reverse=True)
        elif stage == 2:
            if fut and n:
                if fv > best:
                    best = fv
                continue
            # Bias killers to the front through the history table
            k1, k2 = kl
            h1 = H[B[k1 & 63]]
            h2 = H[B[k2 & 63]]
            t1 = (k1 >> 6) & 63
            t2 = (k2 >> 6) & 63
            if k1:
                h1[t1] += 2097152
            if k2:
                h2[t2] += 1048576
            moves = gen_quiets(c, cr, chk)
            if k1:
                h1[t1] -= 2097152
            if k2:
                h2[t2] -= 1048576
            moves.sort(reverse=True)
        else:
            moves = bad
        for m in moves:
            m &= 0x7FFF
            if stage and m == ttm:
                continue
            fr = m & 63
            to = (m >> 6) & 63
            p = B[fr]
            pt = p & 7
            if em and pt != 6 and not BIT[to] & em and not (
                    pt == 1 and to == ep):
                continue
            victim = B[to]
            quiet = not victim and m < 4096 and not (pt == 1 and to == ep)
            if stage == 1:
                if (m < 4096 and VAL[pt] > VAL[victim & 7] + 50
                        and attacked(to, o)):
                    bad.append(m)
                    continue
            elif stage == 2 and n > lmp and best > -MATEZ:
                break
            r = make(m, c, key, v, cr, ep, chk)
            if r is None:
                continue
            nv, nk, ncr, nep, cap = r
            n += 1
            if nk in SEEN:
                s = 0
            else:
                gives = attacked(BB[o + 6].bit_length() - 1, c)
                nh = 0 if (cap or pt == 1) else half + 1
                nd = depth - 1
                if n == 1:
                    s = -search(-beta, -alpha, nd, ply + 1, o, nk, nv, ncr,
                                nep, nh, gives, True)
                else:
                    red = 0
                    if (depth >= 3 and n > 3 and stage >= 2
                            and not chk and not gives):
                        red = LMR[depth if depth < 80 else 79][n]
                        if pv or m == kl[0] or m == kl[1]:
                            red -= 1
                        if red > nd - 1:
                            red = nd - 1
                        if red < 0:
                            red = 0
                    s = -search(-alpha - 1, -alpha, nd - red, ply + 1, o, nk,
                                nv, ncr, nep, nh, gives, True)
                    if red and s > alpha:
                        s = -search(-alpha - 1, -alpha, nd, ply + 1, o, nk,
                                    nv, ncr, nep, nh, gives, True)
                    if alpha < s < beta:
                        s = -search(-beta, -alpha, nd, ply + 1, o, nk, nv,
                                    ncr, nep, nh, gives, True)
            unmake(m, c, p, cap, ep)
            if s > best:
                best = s
                if s > alpha:
                    alpha = s
                    bestm = m
                    if ply == 0:
                        ROOTBEST = m
                    if s >= beta:
                        if quiet:
                            if kl[0] != m:
                                kl[1] = kl[0]
                                kl[0] = m
                            bonus = min(depth * depth * 16, 1600)
                            h = H[p]
                            h[to] += bonus - h[to] * bonus // 16384
                            for q, t in tried:
                                h = H[q]
                                h[t] -= bonus + h[t] * bonus // 16384
                        cut = True
                        break
            if quiet:
                tried.append((p, to))
        if cut:
            break
    SEEN.discard(key)
    if not n:
        return ply - MATE if chk else 0
    s = best
    if s > MATEZ:
        s += ply
    elif s < -MATEZ:
        s -= ply
    TT[key] = (depth, 1 if best >= beta else (0 if best > alpha0 else 2),
               s, bestm or ttm)
    return best


def board_info(board):
    """(key, castling mask, ep square) in the engine's own terms."""
    key = 0
    for s, pc in board.piece_map().items():
        key ^= Z[pc.piece_type + (0 if pc.color else 8)][s]
    r = board.clean_castling_rights()
    cr = 0
    if r & BIT[7]:
        cr |= 1
    if r & BIT[0]:
        cr |= 2
    if r & BIT[63]:
        cr |= 4
    if r & BIT[56]:
        cr |= 8
    key ^= ZC[cr]
    ep = 64
    e = board.ep_square
    if e is not None:
        mover = 8 if board.turn else 0   # side that just pushed the pawn
        if PA[mover][e] & board.pawns & board.occupied_co[board.turn]:
            ep = e
            key ^= ZE[e]
    if not board.turn:
        key ^= ZS
    return key, cr, ep


def think(board, legal):
    global ROOTBEST, NODES
    ROOTBEST = 0
    NODES = 0
    for i in range(64):
        B[i] = 0
    for i in range(16):
        BB[i] = 0
    v = 0
    for s, pc in board.piece_map().items():
        o = 0 if pc.color else 8
        p = pc.piece_type + o
        B[s] = p
        BB[p] |= BIT[s]
        BB[o + 7] |= BIT[s]
        v += PSQ[p][s]
    key, cr, ep = board_info(board)
    c = 0 if board.turn else 8
    half = board.halfmove_clock
    chk = board.is_check()

    if len(TT) > 250000:
        TT.clear()
    if len(EC) > 120000:
        EC.clear()
    if len(PH) > 50000:
        PH.clear()
    for row in H:
        for i in range(64):
            row[i] >>= 1
    for k in KILL:
        k[0] = k[1] = 0

    SEEN.clear()
    for _ in range(min(half, len(board.move_stack))):
        board.pop()
        SEEN.add(board_info(board)[0])
    SEEN.discard(key)

    try:
        score = 0
        for depth in range(1, 50):
            if depth < 4 or abs(score) > MATEZ:
                a, b = -INF, INF
            else:
                a, b = score - 30, score + 30
            w = 60
            while True:
                s = search(a, b, depth, 0, c, key, v, cr, ep, half, chk, False)
                if s <= a and a > -INF:
                    a = max(-INF, s - w)
                elif s >= b and b < INF:
                    b = min(INF, s + w)
                else:
                    break
                w *= 4
                if w > 1000:
                    a, b = -INF, INF
            score = s
            if abs(score) >= MATE - depth:
                break
    except TimeUp:
        pass


def choose(board, seconds):
    global DEADLINE
    start = perf_counter()
    DEADLINE = start + seconds * TIME_FRACTION
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    was_enabled = gc.isenabled()
    gc.disable()
    try:
        think(board, legal)
    except Exception:
        pass
    finally:
        if was_enabled:
            gc.enable()
    m = ROOTBEST
    if m:
        mv = chess.Move(m & 63, (m >> 6) & 63, ((m >> 12) & 7) or None)
        if mv in legal:
            return mv
    return legal[0]