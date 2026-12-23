import chess
import time
import gc

# ---------------------------------------------------------------------------
# Evaluation tables (PeSTO). Each table is written with a8 first.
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

MGW = [[0] * 64 for _ in range(7)]
EGW = [[0] * 64 for _ in range(7)]
MGB = [[0] * 64 for _ in range(7)]
EGB = [[0] * 64 for _ in range(7)]
for _pt in range(1, 7):
    for _sq in range(64):
        MGW[_pt][_sq] = MG_VAL[_pt] + MG_T[_pt][_sq ^ 56]
        EGW[_pt][_sq] = EG_VAL[_pt] + EG_T[_pt][_sq ^ 56]
        MGB[_pt][_sq] = MG_VAL[_pt] + MG_T[_pt][_sq]
        EGB[_pt][_sq] = EG_VAL[_pt] + EG_T[_pt][_sq]

# Passed pawn masks
PASS_W = [0] * 64
PASS_B = [0] * 64
for _sq in range(64):
    f, r = _sq & 7, _sq >> 3
    mw = 0
    mb = 0
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(8):
                if rr > r:
                    mw |= 1 << (rr * 8 + ff)
                if rr < r:
                    mb |= 1 << (rr * 8 + ff)
    PASS_W[_sq] = mw
    PASS_B[_sq] = mb
PASSED_EG = [0, 10, 15, 25, 45, 75, 120, 0]
PASSED_MG = [0, 3, 5, 10, 20, 35, 60, 0]
FILE_MASKS = [chess.BB_FILES[i] for i in range(8)]

scan_forward = chess.scan_forward
popcount = chess.popcount
WHITE, BLACK = chess.WHITE, chess.BLACK
PAWN, KNIGHT, BISHOP, ROOK, QUEEN, KING = 1, 2, 3, 4, 5, 6
PIECE_VALUE = [0, 100, 320, 330, 500, 950, 20000]

MATE = 100000
INF = 1000000
EXACT, LOWER, UPPER = 0, 1, 2

# Transposition key function
try:
    chess.Board()._transposition_key()

    def KEY(b):
        return b._transposition_key()
except Exception:
    import chess.polyglot

    def KEY(b):
        return chess.polyglot.zobrist_hash(b)


def evaluate(b):
    occW = b.occupied_co[WHITE]
    occB = b.occupied_co[BLACK]
    mg = 0
    eg = 0
    phase = 0
    for pt, bbs in ((PAWN, b.pawns), (KNIGHT, b.knights), (BISHOP, b.bishops),
                    (ROOK, b.rooks), (QUEEN, b.queens), (KING, b.kings)):
        w = bbs & occW
        if w:
            mw = MGW[pt]
            ew = EGW[pt]
            for sq in scan_forward(w):
                mg += mw[sq]
                eg += ew[sq]
        bl = bbs & occB
        if bl:
            mb = MGB[pt]
            eb = EGB[pt]
            for sq in scan_forward(bl):
                mg -= mb[sq]
                eg -= eb[sq]
        if PHASE_INC[pt]:
            phase += popcount(bbs) * PHASE_INC[pt]

    wp = b.pawns & occW
    bp = b.pawns & occB
    for sq in scan_forward(wp):
        if not (bp & PASS_W[sq]):
            r = sq >> 3
            mg += PASSED_MG[r]
            eg += PASSED_EG[r]
    for sq in scan_forward(bp):
        if not (wp & PASS_B[sq]):
            r = 7 - (sq >> 3)
            mg -= PASSED_MG[r]
            eg -= PASSED_EG[r]
    # doubled pawns
    for fm in FILE_MASKS:
        c = popcount(wp & fm)
        if c > 1:
            mg -= 10 * (c - 1)
            eg -= 20 * (c - 1)
        c = popcount(bp & fm)
        if c > 1:
            mg += 10 * (c - 1)
            eg += 20 * (c - 1)
    # bishop pair
    if popcount(b.bishops & occW) >= 2:
        mg += 30
        eg += 45
    if popcount(b.bishops & occB) >= 2:
        mg -= 30
        eg -= 45
    # rooks on open / semi-open files
    for sq in scan_forward(b.rooks & occW):
        fm = FILE_MASKS[sq & 7]
        if not (wp & fm):
            mg += 20 if not (bp & fm) else 10
    for sq in scan_forward(b.rooks & occB):
        fm = FILE_MASKS[sq & 7]
        if not (bp & fm):
            mg -= 20 if not (wp & fm) else 10

    if phase > 24:
        phase = 24
    s = (mg * phase + eg * (24 - phase)) // 24

    # drawish scaling: side ahead without pawns and small advantage
    if s > 0 and not wp:
        if s < 400:
            s //= 4
    elif s < 0 and not bp:
        if s > -400:
            s //= 4
    s += 10 if b.turn else -10  # tempo (from white's view, side to move)
    return s if b.turn else -s


