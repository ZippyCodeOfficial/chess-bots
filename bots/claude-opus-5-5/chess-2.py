import time
import gc
import chess
import chess.polyglot

# ---------------- Evaluation tables (PeSTO) ----------------
MG_VAL = [0, 82, 337, 365, 477, 1025, 0]
EG_VAL = [0, 94, 281, 297, 512, 936, 0]
PHASE_W = [0, 0, 1, 1, 2, 4, 0]
ORDER_VAL = [0, 100, 320, 330, 500, 900, 20000]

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

# MG[color][pt][sq], color: 1 = white, 0 = black
MG = [[None] * 7, [None] * 7]
EG = [[None] * 7, [None] * 7]
for pt in range(1, 7):
    MG[1][pt] = [MG_VAL[pt] + MG_T[pt][sq ^ 56] for sq in range(64)]
    EG[1][pt] = [EG_VAL[pt] + EG_T[pt][sq ^ 56] for sq in range(64)]
    MG[0][pt] = [MG_VAL[pt] + MG_T[pt][sq] for sq in range(64)]
    EG[0][pt] = [EG_VAL[pt] + EG_T[pt][sq] for sq in range(64)]

# Passed pawn masks
PASS_MASK = [[0] * 64, [0] * 64]
for sq in range(64):
    f, r = sq & 7, sq >> 3
    mw = 0
    mb = 0
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(8):
                if rr > r:
                    mw |= 1 << (rr * 8 + ff)
                if rr < r:
                    mb |= 1 << (rr * 8 + ff)
    PASS_MASK[1][sq] = mw
    PASS_MASK[0][sq] = mb
PASS_EG = [0, 10, 15, 25, 45, 75, 110, 0]
PASS_MG = [0, 3, 5, 10, 20, 35, 55, 0]

CENTER_DIST = [0] * 64
for sq in range(64):
    f, r = sq & 7, sq >> 3
    CENTER_DIST[sq] = max(3 - f, f - 4) + max(3 - r, r - 4)

MATE = 100000
MATE_BOUND = MATE - 1000
INF = 10 ** 9


def evaluate(b):
    occw = b.occupied_co[True]
    occb = b.occupied_co[False]
    mgw = mgb = egw = egb = 0
    phase = 0
    for pt, bb in ((1, b.pawns), (2, b.knights), (3, b.bishops),
                   (4, b.rooks), (5, b.queens), (6, b.kings)):
        if not bb:
            continue
        tm = MG[1][pt]
        te = EG[1][pt]
        w = bb & occw
        ph = PHASE_W[pt]
        while w:
            lsb = w & -w
            s = lsb.bit_length() - 1
            mgw += tm[s]
            egw += te[s]
            phase += ph
            w ^= lsb
        tm = MG[0][pt]
        te = EG[0][pt]
        w = bb & occb
        while w:
            lsb = w & -w
            s = lsb.bit_length() - 1
            mgb += tm[s]
            egb += te[s]
            phase += ph
            w ^= lsb
    # passed pawns
    wp = b.pawns & occw
    bp = b.pawns & occb
    w = wp
    while w:
        lsb = w & -w
        s = lsb.bit_length() - 1
        w ^= lsb
        if not (PASS_MASK[1][s] & bp):
            r = s >> 3
            mgw += PASS_MG[r]
            egw += PASS_EG[r]
    w = bp
    while w:
        lsb = w & -w
        s = lsb.bit_length() - 1
        w ^= lsb
        if not (PASS_MASK[0][s] & wp):
            r = 7 - (s >> 3)
            mgb += PASS_MG[r]
            egb += PASS_EG[r]
    # bishop pair
    if bin(b.bishops & occw).count("1") >= 2:
        mgw += 30
        egw += 50
    if bin(b.bishops & occb).count("1") >= 2:
        mgb += 30
        egb += 50
    mg = mgw - mgb
    eg = egw - egb
    if phase > 24:
        phase = 24
    if phase <= 6:
        wk = (b.kings & occw).bit_length() - 1
        bk = (b.kings & occb).bit_length() - 1
        if wk >= 0 and bk >= 0:
            kd = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
            if eg > 200:
                eg += 12 * CENTER_DIST[bk] + 5 * (14 - kd)
            elif eg < -200:
                eg -= 12 * CENTER_DIST[wk] + 5 * (14 - kd)
    score = (mg * phase + eg * (24 - phase)) // 24
    score += 10 if b.turn else -10
    return score if b.turn else -score


