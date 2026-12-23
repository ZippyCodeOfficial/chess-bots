import gc
import math
import random
import time

import chess

gc.disable()
clock = time.perf_counter

# ---------------------------------------------------------------- tables
# pieces: 0 empty, 1-6 white PNBRQK, 7-12 black PNBRQK; squares a1=0..h8=63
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
     -24,-11,7,26,24,35,-8,-20, -36,-26,-12,-1,9,-7,6,-23, -45,-25,-16,-17,3,0,-5,-33,
     -44,-16,-20,-9,-1,11,-6,-71, -19,-13,1,17,16,7,-37,-26],
    [-28,0,29,12,59,44,43,45, -24,-39,-5,1,-16,57,28,54, -13,-17,7,8,29,56,47,57,
     -27,-27,-16,-16,-1,17,-2,1, -9,-26,-9,-10,-2,-4,3,-3, -14,2,-11,-2,-5,2,14,5,
     -35,-8,11,2,8,15,-3,1, -1,-18,-9,10,-15,-25,-31,-50],
    [-65,23,16,-15,-56,-34,2,13, 29,-1,-20,-7,-8,-4,-38,-29, -9,24,2,-16,-20,6,22,-22,
     -17,-20,-12,-27,-30,-25,-14,-36, -49,-1,-27,-39,-46,-44,-33,-51,
     -14,-14,-22,-46,-44,-30,-15,-27, 1,7,-8,-64,-43,-16,9,8, -15,36,12,-54,8,-28,24,14],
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
    [-74,-35,-18,-18,-11,15,4,-17, -12,17,14,17,17,38,23,11, 10,17,23,15,20,45,44,13,
     -8,22,24,27,26,33,26,3, -18,-4,21,24,27,23,9,-11, -19,-3,11,21,23,16,7,-9,
     -27,-11,4,13,14,4,-5,-17, -53,-34,-21,-11,-28,-14,-24,-43],
]
_MV = [82, 337, 365, 477, 1025, 0]
_EV = [94, 281, 297, 512, 936, 0]
PST = [[0] * 64 for _ in range(13)]
V = [0, 100, 325, 325, 500, 950, 20000, 100, 325, 325, 500, 950, 20000]


def _ray(s, df, dr):
    f, r = (s & 7) + df, (s >> 3) + dr
    out = []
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


_DD = ((1, 1), (-1, 1), (1, -1), (-1, -1))
_OD = ((0, 1), (0, -1), (1, 0), (-1, 0))
DIAG = [tuple(x for x in (_ray(s, *d) for d in _DD) if x) for s in range(64)]
ORTH = [tuple(x for x in (_ray(s, *d) for d in _OD) if x) for s in range(64)]
BOTH = [DIAG[s] + ORTH[s] for s in range(64)]
RAYS = [None, None, DIAG, ORTH, BOTH, None]
KN = [_steps(s, ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)))
      for s in range(64)]
KG = [_steps(s, _DD + _OD) for s in range(64)]
KSET = [frozenset(KG[s]) for s in range(64)]
PCAP = [[_steps(s, ((-1, 1), (1, 1))) for s in range(64)],
        [_steps(s, ((-1, -1), (1, -1))) for s in range(64)]]
ALIGN = []
for _s in range(64):
    _st = set(t for ray in BOTH[_s] for t in ray)
    ALIGN.append(tuple(t in _st for t in range(64)))
DIST = [[max(abs((a & 7) - (c & 7)), abs((a >> 3) - (c >> 3))) for c in range(64)]
        for a in range(64)]
CDIST = [max(3 - (s & 7), (s & 7) - 4) + max(3 - (s >> 3), (s >> 3) - 4) for s in range(64)]

_rng = random.Random(20240607)
Z = [[_rng.getrandbits(60) for _ in range(64)] for _ in range(13)]
ZEP = [0] + [_rng.getrandbits(60) for _ in range(63)]
ZC = [_rng.getrandbits(60) for _ in range(16)]
ZSIDE = _rng.getrandbits(60)
CM = [15] * 64
CM[0] = 13
CM[7] = 14
CM[4] = 12
CM[56] = 7
CM[63] = 11
CM[60] = 3
CROOK = {6: (7, 5), 2: (0, 3), 62: (63, 61), 58: (56, 59)}

