import chess
import time

INF = 10 ** 9
MATE = 100000
MATE_BOUND = MATE - 1000

EXACT, LOWER, UPPER = 0, 1, 2


class Timeout(Exception):
    pass


# ---------------- PeSTO evaluation tables ----------------
MG_VAL = [82, 337, 365, 477, 1025, 0]
EG_VAL = [94, 281, 297, 512, 936, 0]

MG_TABLES = [
    [0, 0, 0, 0, 0, 0, 0, 0,
     98, 134, 61, 95, 68, 126, 34, -11,
     -6, 7, 26, 31, 65, 56, 25, -20,
     -14, 13, 6, 21, 23, 12, 17, -23,
     -27, -2, -5, 12, 17, 6, 10, -25,
     -26, -4, -4, -10, 3, 3, 33, -12,
     -35, -1, -20, -23, -15, 24, 38, -22,
     0, 0, 0, 0, 0, 0, 0, 0],
    [-167, -89, -34, -49, 61, -97, -15, -107,
     -73, -41, 72, 36, 23, 62, 7, -17,
     -47, 60, 37, 65, 84, 129, 73, 44,
     -9, 17, 19, 53, 37, 69, 18, 22,
     -13, 4, 16, 13, 28, 19, 21, -8,
     -23, -9, 12, 10, 19, 17, 25, -16,
     -29, -53, -12, -3, -1, 18, -14, -19,
     -105, -21, -58, -33, -17, -28, -19, -23],
    [-29, 4, -82, -37, -25, -42, 7, -8,
     -26, 16, -18, -13, 30, 59, 18, -47,
     -16, 37, 43, 40, 35, 50, 37, -2,
     -4, 5, 19, 50, 37, 37, 7, -2,
     -6, 13, 13, 26, 34, 12, 10, 4,
     0, 15, 15, 15, 14, 27, 18, 10,
     4, 15, 16, 0, 7, 21, 33, 1,
     -33, -3, -14, -21, -13, -12, -39, -21],
    [32, 42, 32, 51, 63, 9, 31, 43,
     27, 32, 58, 62, 80, 67, 26, 44,
     -5, 19, 26, 36, 17, 45, 61, 16,
     -24, -11, 7, 26, 24, 35, -8, -20,
     -36, -26, -12, -1, 9, -7, 6, -23,
     -45, -25, -16, -17, 3, 0, -5, -33,
     -44, -16, -20, -9, -1, 11, -6, -71,
     -19, -13, 1, 17, 16, 7, -37, -26],
    [-28, 0, 29, 12, 59, 44, 43, 45,
     -24, -39, -5, 1, -16, 57, 28, 54,
     -13, -17, 7, 8, 29, 56, 47, 57,
     -27, -27, -16, -16, -1, 17, -2, 1,
     -9, -26, -9, -10, -2, -4, 3, -3,
     -14, 2, -11, -2, -5, 2, 14, 5,
     -35, -8, 11, 2, 8, 15, -3, 1,
     -1, -18, -9, 10, -15, -25, -31, -50],
    [-65, 23, 16, -15, -56, -34, 2, 13,
     29, -1, -20, -7, -8, -4, -38, -29,
     -9, 24, 2, -16, -20, 6, 22, -22,
     -17, -20, -12, -27, -30, -25, -14, -36,
     -49, -1, -27, -39, -46, -44, -33, -51,
     -14, -14, -22, -46, -44, -30, -15, -27,
     1, 7, -8, -64, -43, -16, 9, 8,
     -15, 36, 12, -54, 8, -28, 24, 14],
]
EG_TABLES = [
    [0, 0, 0, 0, 0, 0, 0, 0,
     178, 173, 158, 134, 147, 132, 165, 187,
     94, 100, 85, 67, 56, 53, 82, 84,
     32, 24, 13, 5, -2, 4, 17, 17,
     13, 9, -3, -7, -7, -8, 3, -1,
     4, 7, -6, 1, 0, -5, -1, -8,
     13, 8, 8, 10, 13, 0, 2, -7,
     0, 0, 0, 0, 0, 0, 0, 0],
    [-58, -38, -13, -28, -31, -27, -63, -99,
     -25, -8, -25, -2, -9, -25, -24, -52,
     -24, -20, 10, 9, -1, -9, -19, -41,
     -17, 3, 22, 22, 22, 11, 8, -18,
     -18, -6, 16, 25, 16, 17, 4, -18,
     -23, -3, -1, 15, 10, -3, -20, -22,
     -42, -20, -10, -5, -2, -20, -23, -44,
     -29, -51, -23, -15, -22, -18, -50, -64],
    [-14, -21, -11, -8, -7, -9, -17, -24,
     -8, -4, 7, -12, -3, -13, -4, -14,
     2, -8, 0, -1, -2, 6, 0, 4,
     -3, 9, 12, 9, 14, 10, 3, 2,
     -6, 3, 13, 19, 7, 10, -3, -9,
     -12, -3, 8, 10, 13, 3, -7, -15,
     -14, -18, -7, -1, 4, -9, -15, -27,
     -23, -9, -23, -5, -9, -16, -5, -17],
    [13, 10, 18, 15, 12, 12, 8, 5,
     11, 13, 13, 11, -3, 3, 8, 3,
     7, 7, 7, 5, 4, -3, -5, -3,
     4, 3, 13, 1, 2, 1, -1, 2,
     3, 5, 8, 4, -5, -6, -8, -11,
     -4, 0, -5, -1, -7, -12, -8, -16,
     -6, -6, 0, 2, -9, -9, -11, -3,
     -9, 2, 3, -1, -5, -13, 4, -20],
    [-9, 22, 22, 27, 27, 19, 10, 20,
     -17, 20, 32, 41, 58, 25, 30, 0,
     -20, 6, 9, 49, 47, 35, 19, 9,
     3, 22, 24, 45, 57, 40, 57, 36,
     -18, 28, 19, 47, 31, 34, 39, 23,
     -16, -27, 15, 6, 9, 17, 10, 5,
     -22, -23, -30, -16, -16, -23, -36, -32,
     -33, -28, -22, -43, -5, -32, -20, -41],
    [-74, -35, -18, -18, -11, 15, 4, -17,
     -12, 17, 14, 17, 17, 38, 23, 11,
     10, 17, 23, 15, 20, 45, 44, 13,
     -8, 22, 24, 27, 26, 33, 26, 3,
     -18, -4, 21, 24, 27, 23, 9, -11,
     -19, -3, 11, 21, 23, 16, 7, -9,
     -27, -11, 4, 13, 14, 4, -5, -17,
     -53, -34, -21, -11, -28, -14, -24, -43],
]
PHASE_INC = [0, 0, 1, 1, 2, 4, 0]