class Timeout(Exception):
    pass


def _key_fn(board):
    try:
        board._transposition_key()
        return lambda b: b._transposition_key()
    except Exception:
        return chess.polyglot.zobrist_hash


TT = {}
HIST = [0] * 4096
TT_MAX = 400000


class Engine:
    def __init__(self, board, deadline, keyf):
        self.b = board
        self.deadline = deadline
        self.nodes = 0
        self.keyf = keyf
        self.reps = set()
        self.killers = [[None, None] for _ in range(130)]
        self.root_best = None

    def qs(self, alpha, beta, ply):
        self.nodes += 1
        if (self.nodes & 31) == 0 and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.b
        stand = evaluate(b)
        if stand >= beta:
            return stand
        if stand > alpha:
            alpha = stand
        if ply > 60:
            return stand
        caps = []
        opp = not b.turn
        for m in b.generate_legal_captures():
            v = b.piece_type_at(m.to_square) or 1
            a = b.piece_type_at(m.from_square)
            if not m.promotion:
                if stand + ORDER_VAL[v] + 200 < alpha:
                    continue
                if ORDER_VAL[v] < ORDER_VAL[a] and b.is_attacked_by(opp, m.to_square):
                    continue
            caps.append((v * 10 - a + (90 if m.promotion else 0), m))
        if not caps:
            return alpha
        caps.sort(key=lambda x: x[0], reverse=True)
        for _, m in caps:
            b.push(m)
            s = -self.qs(-beta, -alpha, ply + 1)
            b.pop()
            if s >= beta:
                return s
            if s > alpha:
                alpha = s
        return alpha

    def search(self, depth, alpha, beta, ply, null_ok):
        self.nodes += 1
        if (self.nodes & 31) == 0 and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.b
        key = self.keyf(b)
        if ply > 0:
            if b.halfmove_clock >= 100 or key in self.reps:
                return 0
        in_check = b.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.qs(alpha, beta, ply)
        if ply > 120:
            return evaluate(b)

        alpha_orig = alpha
        ttm = None
        e = TT.get(key)
        if e is not None:
            ttm = e[3]
            if e[0] >= depth and ply > 0:
                s = e[2]
                if s > MATE_BOUND:
                    s -= ply
                elif s < -MATE_BOUND:
                    s += ply
                f = e[1]
                if f == 0:
                    return s
                if f == 1 and s >= beta:
                    return s
                if f == 2 and s <= alpha:
                    return s

        static = None
        pv_node = beta - alpha > 1
        if not in_check and ply > 0:
            static = evaluate(b)
            if (not pv_node and depth <= 3 and abs(beta) < MATE_BOUND
                    and static - 110 * depth >= beta):
                return static
            if (null_ok and not pv_node and depth >= 3 and static >= beta
                    and b.occupied_co[b.turn] & ~(b.pawns | b.kings)):
                R = 2 if depth < 6 else 3
                b.push(chess.Move.null())
                try:
                    s = -self.search(depth - 1 - R, -beta, -beta + 1, ply + 1, False)
                finally:
                    b.pop()
                if s >= beta and s < MATE_BOUND:
                    return beta

        moves = list(b.generate_legal_moves())
        if not moves:
            return -MATE + ply if in_check else 0

        kl = self.killers[ply]
        scored = []
        for m in moves:
            tact = False
            if m == ttm:
                s = 10000000
                tact = b.is_capture(m) or m.promotion is not None
            elif b.is_capture(m):
                v = b.piece_type_at(m.to_square) or 1
                a = b.piece_type_at(m.from_square)
                s = 1000000 + v * 10 - a
                tact = True
            elif m.promotion:
                s = 900000 + m.promotion
                tact = True
            elif m == kl[0]:
                s = 800000
            elif m == kl[1]:
                s = 790000
            else:
                s = HIST[m.from_square * 64 + m.to_square]
            scored.append((s, m, tact))
        scored.sort(key=lambda x: x[0], reverse=True)

        can_fut = False
        if (static is not None and depth <= 2 and not pv_node
                and abs(alpha) < MATE_BOUND):
            if static + (150 if depth == 1 else 400) <= alpha:
                can_fut = True

        added = key not in self.reps
        if added:
            self.reps.add(key)
        best = -INF
        bestm = None
        i = 0
        try:
            for _, m, tact in scored:
                if can_fut and i > 0 and not tact and not b.gives_check(m):
                    continue
                b.push(m)
                if i == 0:
                    score = -self.search(depth - 1, -beta, -alpha, ply + 1, True)
                else:
                    r = 0
                    if depth >= 3 and i >= 3 and not tact and not in_check:
                        r = 1 if i < 8 else 2
                        if depth - 1 - r < 1:
                            r = depth - 2
                        if r < 0:
                            r = 0
                    score = -self.search(depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
                    if score > alpha and (r > 0 or score < beta):
                        score = -self.search(depth - 1, -beta, -alpha, ply + 1, True)
                b.pop()
                i += 1
                if score > best:
                    best = score
                    bestm = m
                    if ply == 0 and score > alpha:
                        self.root_best = m
                if score > alpha:
                    alpha = score
                    if alpha >= beta:
                        if not tact:
                            if kl[0] != m:
                                kl[1] = kl[0]
                                kl[0] = m
                            idx = m.from_square * 64 + m.to_square
                            HIST[idx] += depth * depth
                            if HIST[idx] > 700000:
                                for j in range(4096):
                                    HIST[j] //= 2
                        break
        finally:
            if added:
                self.reps.discard(key)

        if bestm is None:
            return alpha_orig

        if best <= alpha_orig:
            flag = 2
        elif best >= beta:
            flag = 1
        else:
            flag = 0
        st = best
        if st > MATE_BOUND:
            st += ply
        elif st < -MATE_BOUND:
            st -= ply
        if len(TT) > TT_MAX:
            TT.clear()
        TT[key] = (depth, flag, st, bestm)
        return best


def choose(board, seconds):
    start = time.perf_counter()
    moves = list(board.legal_moves)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]
    fallback = moves[0]
    gc_was = gc.isenabled()
    gc.disable()
    try:
        hard = start + seconds * 0.5
        soft = seconds * 0.15
        keyf = _key_fn(board)

        # repetition history
        reps = set()
        try:
            n = min(board.halfmove_clock, len(board.move_stack))
            if n > 0:
                tmp = board.copy()
                for _ in range(n):
                    tmp.pop()
                    reps.add(keyf(tmp))
        except Exception:
            reps = set()

        for j in range(4096):
            HIST[j] //= 8

        eng = Engine(board, hard, keyf)
        eng.reps = reps
        best = None
        depth = 1
        while depth < 64:
            try:
                score = eng.search(depth, -INF, INF, 0, False)
                if eng.root_best is not None:
                    best = eng.root_best
            except Timeout:
                if eng.root_best is not None:
                    best = eng.root_best
                break
            elapsed = time.perf_counter() - start
            if abs(score) > MATE_BOUND and depth >= 4:
                break
            if elapsed > soft:
                break
            depth += 1
        if best is not None and best in moves:
            return best
        return fallback
    except Exception:
        return fallback
    finally:
        if gc_was:
            gc.enable()