# MVV[victim][attacker], already shifted above the 16 move bits
MVV = [[0] * 13 for _ in range(13)]
for _q in range(1, 13):
    for _p in range(1, 13):
        MVV[_q][_p] = (100 + 8 * ((_q - 1) % 6 + 1) - ((_p - 1) % 6 + 1)) << 16
QPROMO = 140 << 16

LMR = [[0] * 256 for _ in range(80)]
for _d in range(1, 80):
    for _n in range(1, 256):
        LMR[_d][_n] = int(0.5 + math.log(_d) * math.log(_n) / 2.0)
LMP = [0, 6, 11, 20]

INF = 32000
MATE = 30000
MATEB = 29000

tt = {}
pcache = {}
hist = [[0] * 64 for _ in range(13)]
killers = [[0, 0] for _ in range(300)]
rep = set()
nodes = 0
deadline = 0.0
PHASE = -1
MOP = 0


class Timeout(Exception):
    pass


def set_phase(ph, mop):
    global PHASE, MOP
    if ph != PHASE:
        for pt in range(6):
            mg, eg = _MG[pt], _EG[pt]
            vm, ve = _MV[pt], _EV[pt]
            w, bl = PST[pt + 1], PST[pt + 7]
            for s in range(64):
                v = ((mg[s] + vm) * ph + (eg[s] + ve) * (24 - ph)) // 24
                bl[s] = v
                w[s ^ 56] = v
    if ph != PHASE or mop != MOP or len(pcache) > 50000:
        pcache.clear()
    PHASE = ph
    MOP = mop


# ---------------------------------------------------------------- evaluation
PASS_MG = [0, 0, 5, 10, 20, 35, 50, 0]
PASS_EG = [0, 10, 15, 30, 50, 75, 100, 0]


def pawn_eval(b, wk, bk):
    wp = []
    bp = []
    wf = [0] * 10
    bf = [0] * 10
    bmax = [-1] * 10
    wmin = [9] * 10
    for s, p in enumerate(b):
        if p == 1:
            wp.append(s)
            f = (s & 7) + 1
            wf[f] += 1
            if (s >> 3) < wmin[f]:
                wmin[f] = s >> 3
        elif p == 7:
            bp.append(s)
            f = (s & 7) + 1
            bf[f] += 1
            if (s >> 3) > bmax[f]:
                bmax[f] = s >> 3
    mg = eg = 0
    for s in wp:
        f = (s & 7) + 1
        r = s >> 3
        if wf[f] > 1:
            mg -= 5
            eg -= 11
        if not wf[f - 1] and not wf[f + 1]:
            mg -= 12
            eg -= 12
        prot = False
        for t in PCAP[1][s]:
            if b[t] == 1:
                prot = True
        if prot:
            mg += 8
            eg += 6
        if bmax[f - 1] <= r and bmax[f] <= r and bmax[f + 1] <= r:
            mg += PASS_MG[r]
            eg += PASS_EG[r]
            if prot:
                eg += 10
            if r >= 3:
                eg += 5 * DIST[bk][s + 8] - 2 * DIST[wk][s + 8]
    for s in bp:
        f = (s & 7) + 1
        r = s >> 3
        if bf[f] > 1:
            mg += 5
            eg += 11
        if not bf[f - 1] and not bf[f + 1]:
            mg += 12
            eg += 12
        prot = False
        for t in PCAP[0][s]:
            if b[t] == 7:
                prot = True
        if prot:
            mg -= 8
            eg -= 6
        if wmin[f - 1] >= r and wmin[f] >= r and wmin[f + 1] >= r:
            mg -= PASS_MG[7 - r]
            eg -= PASS_EG[7 - r]
            if prot:
                eg -= 10
            if r <= 4:
                eg -= 5 * DIST[wk][s - 8] - 2 * DIST[bk][s - 8]
    # king shelter
    kf = wk & 7
    for f in range(max(0, kf - 1), min(7, kf + 1) + 1):
        if not wf[f + 1]:
            mg -= 15
            if not bf[f + 1]:
                mg -= 10
        else:
            t = (wk & 56) + 8 + f
            if t < 64 and b[t] == 1:
                mg += 9
            elif t < 56 and b[t + 8] == 1:
                mg += 4
    kf = bk & 7
    for f in range(max(0, kf - 1), min(7, kf + 1) + 1):
        if not bf[f + 1]:
            mg += 15
            if not wf[f + 1]:
                mg += 10
        else:
            t = (bk & 56) - 8 + f
            if t >= 0 and b[t] == 7:
                mg -= 9
            elif t >= 8 and b[t - 8] == 7:
                mg -= 4
    v = (mg * PHASE + eg * (24 - PHASE)) // 24
    if MOP > 0 and not bp:
        v += 8 * CDIST[bk] + 5 * (7 - DIST[wk][bk])
    elif MOP < 0 and not wp:
        v -= 8 * CDIST[wk] + 5 * (7 - DIST[wk][bk])
    return (v, not wp, not bp)