# MG[color][pt][sq], color 1 = white
MG = [[[0] * 64 for _ in range(7)] for _ in range(2)]
EG = [[[0] * 64 for _ in range(7)] for _ in range(2)]
for _pt in range(1, 7):
    for _sq in range(64):
        MG[1][_pt][_sq] = MG_VAL[_pt - 1] + MG_TABLES[_pt - 1][_sq ^ 56]
        EG[1][_pt][_sq] = EG_VAL[_pt - 1] + EG_TABLES[_pt - 1][_sq ^ 56]
        MG[0][_pt][_sq] = MG_VAL[_pt - 1] + MG_TABLES[_pt - 1][_sq]
        EG[0][_pt][_sq] = EG_VAL[_pt - 1] + EG_TABLES[_pt - 1][_sq]

WPASS = [0] * 64
BPASS = [0] * 64
for _sq in range(64):
    f, r = _sq & 7, _sq >> 3
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(r + 1, 8):
                WPASS[_sq] |= 1 << (rr * 8 + ff)
            for rr in range(0, r):
                BPASS[_sq] |= 1 << (rr * 8 + ff)
PASS_MG = [0, 5, 5, 10, 20, 35, 55, 0]
PASS_EG = [0, 10, 15, 25, 45, 75, 120, 0]

CENTER_DIST = [0] * 64
for _sq in range(64):
    f, r = _sq & 7, _sq >> 3
    CENTER_DIST[_sq] = max(3 - f, f - 4) + max(3 - r, r - 4)

PVAL = [0, 100, 320, 330, 500, 900, 20000]


def popcount(x):
    return bin(x).count("1")


