import chess
import time

MATE = 100000
INF = 10 ** 9
EXACT, LOWER, UPPER = 0, 1, 2
MAX_PLY = 64


class Timeout(Exception):
    pass


# ---------------------------------------------------------------------------
# PeSTO evaluation tables (indexed a8 = 0 ... h1 = 63, from white's view)
# ---------------------------------------------------------------------------
MG_VAL = [0, 82, 337, 365, 477, 1025, 0]
EG_VAL = [0, 94, 281, 297, 512, 936, 0]
PHASE_INC = [0, 0, 1, 1, 2, 4, 0]

mg_pawn = [
    0, 0, 0, 0, 0, 0, 0, 0,
    98, 134, 61, 95, 68, 126, 34, -11,
    -6, 7, 26, 31, 65, 56, 25, -20,
    -14, 13, 6, 21, 23, 12, 17, -23,
    -27, -2, -5, 12, 17, 6, 10, -25,
    -26, -4, -4, -10, 3, 3, 33, -12,
    -35, -1, -20, -23, -15, 24, 38, -22,
    0, 0, 0, 0, 0, 0, 0, 0]
eg_pawn = [
    0, 0, 0, 0, 0, 0, 0, 0,
    178, 173, 158, 134, 147, 132, 165, 187,
    94, 100, 85, 67, 56, 53, 82, 84,
    32, 24, 13, 5, -2, 4, 17, 17,
    13, 9, -3, -7, -7, -8, 3, -1,
    4, 7, -6, 1, 0, -5, -1, -8,
    13, 8, 8, 10, 13, 0, 2, -7,
    0, 0, 0, 0, 0, 0, 0, 0]
mg_knight = [
    -167, -89, -34, -49, 61, -97, -15, -107,
    -73, -41, 72, 36, 23, 62, 7, -17,
    -47, 60, 37, 65, 84, 129, 73, 44,
    -9, 17, 19, 53, 37, 69, 18, 22,
    -13, 4, 16, 13, 28, 19, 21, -8,
    -23, -9, 12, 10, 19, 17, 25, -16,
    -29, -53, -12, -3, -1, 18, -14, -19,
    -105, -21, -58, -33, -17, -28, -19, -23]
eg_knight = [
    -58, -38, -13, -28, -31, -27, -63, -99,
    -25, -8, -25, -2, -9, -25, -24, -52,
    -24, -20, 10, 9, -1, -9, -19, -41,
    -17, 3, 22, 22, 22, 11, 8, -18,
    -18, -6, 16, 25, 16, 17, 4, -18,
    -23, -3, -1, 15, 10, -3, -20, -22,
    -42, -20, -10, -5, -2, -20, -23, -44,
    -29, -51, -23, -15, -22, -18, -50, -64]
mg_bishop = [
    -29, 4, -82, -37, -25, -42, 7, -8,
    -26, 16, -18, -13, 30, 59, 18, -47,
    -16, 37, 43, 40, 35, 50, 37, -2,
    -4, 5, 19, 50, 37, 37, 7, -2,
    -6, 13, 13, 26, 34, 12, 10, 4,
    0, 15, 15, 15, 14, 27, 18, 10,
    4, 15, 16, 0, 7, 21, 33, 1,
    -33, -3, -14, -21, -13, -12, -39, -21]
eg_bishop = [
    -14, -21, -11, -8, -7, -9, -17, -24,
    -8, -4, 7, -12, -3, -13, -4, -14,
    2, -8, 0, -1, -2, 6, 0, 4,
    -3, 9, 12, 9, 14, 10, 3, 2,
    -6, 3, 13, 19, 7, 10, -3, -9,
    -12, -3, 8, 10, 13, 3, -7, -15,
    -14, -18, -7, -1, 4, -9, -15, -27,
    -23, -9, -23, -5, -9, -16, -5, -17]
