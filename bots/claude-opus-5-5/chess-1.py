import time
import chess

try:
    import chess.polyglot as _poly
except Exception:
    _poly = None

MATE = 100000
INF = 10 ** 9


class Timeout(Exception):
    pass


# ----------------------------------------------------------------------
# Evaluation tables
# ----------------------------------------------------------------------
MG_VAL = [0, 82, 337, 365, 477, 1025, 0]
EG_VAL = [0, 94, 281, 297, 512, 936, 0]
PHASE_W = [0, 0, 1, 1, 2, 4, 0]

# Tables are written from White's view, rank 8 first (index 0 = a8).
P_T = [
    0, 0, 0, 0, 0, 0, 0, 0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5, 5, 10, 25, 25, 10, 5, 5,
    0, 0, 0, 20, 20, 0, 0, 0,
    5, -5, -10, 0, 0, -10, -5, 5,
    5, 10, 10, -20, -20, 10, 10, 5,
    0, 0, 0, 0, 0, 0, 0, 0]
N_T = [
    -50, -40, -30, -30, -30, -30, -40, -50,
    -40, -20, 0, 0, 0, 0, -20, -40,
    -30, 0, 10, 15, 15, 10, 0, -30,
    -30, 5, 15, 20, 20, 15, 5, -30,
    -30, 0, 15, 20, 20, 15, 0, -30,
    -30, 5, 10, 15, 15, 10, 5, -30,
    -40, -20, 0, 5, 5, 0, -20, -40,
    -50, -40, -30, -30, -30, -30, -40, -50]
B_T = [
    -20, -10, -10, -10, -10, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 10, 10, 5, 0, -10,
    -10, 5, 5, 10, 10, 5, 5, -10,
    -10, 0, 10, 10, 10, 10, 0, -10,
    -10, 10, 10, 10, 10, 10, 10, -10,
    -10, 5, 0, 0, 0, 0, 5, -10,
    -20, -10, -10, -10, -10, -10, -10, -20]
R_T = [
    0, 0, 0, 0, 0, 0, 0, 0,
    5, 10, 10, 10, 10, 10, 10, 5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    0, 0, 0, 5, 5, 0, 0, 0]
Q_T = [
    -20, -10, -10, -5, -5, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 5, 5, 5, 0, -10,
    -5, 0, 5, 5, 5, 5, 0, -5,
    0, 0, 5, 5, 5, 5, 0, -5,
    -10, 5, 5, 5, 5, 5, 0, -10,
    -10, 0, 5, 0, 0, 0, 0, -10,
    -20, -10, -10, -5, -5, -10, -10, -20]
K_MG = [
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -20, -30, -30, -40, -40, -30, -30, -20,
    -10, -20, -20, -20, -20, -20, -20, -10,
    20, 20, 0, 0, 0, 0, 20, 20,
    20, 30, 10, 0, 0, 10, 30, 20]
K_EG = [
    -50, -40, -30, -20, -20, -30, -40, -50,
    -30, -20, -10, 0, 0, -10, -20, -30,
    -30, -10, 20, 30, 30, 20, -10, -30,
    -30, -10, 30, 40, 40, 30, -10, -30,
    -30, -10, 30, 40, 40, 30, -10, -30,
    -30, -10, 20, 30, 30, 20, -10, -30,
    -30, -30, 0, 0, 0, 0, -30, -30,
    -50, -30, -30, -30, -30, -30, -30, -50]
P_EG = [
    0, 0, 0, 0, 0, 0, 0, 0,
    80, 80, 80, 80, 80, 80, 80, 80,
    50, 50, 50, 50, 50, 50, 50, 50,
    30, 30, 30, 30, 30, 30, 30, 30,
    15, 15, 15, 15, 15, 15, 15, 15,
    5, 5, 5, 5, 5, 5, 5, 5,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0]

MG_TABLES = [None, P_T, N_T, B_T, R_T, Q_T, K_MG]
EG_TABLES = [None, P_EG, N_T, B_T, R_T, Q_T, K_EG]

# MGT[color][pt][sq]; color index 1 = white, 0 = black
MGT = [[None] * 7, [None] * 7]
EGT = [[None] * 7, [None] * 7]
for _pt in range(1, 7):
    for _c in (0, 1):
        mg_l = []
        eg_l = []
        for _sq in range(64):
            idx = _sq ^ 56 if _c == 1 else _sq
            mg_l.append(MG_VAL[_pt] + MG_TABLES[_pt][idx])
            eg_l.append(EG_VAL[_pt] + EG_TABLES[_pt][idx])
        MGT[_c][_pt] = mg_l
        EGT[_c][_pt] = eg_l