def evaluate(board):
    occW = board.occupied_co[1]
    occB = board.occupied_co[0]
    pawns = board.pawns
    knights = board.knights
    bishops = board.bishops
    rooks = board.rooks
    queens = board.queens
    kings = board.kings

    if not (pawns | rooks | queens) and popcount(knights | bishops) <= 1:
        return 0

    mg = 0
    eg = 0
    phase = 0
    for pt, allbb in ((1, pawns), (2, knights), (3, bishops), (4, rooks), (5, queens), (6, kings)):
        mgt = MG[1][pt]
        egt = EG[1][pt]
        inc = PHASE_INC[pt]
        bb = allbb & occW
        while bb:
            lsb = bb & -bb
            sq = lsb.bit_length() - 1
            bb ^= lsb
            mg += mgt[sq]
            eg += egt[sq]
            phase += inc
        mgt = MG[0][pt]
        egt = EG[0][pt]
        bb = allbb & occB
        while bb:
            lsb = bb & -bb
            sq = lsb.bit_length() - 1
            bb ^= lsb
            mg -= mgt[sq]
            eg -= egt[sq]
            phase += inc

    wp = pawns & occW
    bp = pawns & occB
    bb = wp
    while bb:
        lsb = bb & -bb
        sq = lsb.bit_length() - 1
        bb ^= lsb
        if not (WPASS[sq] & bp):
            r = sq >> 3
            mg += PASS_MG[r]
            eg += PASS_EG[r]
    bb = bp
    while bb:
        lsb = bb & -bb
        sq = lsb.bit_length() - 1
        bb ^= lsb
        if not (BPASS[sq] & wp):
            r = 7 - (sq >> 3)
            mg -= PASS_MG[r]
            eg -= PASS_EG[r]

    wb = bishops & occW
    if wb and (wb & (wb - 1)):
        mg += 30
        eg += 40
    bbp = bishops & occB
    if bbp and (bbp & (bbp - 1)):
        mg -= 30
        eg -= 40

    if phase > 24:
        phase = 24
    score = (mg * phase + eg * (24 - phase)) // 24

    # mop-up in pawnless-for-loser endings
    if phase <= 8:
        wk = (kings & occW).bit_length() - 1
        bk = (kings & occB).bit_length() - 1
        kd = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
        if score > 200 and not bp:
            score += 12 * CENTER_DIST[bk] + 4 * (14 - kd)
        elif score < -200 and not wp:
            score -= 12 * CENTER_DIST[wk] + 4 * (14 - kd)

    if board.turn:
        return score + 10
    return -score + 10


# ---------------- Search ----------------
TT = {}
HISTORY = {}
KILLERS = [[None, None] for _ in range(128)]
REP = {}
NODES = 0
DEADLINE = 0.0
ROOT_BEST = None


def tkey(board):
    return board._transposition_key()


def is_cap(board, m):
    return bool(board.occupied_co[not board.turn] & (1 << m.to_square)) or board.is_en_passant(m)


def order_moves(board, moves, ttmove, ply):
    scored = []
    them = board.occupied_co[not board.turn]
    kl = KILLERS[ply] if ply < 128 else (None, None)
    for m in moves:
        if m == ttmove:
            s = 10000000
        elif them & (1 << m.to_square):
            victim = board.piece_type_at(m.to_square)
            att = board.piece_type_at(m.from_square)
            s = 1000000 + victim * 10 - att
        elif m.promotion:
            s = 900000 + m.promotion
        elif board.is_en_passant(m):
            s = 1000000 + 9
        elif m == kl[0]:
            s = 800000
        elif m == kl[1]:
            s = 790000
        else:
            s = HISTORY.get((m.from_square, m.to_square), 0)
        scored.append((s, m))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [m for _, m in scored]


def qsearch(board, alpha, beta, ply, qd):
    global NODES
    NODES += 1
    if (NODES & 63) == 0 and time.perf_counter() > DEADLINE:
        raise Timeout()

    if board.is_check() and qd < 3:
        moves = list(board.legal_moves)
        if not moves:
            return -MATE + ply
        best = -INF
        for m in order_moves(board, moves, None, min(ply, 127)):
            board.push(m)
            sc = -qsearch(board, -beta, -alpha, ply + 1, qd + 1)
            board.pop()
            if sc > best:
                best = sc
                if sc > alpha:
                    alpha = sc
                    if sc >= beta:
                        return sc
        return best

    stand = evaluate(board)
    if stand >= beta:
        return stand
    if stand > alpha:
        alpha = stand

    caps = []
    for m in board.generate_legal_captures():
        victim = board.piece_type_at(m.to_square)
        if victim is None:
            victim = 1
        if not m.promotion and stand + PVAL[victim] + 200 < alpha:
            continue
        att = board.piece_type_at(m.from_square)
        caps.append((victim * 10 - att + (80 if m.promotion else 0), m))
    caps.sort(key=lambda x: x[0], reverse=True)
    for _, m in caps:
        board.push(m)
        sc = -qsearch(board, -beta, -alpha, ply + 1, qd + 1)
        board.pop()
        if sc > alpha:
            alpha = sc
            if sc >= beta:
                return sc
    return alpha