def evaluate(b, side, pk, sc, k, ok, hm):
    e = pcache.get(pk)
    if e is None:
        e = pawn_eval(b, ok, k) if side else pawn_eval(b, k, ok)
        pcache[pk] = e
    if side:
        s = sc - e[0]
    else:
        s = sc + e[0]
    if s > 0:
        if e[1 + side] and s < 450:
            s //= 4
    elif e[2 - side] and s > -450:
        s = -(-s // 4)
    if hm > 16:
        s = s * (116 - hm) // 100
    return s + 10


# ---------------------------------------------------------------- board ops
def attacked(b, s, by):
    """Is s attacked by side `by`? (kings are handled separately)"""
    if by:
        P, N, B, R, Q = 7, 8, 9, 10, 11
    else:
        P, N, B, R, Q = 1, 2, 3, 4, 5
    for t in KN[s]:
        if b[t] == N:
            return True
    for ray in DIAG[s]:
        for t in ray:
            p = b[t]
            if p:
                if p == B or p == Q:
                    return True
                break
    for ray in ORTH[s]:
        for t in ray:
            p = b[t]
            if p:
                if p == R or p == Q:
                    return True
                break
    for t in PCAP[by ^ 1][s]:
        if b[t] == P:
            return True
    return False


def lva(b, s, by):
    o = 6 if by else 0
    x = 1 + o
    for t in PCAP[by ^ 1][s]:
        if b[t] == x:
            return t
    x = 2 + o
    for t in KN[s]:
        if b[t] == x:
            return t
    q = -1
    x = 3 + o
    y = 5 + o
    for ray in DIAG[s]:
        for t in ray:
            p = b[t]
            if p:
                if p == x:
                    return t
                if p == y:
                    q = t
                break
    x = 4 + o
    for ray in ORTH[s]:
        for t in ray:
            p = b[t]
            if p:
                if p == x:
                    return t
                if p == y:
                    q = t
                break
    if q >= 0:
        return q
    x = 6 + o
    for t in KG[s]:
        if b[t] == x:
            return t
    return -1


def see(b, fr, to, side):
    g = [V[b[to]]]
    on = V[b[fr]]
    nb = b[:]
    nb[fr] = 0
    side ^= 1
    while True:
        s = lva(nb, to, side)
        if s < 0:
            break
        g.append(on - g[-1])
        on = V[nb[s]]
        nb[s] = 0
        side ^= 1
    while len(g) > 1:
        x = -g.pop()
        if x < g[-1]:
            g[-1] = x
    return g[0]


def make(pos, m):
    b, side, cr, ep, h, pk, sc, k, ok, hm = pos
    fr = m & 63
    to = (m >> 6) & 63
    p = b[fr]
    q = b[to]
    nb = b[:]
    nb[fr] = 0
    nb[to] = p
    zp = Z[p]
    t = PST[p]
    x = zp[fr] ^ zp[to]
    h ^= x ^ ZSIDE
    sc += t[to] - t[fr]
    hm += 1
    if q:
        hm = 0
        z = Z[q][to]
        h ^= z
        sc += PST[q][to]
        if q == 1 or q == 7:
            pk ^= z
    if ep:
        h ^= ZEP[ep]
    nep = 0
    if p == 1 or p == 7:
        hm = 0
        pk ^= x
        pr = m >> 12
        if pr:
            pp = pr + 6 if side else pr
            nb[to] = pp
            h ^= zp[to] ^ Z[pp][to]
            pk ^= zp[to]
            sc += PST[pp][to] - t[to]
        elif ep and to == ep:
            cs = to + 8 if side else to - 8
            cp = b[cs]
            nb[cs] = 0
            z = Z[cp][cs]
            h ^= z
            pk ^= z
            sc += PST[cp][cs]
        elif fr - to == 16 or to - fr == 16:
            e = (fr + to) >> 1
            en = 1 if side else 7
            for s in PCAP[side][e]:
                if b[s] == en:
                    nep = e
                    h ^= ZEP[e]
                    break
    elif p == 6 or p == 12:
        k = to
        pk ^= x
        if fr - to == 2 or to - fr == 2:
            rf, rt = CROOK[to]
            r = p - 2
            nb[rf] = 0
            nb[rt] = r
            h ^= Z[r][rf] ^ Z[r][rt]
            sc += PST[r][rt] - PST[r][rf]
    if cr:
        nc = cr & CM[fr] & CM[to]
        if nc != cr:
            h ^= ZC[cr] ^ ZC[nc]
            cr = nc
    return (nb, side ^ 1, cr, nep, h, pk, -sc, ok, k, hm)


def gen(b, side, cr, ep, k, ok, inc):
    caps = []
    quiets = []
    if side:
        lo, hi = 7, 12
    else:
        lo, hi = 1, 6
    for fr, p in enumerate(b):
        if lo <= p <= hi:
            pt = p - lo
            H = hist[p]
            if pt == 0:
                if side:
                    t = fr - 8
                    last = t < 8
                    dbl = fr >= 48
                    t2 = fr - 16
                else:
                    t = fr + 8
                    last = t >= 56
                    dbl = fr < 16
                    t2 = fr + 16
                if not b[t]:
                    m = fr | t << 6
                    if last:
                        caps.append(QPROMO + (m | 5 << 12))
                        quiets.append(m | 2 << 12)
                    else:
                        quiets.append((H[t] << 16) + m)
                        if dbl and not b[t2]:
                            quiets.append((H[t2] << 16) + (fr | t2 << 6))
                for t in PCAP[side][fr]:
                    q = b[t]
                    if q:
                        if not lo <= q <= hi:
                            m = fr | t << 6
                            if last:
                                caps.append(QPROMO + MVV[q][p] + (m | 5 << 12))
                                quiets.append(m | 2 << 12)
                            else:
                                caps.append(MVV[q][p] + m)
                    elif ep and t == ep:
                        caps.append(MVV[1][1] + (fr | t << 6))
            elif pt == 1:
                for t in KN[fr]:
                    q = b[t]
                    if not q:
                        quiets.append((H[t] << 16) + (fr | t << 6))
                    elif not lo <= q <= hi:
                        caps.append(MVV[q][p] + (fr | t << 6))
            elif pt == 5:
                bad = KSET[ok]
                for t in KG[fr]:
                    if t in bad:
                        continue
                    q = b[t]
                    if not q:
                        quiets.append((H[t] << 16) + (fr | t << 6))
                    elif not lo <= q <= hi:
                        caps.append(MVV[q][p] + (fr | t << 6))
            else:
                for ray in RAYS[pt][fr]:
                    for t in ray:
                        q = b[t]
                        if q:
                            if not lo <= q <= hi:
                                caps.append(MVV[q][p] + (fr | t << 6))
                            break
                        quiets.append((H[t] << 16) + (fr | t << 6))
    if cr and not inc:
        if side:
            ks, qs_, base = cr & 4, cr & 8, 56
        else:
            ks, qs_, base = cr & 1, cr & 2, 0
        bad = KSET[ok]
        H = hist[hi]
        if ks and not b[base + 5] and not b[base + 6]:
            if (base + 5 not in bad and base + 6 not in bad
                    and not attacked(b, base + 5, side ^ 1)):
                t = base + 6
                quiets.append((H[t] + 200 << 16) + (base + 4 | t << 6))
        if qs_ and not b[base + 1] and not b[base + 2] and not b[base + 3]:
            if (base + 3 not in bad and base + 2 not in bad
                    and not attacked(b, base + 3, side ^ 1)):
                t = base + 2
                quiets.append((H[t] + 200 << 16) + (base + 4 | t << 6))
    return caps, quiets


def gen_caps(b, side, ep, ok):
    """Captures and queen promotions; None if the enemy king can be taken."""
    caps = []
    if side:
        lo, hi, ek = 7, 12, 6
    else:
        lo, hi, ek = 1, 6, 12
    for fr, p in enumerate(b):
        if lo <= p <= hi:
            pt = p - lo
            if pt == 0:
                if side:
                    t = fr - 8
                    last = t < 8
                else:
                    t = fr + 8
                    last = t >= 56
                if last and not b[t]:
                    caps.append(QPROMO + (fr | t << 6 | 5 << 12))
                for t in PCAP[side][fr]:
                    q = b[t]
                    if q:
                        if not lo <= q <= hi:
                            if q == ek:
                                return None
                            if last:
                                caps.append(QPROMO + MVV[q][p] + (fr | t << 6 | 5 << 12))
                            else:
                                caps.append(MVV[q][p] + (fr | t << 6))
                    elif ep and t == ep:
                        caps.append(MVV[1][1] + (fr | t << 6))
            elif pt == 1:
                for t in KN[fr]:
                    q = b[t]
                    if q and not lo <= q <= hi:
                        if q == ek:
                            return None
                        caps.append(MVV[q][p] + (fr | t << 6))
            elif pt == 5:
                for t in KG[fr]:
                    q = b[t]
                    if q and not lo <= q <= hi and t not in KSET[ok]:
                        caps.append(MVV[q][p] + (fr | t << 6))
            else:
                for ray in RAYS[pt][fr]:
                    for t in ray:
                        q = b[t]
                        if q:
                            if not lo <= q <= hi:
                                if q == ek:
                                    return None
                                caps.append(MVV[q][p] + (fr | t << 6))
                            break
    return caps


# ---------------------------------------------------------------- search
def qsearch(pos, alpha, beta):
    global nodes
    nodes += 1
    if not nodes & 63 and clock() > deadline:
        raise Timeout
    b, side, cr, ep, h, pk, sc, k, ok, hm = pos
    ev = evaluate(b, side, pk, sc, k, ok, hm)
    if ev >= beta:
        return ev
    best = ev
    if ev > alpha:
        alpha = ev
    caps = gen_caps(b, side, ep, ok)
    if caps is None:
        return MATE
    caps.sort(reverse=True)
    for x in caps:
        m = x & 0xFFFF
        if not m >> 12:
            fr = m & 63
            to = m >> 6
            q = b[to]
            if ev + (V[q] if q else 100) + 150 <= alpha:
                continue
            if q and V[b[fr]] > V[q] and see(b, fr, to, side) < 0:
                continue
        v = -qsearch(make(pos, m), -beta, -alpha)
        if v > best:
            best = v
            if v > alpha:
                alpha = v
                if v >= beta:
                    break
    return best


def ordered(b, side, cr, ep, k, ok, inc, tm, ply):
    if tm:
        yield tm
    saved = []
    boost = 1 << 30
    for m in killers[ply]:
        if m:
            H = hist[b[m & 63]]
            t = (m >> 6) & 63
            saved.append((H, t, H[t]))
            H[t] += boost
        boost >>= 1
    caps, quiets = gen(b, side, cr, ep, k, ok, inc)
    for H, t, old in reversed(saved):
        H[t] = old
    bad = []
    caps.sort(reverse=True)
    for x in caps:
        m = x & 0xFFFF
        if m == tm:
            continue
        if not m >> 12:
            fr = m & 63
            to = m >> 6
            q = b[to]
            if q and V[b[fr]] > V[q] and see(b, fr, to, side) < 0:
                bad.append(m | 65536)
                continue
        yield m
    quiets.sort(reverse=True)
    for x in quiets:
        m = x & 0xFFFF
        if m != tm:
            yield m
    for m in bad:
        yield m


def search(pos, depth, alpha, beta, ply, null_ok):
    global nodes
    b, side, cr, ep, h, pk, sc, k, ok, hm = pos
    if h in rep or hm >= 100:
        return 0
    opp = side ^ 1
    inc = attacked(b, k, opp)
    if inc and ply < 50:
        depth += 1
    if depth <= 0:
        return qsearch(pos, alpha, beta)
    nodes += 1
    if not nodes & 63 and clock() > deadline:
        raise Timeout

    pv = beta - alpha > 1
    tm = 0
    e = tt.get(h)
    if e is not None:
        d, f, s, tm = e
        if d >= depth and not pv:
            if s > MATEB:
                s -= ply
            elif s < -MATEB:
                s += ply
            if f == 0 or (f == 1 and s >= beta) or (f == 2 and s <= alpha):
                return s

    prune = not inc and not pv
    ev = 0
    if prune:
        ev = evaluate(b, side, pk, sc, k, ok, hm)
        if -MATEB < beta < MATEB:
            if depth <= 3 and ev - 85 * depth >= beta:
                return ev
            if depth <= 2 and ev + 230 * depth < alpha:
                v = qsearch(pos, alpha, beta)
                if v <= alpha:
                    return v
            if null_ok and depth >= 2 and ev >= beta:
                if side:
                    big = 8 in b or 9 in b or 10 in b or 11 in b
                else:
                    big = 2 in b or 3 in b or 4 in b or 5 in b
                if big:
                    r = 3 + depth // 4 + (1 if ev - beta > 200 else 0)
                    v = -search((b, opp, cr, 0, h ^ ZSIDE ^ ZEP[ep], pk, -sc, ok, k, hm + 1),
                                depth - r, -beta, 1 - beta, ply + 1, False)
                    if v >= beta:
                        return v if v < MATEB else beta
    if not tm and depth >= 4:
        depth -= 1

    rep.add(h)
    alpha0 = alpha
    best = -INF
    bm = 0
    n = 0
    tried = []
    al = ALIGN[k]
    fut = prune and depth <= 3 and ev + 80 + 90 * depth <= alpha
    lmp = LMP[depth] if prune and depth <= 3 else 999
    child = depth - 1
    for m in ordered(b, side, cr, ep, k, ok, inc, tm, ply):
        if m > 65535:
            if prune and n and depth <= 3 and best > -MATEB:
                continue
            m &= 0xFFFF
        fr = m & 63
        to = (m >> 6) & 63
        quiet = not b[to] and not m >> 12
        if quiet and n and best > -MATEB and (fut or n >= lmp):
            continue
        np = make(pos, m)
        if inc or fr == k or al[fr] or (ep and to == ep):
            if attacked(np[0], np[8], opp):
                continue
        n += 1
        if n == 1:
            v = -search(np, child, -beta, -alpha, ply + 1, True)
        else:
            r = 0
            if quiet and n > 3 and depth >= 3 and not inc:
                r = LMR[depth if depth < 80 else 79][n]
                if r and (pv or hist[b[fr]][to] > 1500):
                    r -= 1
            v = -search(np, child - r, -alpha - 1, -alpha, ply + 1, True)
            if r and v > alpha:
                v = -search(np, child, -alpha - 1, -alpha, ply + 1, True)
            if alpha < v < beta:
                v = -search(np, child, -beta, -alpha, ply + 1, True)
        if v > best:
            best = v
            if v > alpha:
                bm = m
                alpha = v
                if v >= beta:
                    if quiet:
                        kl = killers[ply]
                        if kl[0] != m:
                            kl[1] = kl[0]
                            kl[0] = m
                        bo = min(depth * depth * 8, 800)
                        H = hist[b[fr]]
                        H[to] += bo - (H[to] * bo >> 12)
                        for x in tried:
                            H = hist[b[x & 63]]
                            t = (x >> 6) & 63
                            H[t] -= bo + (H[t] * bo >> 12)
                    break
        if quiet:
            tried.append(m)
    rep.discard(h)
    if not n:
        return ply - MATE if inc else 0
    s = best
    if s > MATEB:
        s += ply
    elif s < -MATEB:
        s -= ply
    tt[h] = (depth, 1 if best >= beta else (0 if best > alpha0 else 2), s, bm or tm)
    return best


# ---------------------------------------------------------------- interface
def read_board(board):
    """Return list board, side, castling, ep, hash, pawn/king key."""
    b = [0] * 64
    w = board.occupied_co[chess.WHITE]
    h = pk = 0
    pt = 0
    for bb in (board.pawns, board.knights, board.bishops,
               board.rooks, board.queens, board.kings):
        pt += 1
        while bb:
            low = bb & -bb
            bb ^= low
            s = low.bit_length() - 1
            p = pt if w & low else pt + 6
            b[s] = p
            z = Z[p][s]
            h ^= z
            if pt == 1 or pt == 6:
                pk ^= z
    side = 0 if board.turn else 1
    c = board.castling_rights
    cr = 0
    if c & chess.BB_H1:
        cr |= 1
    if c & chess.BB_A1:
        cr |= 2
    if c & chess.BB_H8:
        cr |= 4
    if c & chess.BB_A8:
        cr |= 8
    ep = 0
    if board.ep_square is not None:
        mine = 7 if side else 1
        for s in PCAP[side ^ 1][board.ep_square]:
            if b[s] == mine:
                ep = board.ep_square
    # ZC[0] serves as the base value for "no rights", consistent with make()
    h ^= ZC[cr] ^ ZEP[ep]
    if side:
        h ^= ZSIDE
    return b, side, cr, ep, h, pk


def think(board, legal, result):
    if len(tt) > 130000:
        tt.clear()
    for H in hist:
        for i in range(64):
            H[i] >>= 1
    for kl in killers:
        kl[0] = kl[1] = 0
    rep.clear()

    b, side, cr, ep, h, pk = read_board(board)
    ph = 0
    mat = 0
    for p in b:
        if p:
            t = (p - 1) % 6
            ph += (0, 1, 1, 2, 4, 0)[t]
            mat += _EV[t] if p < 7 else -_EV[t]
    ph = min(ph, 24)
    mop = 0
    if ph <= 8 and abs(mat) >= 400:
        mop = 1 if mat > 0 else -1
    set_phase(ph, mop)
    sc = 0
    for s, p in enumerate(b):
        if p:
            sc += PST[p][s] if p < 7 else -PST[p][s]
    if side:
        sc = -sc
    k, ok = b.index(6), b.index(12)
    if side:
        k, ok = ok, k
    pos = (b, side, cr, ep, h, pk, sc, k, ok, board.halfmove_clock)

    rep.add(h)
    for _ in range(min(board.halfmove_clock, len(board.move_stack), 100)):
        board.pop()
        rep.add(read_board(board)[4])

    # root moves: [code, child position, quiet, python-chess move, score]
    moves = []
    for mv in legal:
        fr, to = mv.from_square, mv.to_square
        m = fr | to << 6 | (mv.promotion or 0) << 12
        moves.append([m, make(pos, m), not b[to] and not mv.promotion, mv, -INF])

    best_v = -INF
    for r in moves:
        r[4] = -search(r[1], 0, -INF, INF, 1, True)
        if r[4] > best_v:
            best_v = r[4]
            result[0] = r[3]
    moves.sort(key=lambda r: -r[4])
    score = best_v
    e = tt.get(h)
    if e is not None and e[3]:
        for i, r in enumerate(moves):
            if r[0] == e[3]:
                moves.insert(0, moves.pop(i))
                result[0] = r[3]
                break

    for depth in range(2, 60):
        if depth >= 4 and abs(score) < MATEB:
            a, z = score - 35, score + 35
        else:
            a, z = -INF, INF
        while True:
            al = a
            bv = -INF
            bi = -1
            for i, r in enumerate(moves):
                np = r[1]
                if i == 0:
                    v = -search(np, depth - 1, -z, -al, 1, True)
                else:
                    red = 1 if depth >= 4 and i >= 5 and r[2] else 0
                    v = -search(np, depth - 1 - red, -al - 1, -al, 1, True)
                    if red and v > al:
                        v = -search(np, depth - 1, -al - 1, -al, 1, True)
                    if al < v < z:
                        v = -search(np, depth - 1, -z, -al, 1, True)
                if v > bv:
                    bv = v
                    if v > al:
                        al = v
                        bi = i
                        result[0] = r[3]
                        if v >= z:
                            break
            if bi > 0:
                moves.insert(0, moves.pop(bi))
            if bv <= a and a > -INF:
                a = -INF
                continue
            if bv >= z and z < INF:
                z = INF
                continue
            break
        score = bv
        tt[h] = (depth, 0, score, moves[0][0])
        if abs(score) > MATEB and depth > MATE - abs(score):
            break


def choose(board, seconds):
    global deadline, nodes
    start = clock()
    deadline = start + min(seconds * 0.75, max(seconds - 0.05, seconds * 0.4))
    nodes = 0
    legal = list(board.legal_moves)
    if len(legal) == 1:
        return legal[0]
    result = [legal[0]]
    try:
        think(board, legal, result)
    except Timeout:
        pass
    except Exception:
        pass
    return result[0]


set_phase(24, 0)