mg_rook = [
    32, 42, 32, 51, 63, 9, 31, 43,
    27, 32, 58, 62, 80, 67, 26, 44,
    -5, 19, 26, 36, 17, 45, 61, 16,
    -24, -11, 7, 26, 24, 35, -8, -20,
    -36, -26, -12, -1, 9, -7, 6, -23,
    -45, -25, -16, -17, 3, 0, -5, -33,
    -44, -16, -20, -9, -1, 11, -6, -71,
    -19, -13, 1, 17, 16, 7, -37, -26]
eg_rook = [
    13, 10, 18, 15, 12, 12, 8, 5,
    11, 13, 13, 11, -3, 3, 8, 3,
    7, 7, 7, 5, 4, -3, -5, -3,
    4, 3, 13, 1, 2, 1, -1, 2,
    3, 5, 8, 4, -5, -6, -8, -11,
    -4, 0, -5, -1, -7, -12, -8, -16,
    -6, -6, 0, 2, -9, -9, -11, -3,
    -9, 2, 3, -1, -5, -13, 4, -20]
mg_queen = [
    -28, 0, 29, 12, 59, 44, 43, 45,
    -24, -39, -5, 1, -16, 57, 28, 54,
    -13, -17, 7, 8, 29, 56, 47, 57,
    -27, -27, -16, -16, -1, 17, -2, 1,
    -9, -26, -9, -10, -2, -4, 3, -3,
    -14, 2, -11, -2, -5, 2, 14, 5,
    -35, -8, 11, 2, 8, 15, -3, 1,
    -1, -18, -9, 10, -15, -25, -31, -50]
eg_queen = [
    -9, 22, 22, 27, 27, 19, 10, 20,
    -17, 20, 32, 41, 58, 25, 30, 0,
    -20, 6, 9, 49, 47, 35, 19, 9,
    3, 22, 24, 45, 57, 40, 57, 36,
    -18, 28, 19, 47, 31, 34, 39, 23,
    -16, -27, 15, 6, 9, 17, 10, 5,
    -22, -23, -30, -16, -16, -23, -36, -32,
    -33, -28, -22, -43, -5, -32, -20, -41]
mg_king = [
    -65, 23, 16, -15, -56, -34, 2, 13,
    29, -1, -20, -7, -8, -4, -38, -29,
    -9, 24, 2, -16, -20, 6, 22, -22,
    -17, -20, -12, -27, -30, -25, -14, -36,
    -49, -1, -27, -39, -46, -44, -33, -51,
    -14, -14, -22, -46, -44, -30, -15, -27,
    1, 7, -8, -64, -43, -16, 9, 8,
    -15, 36, 12, -54, 8, -28, 24, 14]
eg_king = [
    -74, -35, -18, -18, -11, 15, 4, -17,
    -12, 17, 14, 17, 17, 38, 23, 11,
    10, 17, 23, 15, 20, 45, 44, 13,
    -8, 22, 24, 27, 26, 33, 26, 3,
    -18, -4, 21, 24, 27, 23, 9, -11,
    -19, -3, 11, 21, 23, 16, 7, -9,
    -27, -11, 4, 13, 14, 4, -5, -17,
    -53, -34, -21, -11, -28, -14, -24, -43]

MG_T = [None, mg_pawn, mg_knight, mg_bishop, mg_rook, mg_queen, mg_king]
EG_T = [None, eg_pawn, eg_knight, eg_bishop, eg_rook, eg_queen, eg_king]

# MG[color][pt][sq] with chess square indexing (a1 = 0)
MG = [[None] * 7, [None] * 7]
EG = [[None] * 7, [None] * 7]
for pt in range(1, 7):
    for color in (chess.WHITE, chess.BLACK):
        mgl, egl = [], []
        for sq in range(64):
            idx = sq ^ 56 if color == chess.WHITE else sq
            mgl.append(MG_VAL[pt] + MG_T[pt][idx])
            egl.append(EG_VAL[pt] + EG_T[pt][idx])
        MG[color][pt] = mgl
        EG[color][pt] = egl