PASS_W = [0] * 64
PASS_B = [0] * 64
for _sq in range(64):
    f = _sq & 7
    r = _sq >> 3
    mw = 0
    mb = 0
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(r + 1, 8):
                mw |= 1 << (rr * 8 + ff)
            for rr in range(0, r):
                mb |= 1 << (rr * 8 + ff)
    PASS_W[_sq] = mw
    PASS_B[_sq] = mb
PASSED_BONUS_EG = [0, 10, 15, 25, 45, 75, 120, 0]
PASSED_BONUS_MG = [0, 5, 8, 12, 20, 35, 60, 0]

CMD = []
for _sq in range(64):
    f = _sq & 7
    r = _sq >> 3
    CMD.append(max(3 - f, f - 4) + max(3 - r, r - 4))

PIECE_ORDER_VAL = [0, 100, 320, 330, 500, 900, 20000]


def evaluate(board):
    occW = board.occupied_co[True]
    occB = board.occupied_co[False]
    mg = 0
    eg = 0
    phase = 0
    for pt, bb_all in ((1, board.pawns), (2, board.knights), (3, board.bishops),
                       (4, board.rooks), (5, board.queens), (6, board.kings)):
        tw_m = MGT[1][pt]
        tw_e = EGT[1][pt]
        tb_m = MGT[0][pt]
        tb_e = EGT[0][pt]
        pw = PHASE_W[pt]
        b = bb_all & occW
        while b:
            lsb = b & -b
            sq = lsb.bit_length() - 1
            mg += tw_m[sq]
            eg += tw_e[sq]
            phase += pw
            b ^= lsb
        b = bb_all & occB
        while b:
            lsb = b & -b
            sq = lsb.bit_length() - 1
            mg -= tb_m[sq]
            eg -= tb_e[sq]
            phase += pw
            b ^= lsb

    wp = board.pawns & occW
    bp = board.pawns & occB
    b = wp
    while b:
        lsb = b & -b
        sq = lsb.bit_length() - 1
        if not (bp & PASS_W[sq]):
            r = sq >> 3
            mg += PASSED_BONUS_MG[r]
            eg += PASSED_BONUS_EG[r]
        b ^= lsb
    b = bp
    while b:
        lsb = b & -b
        sq = lsb.bit_length() - 1
        if not (wp & PASS_B[sq]):
            r = 7 - (sq >> 3)
            mg -= PASSED_BONUS_MG[r]
            eg -= PASSED_BONUS_EG[r]
        b ^= lsb

    bish = board.bishops
    if bin(bish & occW).count("1") >= 2:
        mg += 30
        eg += 50
    if bin(bish & occB).count("1") >= 2:
        mg -= 30
        eg -= 50

    if phase > 24:
        phase = 24
    score = (mg * phase + eg * (24 - phase)) // 24

    # mop-up in simplified endings
    if phase <= 6 and abs(score) > 250:
        wk = board.king(True)
        bk = board.king(False)
        if wk is not None and bk is not None:
            dist = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
            if score > 0:
                score += 12 * CMD[bk] + 4 * (14 - dist)
            else:
                score -= 12 * CMD[wk] + 4 * (14 - dist)

    score += 10 if board.turn else -10
    return score if board.turn else -score


# ----------------------------------------------------------------------
# Search
# ----------------------------------------------------------------------
if hasattr(chess.Board, "_transposition_key"):
    def keyfn(b):
        return b._transposition_key()
else:
    def keyfn(b):
        return _poly.zobrist_hash(b)

TT = {}
EXACT, LOWER, UPPER = 0, 1, 2
NULL = chess.Move.null()

deadline = 0.0
rep = {}
killers = []
history = {}
root_best = None
root_score = 0


def qsearch(board, alpha, beta, ply):
    if time.perf_counter() > deadline:
        raise Timeout()
    stand = evaluate(board)
    if stand >= beta:
        return stand
    if stand > alpha:
        alpha = stand
    if ply > 60:
        return stand
    scored = []
    for m in board.generate_legal_captures():
        victim = board.piece_type_at(m.to_square)
        if victim is None:
            victim = 1
        if m.promotion is None and stand + PIECE_ORDER_VAL[victim] + 200 < alpha:
            continue
        attacker = board.piece_type_at(m.from_square) or 1
        scored.append((PIECE_ORDER_VAL[victim] * 10 - attacker + (8000 if m.promotion else 0), m))
    if not scored:
        return stand
    scored.sort(key=lambda x: x[0], reverse=True)
    best = stand
    for _, m in scored:
        board.push(m)
        s = -qsearch(board, -beta, -alpha, ply + 1)
        board.pop()
        if s > best:
            best = s
            if s > alpha:
                alpha = s
                if s >= beta:
                    return s
    return best


def has_non_pawn(board, color):
    occ = board.occupied_co[color]
    return bool(occ & (board.knights | board.bishops | board.rooks | board.queens))