def negamax(board, depth, alpha, beta, ply, allow_null):
    global NODES
    NODES += 1
    if (NODES & 63) == 0 and time.perf_counter() > DEADLINE:
        raise Timeout()

    key = tkey(board)
    if ply > 0:
        if REP.get(key, 0) > 0 or board.halfmove_clock >= 100:
            return 0

    in_check = board.is_check()
    if in_check:
        depth += 1
    if depth <= 0:
        return qsearch(board, alpha, beta, ply, 0)

    ttmove = None
    tte = TT.get(key)
    if tte is not None:
        d, flag, sc, mv = tte
        ttmove = mv
        if d >= depth and ply > 0:
            if sc > MATE_BOUND:
                sc -= ply
            elif sc < -MATE_BOUND:
                sc += ply
            if flag == EXACT:
                return sc
            if flag == LOWER and sc >= beta:
                return sc
            if flag == UPPER and sc <= alpha:
                return sc

    pv = beta - alpha > 1
    ev = None
    if not in_check and not pv:
        ev = evaluate(board)
        if depth <= 2 and ev - 120 * depth >= beta:
            return ev
        if allow_null and depth >= 3 and ev >= beta:
            us = board.occupied_co[board.turn]
            if us & (board.knights | board.bishops | board.rooks | board.queens):
                board.push(chess.Move.null())
                R = 3 if depth >= 6 else 2
                sc = -negamax(board, depth - 1 - R, -beta, -beta + 1, ply + 1, False)
                board.pop()
                if sc >= beta:
                    if sc > MATE_BOUND:
                        sc = beta
                    return sc

    moves = list(board.legal_moves)
    if not moves:
        return -MATE + ply if in_check else 0

    futile = (not in_check and not pv and depth == 1 and ev is not None and ev + 200 <= alpha)

    REP[key] = REP.get(key, 0) + 1
    orig_alpha = alpha
    best = -INF
    bestmove = None
    i = 0
    kp = ply if ply < 128 else 127
    for m in order_moves(board, moves, ttmove, kp):
        cap = is_cap(board, m)
        quiet = not cap and not m.promotion
        board.push(m)
        gives = board.is_check()
        if futile and quiet and not gives and i > 0:
            board.pop()
            i += 1
            continue
        if i == 0:
            sc = -negamax(board, depth - 1, -beta, -alpha, ply + 1, True)
        else:
            r = 0
            if depth >= 3 and i >= 3 and quiet and not in_check and not gives:
                r = 1
                if i >= 8:
                    r = 2
                if r > depth - 2:
                    r = depth - 2
            sc = -negamax(board, depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
            if sc > alpha and r > 0:
                sc = -negamax(board, depth - 1, -alpha - 1, -alpha, ply + 1, True)
            if sc > alpha and sc < beta:
                sc = -negamax(board, depth - 1, -beta, -alpha, ply + 1, True)
        board.pop()
        i += 1
        if sc > best:
            best = sc
            bestmove = m
            if sc > alpha:
                alpha = sc
                if ply == 0:
                    global ROOT_BEST
                    ROOT_BEST = m
                if sc >= beta:
                    if quiet:
                        kl = KILLERS[kp]
                        if kl[0] != m:
                            kl[1] = kl[0]
                            kl[0] = m
                        k = (m.from_square, m.to_square)
                        HISTORY[k] = HISTORY.get(k, 0) + depth * depth
                    break
    REP[key] -= 1

    if best == -INF:
        best = alpha

    if best >= beta:
        flag = LOWER
    elif best > orig_alpha:
        flag = EXACT
    else:
        flag = UPPER
    st = best
    if st > MATE_BOUND:
        st += ply
    elif st < -MATE_BOUND:
        st -= ply
    TT[key] = (depth, flag, st, bestmove)
    return best


def choose(board, seconds):
    global DEADLINE, NODES, REP, ROOT_BEST, KILLERS, HISTORY, TT
    start = time.perf_counter()
    moves = list(board.legal_moves)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]
    best = moves[0]
    try:
        DEADLINE = start + seconds * 0.55
        soft = start + seconds * 0.22
        NODES = 0
        if len(TT) > 400000:
            TT.clear()
        KILLERS = [[None, None] for _ in range(128)]
        for k in list(HISTORY.keys()):
            HISTORY[k] >>= 2
        REP = {}
        popped = []
        n = min(board.halfmove_clock, len(board.move_stack))
        for _ in range(n):
            popped.append(board.pop())
            k = tkey(board)
            REP[k] = REP.get(k, 0) + 1
        for m in reversed(popped):
            board.push(m)

        for depth in range(1, 64):
            ROOT_BEST = None
            try:
                sc = negamax(board, depth, -INF, INF, 0, False)
            except Timeout:
                if ROOT_BEST is not None and ROOT_BEST in moves:
                    best = ROOT_BEST
                break
            e = TT.get(tkey(board))
            if e is not None and e[3] is not None and e[3] in moves:
                best = e[3]
            elif ROOT_BEST is not None:
                best = ROOT_BEST
            if abs(sc) > MATE_BOUND and depth >= 3:
                break
            if time.perf_counter() > soft:
                break
    except Exception:
        pass
    if best not in moves:
        best = moves[0]
    return best