# Passed pawn masks
PASSED_MASK = [[0] * 64, [0] * 64]
for sq in range(64):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    wm, bm = 0, 0
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(r + 1, 8):
                wm |= 1 << chess.square(ff, rr)
            for rr in range(0, r):
                bm |= 1 << chess.square(ff, rr)
    PASSED_MASK[chess.WHITE][sq] = wm
    PASSED_MASK[chess.BLACK][sq] = bm
PASSED_MG = [0, 2, 5, 10, 20, 35, 55, 0]
PASSED_EG = [0, 5, 10, 20, 35, 60, 100, 0]

CENTER_DIST = [0] * 64
for sq in range(64):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    CENTER_DIST[sq] = max(3 - f, f - 4) + max(3 - r, r - 4)

PIECE_VAL = [0, 100, 320, 330, 500, 900, 20000]

scan = chess.scan_forward
popcount = chess.popcount


def evaluate(board):
    mg = [0, 0]
    eg = [0, 0]
    phase = 0
    pawns = board.pawns
    bbs = (None, pawns, board.knights, board.bishops,
           board.rooks, board.queens, board.kings)
    for color in (chess.WHITE, chess.BLACK):
        occ = board.occupied_co[color]
        mgc = 0
        egc = 0
        MGc = MG[color]
        EGc = EG[color]
        for pt in range(1, 7):
            bb = bbs[pt] & occ
            if not bb:
                continue
            mt = MGc[pt]
            et = EGc[pt]
            for sq in scan(bb):
                mgc += mt[sq]
                egc += et[sq]
            if PHASE_INC[pt]:
                phase += PHASE_INC[pt] * popcount(bb)
        if popcount(bbs[3] & occ) >= 2:
            mgc += 30
            egc += 50
        # passed pawns
        opp_pawns = pawns & board.occupied_co[not color]
        pm = PASSED_MASK[color]
        for sq in scan(pawns & occ):
            if not (pm[sq] & opp_pawns):
                r = chess.square_rank(sq)
                if color == chess.BLACK:
                    r = 7 - r
                mgc += PASSED_MG[r]
                egc += PASSED_EG[r]
        mg[color] = mgc
        eg[color] = egc

    mg_score = mg[1] - mg[0]
    eg_score = eg[1] - eg[0]

    # mop-up: drive the lone king to the edge
    if phase <= 8 and abs(eg_score) > 300:
        strong = chess.WHITE if eg_score > 0 else chess.BLACK
        weak = not strong
        if not (pawns & board.occupied_co[weak]):
            wk = board.king(weak)
            sk = board.king(strong)
            if wk is not None and sk is not None:
                bonus = 12 * CENTER_DIST[wk] + 4 * (14 - chess.square_distance(wk, sk) * 2)
                eg_score += bonus if strong == chess.WHITE else -bonus

    if phase > 24:
        phase = 24
    score = (mg_score * phase + eg_score * (24 - phase)) // 24
    score = score if board.turn == chess.WHITE else -score
    return score + 10