def negamax(board, depth, alpha, beta, ply, allow_null):
    global root_best, root_score
    if time.perf_counter() > deadline:
        raise Timeout()

    key = keyfn(board)
    if ply > 0:
        if board.halfmove_clock >= 100 or rep.get(key, 0) > 0:
            return 0

    in_check = board.is_check()
    if in_check:
        depth += 1
    if depth <= 0:
        return qsearch(board, alpha, beta, ply)

    ttmove = None
    e = TT.get(key)
    if e is not None:
        edepth, escore, eflag, emove = e
        ttmove = emove
        if edepth >= depth and ply > 0:
            if escore > MATE - 1000:
                escore -= ply
            elif escore < -MATE + 1000:
                escore += ply
            if eflag == EXACT:
                return escore
            if eflag == LOWER and escore >= beta:
                return escore
            if eflag == UPPER and escore <= alpha:
                return escore

    if (allow_null and not in_check and depth >= 3 and ply > 0
            and beta < MATE - 1000 and has_non_pawn(board, board.turn)):
        if evaluate(board) >= beta:
            board.push(NULL)
            try:
                s = -negamax(board, depth - 3, -beta, -beta + 1, ply + 1, False)
            finally:
                board.pop()
            if s >= beta:
                return beta

    moves = list(board.legal_moves)
    if not moves:
        return -MATE + ply if in_check else 0

    while len(killers) <= ply:
        killers.append([None, None])
    k1, k2 = killers[ply]
    scored = []
    for m in moves:
        if m == ttmove:
            sc = 10000000
        elif board.is_capture(m):
            victim = board.piece_type_at(m.to_square) or 1
            attacker = board.piece_type_at(m.from_square) or 1
            sc = 1000000 + PIECE_ORDER_VAL[victim] * 10 - attacker
        elif m.promotion:
            sc = 900000 + m.promotion
        elif m == k1:
            sc = 800000
        elif m == k2:
            sc = 799999
        else:
            sc = history.get((board.turn, m.from_square, m.to_square), 0)
        scored.append((sc, m))
    scored.sort(key=lambda x: x[0], reverse=True)

    rep[key] = rep.get(key, 0) + 1
    best = -INF
    bestmove = None
    orig_alpha = alpha
    try:
        for i, (sc, m) in enumerate(scored):
            cap = sc >= 1000000 and m != ttmove or board.is_capture(m)
            board.push(m)
            gives_check = board.is_check()
            if i == 0:
                s = -negamax(board, depth - 1, -beta, -alpha, ply + 1, True)
            else:
                r = 0
                if depth >= 3 and i >= 3 and not cap and not m.promotion and not in_check and not gives_check:
                    r = 1 if i < 8 else 2
                    if depth - 1 - r < 1:
                        r = depth - 2
                s = -negamax(board, depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
                if s > alpha and (r > 0 or s < beta):
                    s = -negamax(board, depth - 1, -beta, -alpha, ply + 1, True)
            board.pop()
            if s > best:
                best = s
                bestmove = m
                if ply == 0:
                    root_best = m
                    root_score = s
            if s > alpha:
                alpha = s
            if alpha >= beta:
                if not cap:
                    if killers[ply][0] != m:
                        killers[ply][1] = killers[ply][0]
                        killers[ply][0] = m
                    hk = (board.turn, m.from_square, m.to_square)
                    history[hk] = history.get(hk, 0) + depth * depth
                break
    finally:
        rep[key] -= 1

    if best >= beta:
        flag = LOWER
    elif best > orig_alpha:
        flag = EXACT
    else:
        flag = UPPER
    st = best
    if st > MATE - 1000:
        st += ply
    elif st < -MATE + 1000:
        st -= ply
    TT[key] = (depth, st, flag, bestmove)
    return best


def choose(board, seconds):
    global deadline, rep, killers, history, root_best, root_score
    start = time.perf_counter()
    moves = list(board.legal_moves)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]

    try:
        seconds = float(seconds)
    except Exception:
        seconds = 0.2
    hard = seconds * 0.6
    soft = seconds * 0.3
    deadline = start + hard

    fallback = moves[0]
    try:
        if len(TT) > 400000:
            TT.clear()
        # repetition history
        rep = {}
        try:
            b2 = board.copy(stack=True)
            n = min(board.halfmove_clock, len(b2.move_stack))
            for _ in range(n):
                b2.pop()
                k = keyfn(b2)
                rep[k] = rep.get(k, 0) + 1
        except Exception:
            rep = {}
        killers = []
        history = {}
        root_best = None
        best = fallback
        for depth in range(1, 64):
            root_best = None
            try:
                score = negamax(board, depth, -INF, INF, 0, False)
                if root_best is not None:
                    best = root_best
            except Timeout:
                if root_best is not None and depth > 1:
                    best = root_best
                break
            if abs(score) > MATE - 1000:
                break
            if time.perf_counter() - start > soft:
                break
        if best not in board.legal_moves:
            best = fallback
        return best
    except Exception:
        return fallback