class Timeout(Exception):
    pass


class Searcher:
    def __init__(self):
        self.tt = {}
        self.history = [0] * 8192
        self.killers = [[None, None] for _ in range(130)]
        self.board = None
        self.deadline = 0.0
        self.nodes = 0
        self.seen = set()

    def order(self, b, moves, tt_move, ply):
        killers = self.killers[ply] if ply < 128 else (None, None)
        hist = self.history
        toff = 4096 if b.turn else 0
        scored = []
        for m in moves:
            if m == tt_move:
                s = 10000000
            elif b.is_capture(m):
                if b.is_en_passant(m):
                    v = PAWN
                else:
                    v = b.piece_type_at(m.to_square)
                a = b.piece_type_at(m.from_square)
                s = 1000000 + v * 10 - a
                if m.promotion:
                    s += m.promotion * 10
            elif m.promotion:
                s = 900000 + m.promotion
            elif m == killers[0]:
                s = 800000
            elif m == killers[1]:
                s = 790000
            else:
                s = hist[toff + (m.from_square << 6 | m.to_square)]
            scored.append((s, m))
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored

    def qs(self, alpha, beta, ply):
        self.nodes += 1
        if (self.nodes & 31) == 0 and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.board
        stand = evaluate(b)
        if stand >= beta:
            return stand
        if ply > 60:
            return stand
        if stand > alpha:
            alpha = stand
        caps = []
        for m in b.generate_legal_captures():
            if b.is_en_passant(m):
                v = PAWN
            else:
                v = b.piece_type_at(m.to_square)
            if not m.promotion and stand + PIECE_VALUE[v] + 200 < alpha:
                continue
            a = b.piece_type_at(m.from_square)
            caps.append((v * 10 - a + (90 if m.promotion else 0), m))
        if not caps:
            return alpha
        caps.sort(key=lambda x: x[0], reverse=True)
        for _, m in caps:
            b.push(m)
            sc = -self.qs(-beta, -alpha, ply + 1)
            b.pop()
            if sc >= beta:
                return sc
            if sc > alpha:
                alpha = sc
        return alpha

    def search(self, depth, alpha, beta, ply, null_ok):
        self.nodes += 1
        if (self.nodes & 31) == 0 and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.board
        key = KEY(b)
        if key in self.seen or b.halfmove_clock >= 100:
            return 0
        in_check = b.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.qs(alpha, beta, ply)

        alpha_orig = alpha
        tt_move = None
        ent = self.tt.get(key)
        if ent is not None:
            d, flag, sc, mv = ent
            tt_move = mv
            if d >= depth:
                if sc > MATE - 1000:
                    sc -= ply
                elif sc < -MATE + 1000:
                    sc += ply
                if flag == EXACT:
                    return sc
                if flag == LOWER and sc >= beta:
                    return sc
                if flag == UPPER and sc <= alpha:
                    return sc

        pv_node = beta - alpha > 1
        futile = False
        if not in_check and not pv_node:
            ev = evaluate(b)
            if depth <= 3 and ev - 100 * depth >= beta and abs(beta) < MATE - 1000:
                return ev
            if (null_ok and depth >= 3 and ev >= beta and
                    b.occupied_co[b.turn] & ~(b.pawns | b.kings)):
                R = 3 if depth >= 6 else 2
                self.seen.add(key)
                b.push(chess.Move.null())
                try:
                    sc = -self.search(depth - 1 - R, -beta, -beta + 1, ply + 1, False)
                finally:
                    b.pop()
                    self.seen.discard(key)
                if sc >= beta:
                    if sc > MATE - 1000:
                        return beta
                    return sc
            if depth <= 2 and ev + 150 * depth <= alpha:
                futile = True

        moves = list(b.legal_moves)
        if not moves:
            return -MATE + ply if in_check else 0

        ordered = self.order(b, moves, tt_move, ply)
        self.seen.add(key)
        best = -INF
        best_move = None
        toff = 4096 if b.turn else 0
        i = 0
        for s, m in ordered:
            cap = s >= 1000000 and m != tt_move or (m == tt_move and b.is_capture(m))
            b.push(m)
            gives = b.is_check()
            if (futile and i > 0 and not cap and not m.promotion and not gives):
                b.pop()
                i += 1
                continue
            if i == 0:
                sc = -self.search(depth - 1, -beta, -alpha, ply + 1, True)
            else:
                r = 0
                if (depth >= 3 and i >= 3 and not cap and not m.promotion
                        and not in_check and not gives):
                    r = 1 if i < 8 else 2
                    if depth - 1 - r < 1:
                        r = depth - 2 if depth - 2 > 0 else 0
                sc = -self.search(depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
                if sc > alpha and (r or sc < beta):
                    sc = -self.search(depth - 1, -beta, -alpha, ply + 1, True)
            b.pop()
            i += 1
            if sc > best:
                best = sc
                best_move = m
                if sc > alpha:
                    alpha = sc
                    if alpha >= beta:
                        if not cap and ply < 128:
                            k = self.killers[ply]
                            if k[0] != m:
                                k[1] = k[0]
                                k[0] = m
                            idx = toff + (m.from_square << 6 | m.to_square)
                            self.history[idx] += depth * depth
                        break
        self.seen.discard(key)

        if best_move is None:
            # All moves pruned by futility; return fail-low bound
            return alpha_orig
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
        self.tt[key] = (depth, flag, st, best_move)
        return best

    def root(self, board, seconds):
        start = time.perf_counter()
        budget = min(seconds * 0.6, seconds - 0.07)
        if budget < 0.02:
            budget = 0.02
        self.deadline = start + budget
        self.board = board
        self.nodes = 0

        moves = list(board.legal_moves)
        if len(moves) == 1:
            return moves[0]

        if len(self.tt) > 400000:
            self.tt.clear()
        for i in range(8192):
            self.history[i] >>= 2
        self.killers = [[None, None] for _ in range(130)]

        # repetition history
        self.seen = set()
        n = min(board.halfmove_clock, len(board.move_stack))
        if n > 0:
            tmp = board.copy(stack=n)
            for _ in range(n):
                try:
                    tmp.pop()
                except IndexError:
                    break
                self.seen.add(KEY(tmp))

        root_key = KEY(board)
        ent = self.tt.get(root_key)
        tt_move = ent[3] if ent else None
        if tt_move not in moves:
            tt_move = None
        ordered = [m for _, m in self.order(board, moves, tt_move, 0)]
        best_move = ordered[0]

        for depth in range(1, 64):
            iter_best = None
            alpha = -INF
            beta = INF
            try:
                self.seen.add(root_key)
                scores = []
                for i, m in enumerate(ordered):
                    board.push(m)
                    if i == 0:
                        sc = -self.search(depth - 1, -beta, -alpha, 1, True)
                    else:
                        sc = -self.search(depth - 1, -alpha - 1, -alpha, 1, True)
                        if sc > alpha:
                            sc = -self.search(depth - 1, -beta, -alpha, 1, True)
                    board.pop()
                    scores.append((sc, i, m))
                    if sc > alpha:
                        alpha = sc
                        iter_best = m
                self.seen.discard(root_key)
            except Timeout:
                if iter_best is not None:
                    best_move = iter_best
                break
            best_move = iter_best if iter_best is not None else best_move
            self.tt[root_key] = (depth, EXACT, alpha, best_move)
            ordered = [best_move] + [m for m in ordered if m != best_move]
            elapsed = time.perf_counter() - start
            if elapsed > budget * 0.5:
                break
            if alpha > MATE - 1000 or alpha < -MATE + 1000:
                if depth >= 3:
                    break
        return best_move


_SEARCHER = Searcher()


def choose(board, seconds):
    gc_was = gc.isenabled()
    fallback = None
    try:
        legal = list(board.legal_moves)
        if not legal:
            return None
        fallback = legal[0]
        gc.disable()
        mv = _SEARCHER.root(board.copy(), seconds)
        if mv is not None and mv in legal:
            return mv
        return fallback
    except Exception:
        if fallback is None:
            try:
                fallback = next(iter(board.legal_moves))
            except Exception:
                return None
        return fallback
    finally:
        if gc_was:
            gc.enable()