class Engine:
    def __init__(self):
        self.tt = {}
        self.history = {}
        self.killers = [[None, None] for _ in range(MAX_PLY + 20)]

    def check_time(self):
        if time.perf_counter() > self.deadline:
            raise Timeout()

    def qs(self, alpha, beta, ply):
        board = self.board
        self.nodes += 1
        if (self.nodes & 15) == 0:
            self.check_time()
        if board.is_check():
            moves = list(board.legal_moves)
            if not moves:
                return -MATE + ply
            if ply >= MAX_PLY:
                return evaluate(board)
            best = -INF
            moves.sort(key=lambda m: self.cap_score(m), reverse=True)
            for m in moves:
                board.push(m)
                s = -self.qs(-beta, -alpha, ply + 1)
                board.pop()
                if s > best:
                    best = s
                    if s > alpha:
                        alpha = s
                        if s >= beta:
                            break
            return best

        stand = evaluate(board)
        if stand >= beta or ply >= MAX_PLY:
            return stand
        if stand > alpha:
            alpha = stand
        best = stand
        opp = not board.turn
        cand = []
        for m in board.generate_legal_captures():
            victim = board.piece_type_at(m.to_square) or 1
            attacker = board.piece_type_at(m.from_square)
            gain = PIECE_VAL[victim] + (800 if m.promotion else 0)
            if stand + gain + 200 < alpha:
                continue
            if attacker != 6 and PIECE_VAL[attacker] > PIECE_VAL[victim] + 50 and \
                    board.is_attacked_by(opp, m.to_square):
                continue
            cand.append((victim * 10 - attacker + (90 if m.promotion else 0), m))
        own_pawns = board.pawns & board.occupied_co[board.turn]
        for m in board.generate_legal_moves(own_pawns, chess.BB_RANK_1 | chess.BB_RANK_8):
            if m.promotion == chess.QUEEN and not board.is_capture(m):
                cand.append((80, m))
        cand.sort(key=lambda x: x[0], reverse=True)
        for _, m in cand:
            board.push(m)
            s = -self.qs(-beta, -alpha, ply + 1)
            board.pop()
            if s > best:
                best = s
                if s > alpha:
                    alpha = s
                    if s >= beta:
                        break
        return best

    def cap_score(self, m):
        board = self.board
        if board.is_capture(m):
            victim = board.piece_type_at(m.to_square) or 1
            return 1000 + victim * 10 - board.piece_type_at(m.from_square)
        return 0

    def order(self, moves, ttmove, ply):
        board = self.board
        killers = self.killers[ply] if ply < len(self.killers) else (None, None)
        hist = self.history
        scored = []
        for m in moves:
            if m == ttmove:
                s = 10000000
            elif board.is_capture(m):
                victim = board.piece_type_at(m.to_square) or 1
                s = 1000000 + victim * 10 - board.piece_type_at(m.from_square)
            elif m.promotion:
                s = 900000 + m.promotion
            elif m == killers[0]:
                s = 800000
            elif m == killers[1]:
                s = 799999
            else:
                s = hist.get((m.from_square << 6) | m.to_square, 0)
            scored.append((s, m))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [m for _, m in scored]

    def negamax(self, depth, alpha, beta, ply, can_null):
        board = self.board
        self.nodes += 1
        if (self.nodes & 7) == 0:
            self.check_time()
        in_check = board.is_check()
        if in_check and ply < MAX_PLY:
            depth += 1
        if depth <= 0 or ply >= MAX_PLY:
            return self.qs(alpha, beta, ply)
        if board.halfmove_clock >= 100:
            return 0
        key = board._transposition_key()
        if self.rep.get(key, 0):
            return 0

        alpha_orig = alpha
        ttmove = None
        e = self.tt.get(key)
        if e is not None:
            d, s, f, mv = e
            ttmove = mv
            if d >= depth:
                if s > MATE - 1000:
                    s -= ply
                elif s < -MATE + 1000:
                    s += ply
                if f == EXACT:
                    return s
                if f == LOWER and s >= beta:
                    return s
                if f == UPPER and s <= alpha:
                    return s

        pv = beta - alpha > 1
        ev = None
        if not in_check and not pv:
            ev = evaluate(board)
            if depth <= 3 and ev - 100 * depth >= beta and abs(beta) < MATE - 1000:
                return ev
            if can_null and depth >= 3 and ev >= beta and \
                    (board.occupied_co[board.turn] & ~(board.pawns | board.kings)):
                board.push(chess.Move.null())
                s = -self.negamax(depth - 3, -beta, -beta + 1, ply + 1, False)
                board.pop()
                if s >= beta:
                    return beta if s > MATE - 1000 else s

        moves = list(board.legal_moves)
        if not moves:
            return -MATE + ply if in_check else 0

        futile = (not pv and not in_check and depth <= 2 and ev is not None
                  and ev + 150 * depth <= alpha)

        moves = self.order(moves, ttmove, ply)
        best = -INF
        best_move = None
        self.rep[key] = self.rep.get(key, 0) + 1
        for i, m in enumerate(moves):
            is_cap = board.is_capture(m)
            quiet = not is_cap and not m.promotion
            board.push(m)
            gives_check = board.is_check()
            if futile and quiet and i > 0 and not gives_check:
                board.pop()
                continue
            if i == 0:
                s = -self.negamax(depth - 1, -beta, -alpha, ply + 1, True)
            else:
                r = 0
                if depth >= 3 and i >= 3 and quiet and not in_check and not gives_check:
                    r = 1 if i < 8 else 2
                    if r > depth - 2:
                        r = depth - 2
                s = -self.negamax(depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
                if s > alpha and r > 0:
                    s = -self.negamax(depth - 1, -alpha - 1, -alpha, ply + 1, True)
                if s > alpha and s < beta:
                    s = -self.negamax(depth - 1, -beta, -alpha, ply + 1, True)
            board.pop()
            if s > best:
                best = s
                best_move = m
                if s > alpha:
                    alpha = s
                    if s >= beta:
                        if quiet:
                            k = self.killers[ply]
                            if k[0] != m:
                                k[1] = k[0]
                                k[0] = m
                            hk = (m.from_square << 6) | m.to_square
                            self.history[hk] = self.history.get(hk, 0) + depth * depth
                        break
        self.rep[key] -= 1

        if best == -INF:
            # all moves pruned (shouldn't happen since i==0 never pruned)
            best = alpha_orig
        if best <= alpha_orig:
            flag = UPPER
        elif best >= beta:
            flag = LOWER
        else:
            flag = EXACT
        st = best
        if st > MATE - 1000:
            st += ply
        elif st < -MATE + 1000:
            st -= ply
        self.tt[key] = (depth, st, flag, best_move)
        return best

    def search(self, board, seconds):
        start = time.perf_counter()
        self.board = board
        self.deadline = start + seconds * 0.55
        soft = start + seconds * 0.28
        self.nodes = 0
        legal = list(board.legal_moves)
        if not legal:
            return None
        if len(legal) == 1:
            return legal[0]

        if len(self.tt) > 400000:
            self.tt.clear()
        # age history
        for k in list(self.history.keys()):
            self.history[k] //= 4
        self.killers = [[None, None] for _ in range(MAX_PLY + 20)]

        # repetition history
        self.rep = {}
        try:
            b = board.copy()
            n = 0
            while b.move_stack and n < board.halfmove_clock + 1:
                b.pop()
                k = b._transposition_key()
                self.rep[k] = self.rep.get(k, 0) + 1
                n += 1
        except Exception:
            self.rep = {}

        root_key = board._transposition_key()
        e = self.tt.get(root_key)
        ttmove = e[3] if e else None
        moves = self.order(legal, ttmove, 0)
        best_move = moves[0]
        self.rep[root_key] = self.rep.get(root_key, 0) + 1

        depth = 1
        while depth <= 30:
            iter_best = None
            try:
                alpha = -INF
                beta = INF
                for i, m in enumerate(moves):
                    board.push(m)
                    if i == 0:
                        s = -self.negamax(depth - 1, -beta, -alpha, 1, True)
                    else:
                        s = -self.negamax(depth - 1, -alpha - 1, -alpha, 1, True)
                        if s > alpha:
                            s = -self.negamax(depth - 1, -beta, -alpha, 1, True)
                    board.pop()
                    if s > alpha:
                        alpha = s
                        iter_best = m
            except Timeout:
                if iter_best is not None:
                    best_move = iter_best
                break
            if iter_best is not None:
                best_move = iter_best
                moves.remove(iter_best)
                moves.insert(0, iter_best)
            if alpha > MATE - 1000:
                break
            if time.perf_counter() > soft:
                break
            depth += 1
        return best_move


_engine = Engine()


def choose(board, seconds):
    global _engine
    fallback = None
    try:
        for m in board.legal_moves:
            fallback = m
            break
        work = board.copy()
        mv = _engine.search(work, seconds)
        if mv is not None and board.is_legal(mv):
            return mv
    except Exception:
        _engine = Engine()
    return fallback