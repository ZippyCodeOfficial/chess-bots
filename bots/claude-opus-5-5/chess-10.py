import chess
import time
import gc

MATE = 100000
INF = 10 ** 9

# ---------------- PeSTO tables (a8..h1 order) ----------------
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

# PMG[color][pt][sq]  (color: 0 black, 1 white)
PMG = [[None] * 7, [None] * 7]
PEG = [[None] * 7, [None] * 7]
for _pt in range(1, 7):
    for _c in (0, 1):
        PMG[_c][_pt] = [MG_VAL[_pt] + MG_T[_pt][(sq ^ 56) if _c else sq] for sq in range(64)]
        PEG[_c][_pt] = [EG_VAL[_pt] + EG_T[_pt][(sq ^ 56) if _c else sq] for sq in range(64)]

# passed pawn masks
PASSED = [[0] * 64, [0] * 64]
for _sq in range(64):
    f = _sq & 7
    r = _sq >> 3
    mw = 0
    mb = 0
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(8):
                if rr > r:
                    mw |= 1 << (rr * 8 + ff)
                if rr < r:
                    mb |= 1 << (rr * 8 + ff)
    PASSED[1][_sq] = mw
    PASSED[0][_sq] = mb
PASSED_MG = [0, 5, 10, 15, 25, 40, 60, 0]
PASSED_EG = [0, 10, 15, 25, 45, 75, 110, 0]

CMD = [0] * 64
for _sq in range(64):
    f = _sq & 7
    r = _sq >> 3
    CMD[_sq] = max(3 - f, f - 4) + max(3 - r, r - 4)

ORDER_VAL = [0, 100, 320, 330, 500, 900, 20000]

try:
    (5).bit_count()

    def popcount(x):
        return x.bit_count()
except AttributeError:
    def popcount(x):
        return bin(x).count("1")


class Timeout(Exception):
    pass


def evaluate(b):
    occ = b.occupied_co
    mgw = mgb = egw = egb = 0
    phase = 0
    matw = matb = 0
    for pt, bb in ((1, b.pawns), (2, b.knights), (3, b.bishops),
                   (4, b.rooks), (5, b.queens), (6, b.kings)):
        if not bb:
            continue
        x = bb & occ[1]
        if x:
            tm = PMG[1][pt]
            te = PEG[1][pt]
            n = 0
            while x:
                l = x & -x
                sq = l.bit_length() - 1
                x ^= l
                mgw += tm[sq]
                egw += te[sq]
                n += 1
            phase += PHASE_INC[pt] * n
            matw += EG_VAL[pt] * n
        x = bb & occ[0]
        if x:
            tm = PMG[0][pt]
            te = PEG[0][pt]
            n = 0
            while x:
                l = x & -x
                sq = l.bit_length() - 1
                x ^= l
                mgb += tm[sq]
                egb += te[sq]
                n += 1
            phase += PHASE_INC[pt] * n
            matb += EG_VAL[pt] * n

    # bishop pair
    if popcount(b.bishops & occ[1]) >= 2:
        mgw += 30
        egw += 50
    if popcount(b.bishops & occ[0]) >= 2:
        mgb += 30
        egb += 50

    # passed pawns
    wp = b.pawns & occ[1]
    bp = b.pawns & occ[0]
    x = wp
    while x:
        l = x & -x
        sq = l.bit_length() - 1
        x ^= l
        if not (PASSED[1][sq] & bp):
            rr = sq >> 3
            mgw += PASSED_MG[rr]
            egw += PASSED_EG[rr]
    x = bp
    while x:
        l = x & -x
        sq = l.bit_length() - 1
        x ^= l
        if not (PASSED[0][sq] & wp):
            rr = 7 - (sq >> 3)
            mgb += PASSED_MG[rr]
            egb += PASSED_EG[rr]

    mg = mgw - mgb
    eg = egw - egb

    # mop-up
    diff = matw - matb
    if phase <= 8 and abs(diff) >= 400:
        wk = (b.kings & occ[1]).bit_length() - 1
        bk = (b.kings & occ[0]).bit_length() - 1
        if wk >= 0 and bk >= 0:
            dist = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
            if diff > 0:
                eg += 10 * CMD[bk] + 4 * (14 - dist)
            else:
                eg -= 10 * CMD[wk] + 4 * (14 - dist)

    if phase > 24:
        phase = 24
    score = (mg * phase + eg * (24 - phase)) // 24
    return (score if b.turn else -score) + 10


def make_key(b):
    try:
        return hash(b._transposition_key())
    except AttributeError:
        import chess.polyglot
        return chess.polyglot.zobrist_hash(b)


class Engine:
    def __init__(self):
        self.tt = {}
        self.history = [0] * 4096
        self.killers = [[None, None] for _ in range(128)]
        self.board = None
        self.stack = []
        self.deadline = 0.0
        self.nodes = 0
        self.iter_best = None

    def check_time(self):
        if time.perf_counter() > self.deadline:
            raise Timeout()

    def is_rep(self, key):
        hm = self.board.halfmove_clock
        if hm < 4:
            return False
        st = self.stack
        n = len(st)
        lo = n - hm
        if lo < 0:
            lo = 0
        i = n - 2
        while i >= lo:
            if st[i] == key:
                return True
            i -= 2
        return False

    def order_moves(self, moves, ttmove, ply):
        b = self.board
        enemy = b.occupied_co[not b.turn]
        ep = b.ep_square
        k = self.killers[ply] if ply < 128 else [None, None]
        hist = self.history
        scored = []
        for m in moves:
            if m == ttmove:
                s = 100000000
            else:
                to = m.to_square
                if (enemy >> to) & 1:
                    v = b.piece_type_at(to)
                    a = b.piece_type_at(m.from_square)
                    s = 10000000 + ORDER_VAL[v] * 10 - a
                elif to == ep and b.piece_type_at(m.from_square) == 1:
                    s = 10000000 + 1000 - 1
                elif m.promotion:
                    s = 9000000 + m.promotion
                elif m == k[0]:
                    s = 8000000
                elif m == k[1]:
                    s = 7900000
                else:
                    s = hist[m.from_square * 64 + to]
            scored.append((s, m))
        scored.sort(key=lambda t: t[0], reverse=True)
        return scored

    def qsearch(self, alpha, beta, ply):
        self.nodes += 1
        if (self.nodes & 15) == 0:
            self.check_time()
        b = self.board
        in_check = b.is_check()
        if ply >= 90:
            return evaluate(b)
        if in_check:
            moves = list(b.legal_moves)
            if not moves:
                return -MATE + ply
            best = -INF
            scored = self.order_moves(moves, None, min(ply, 127))
            for _, m in scored:
                b.push(m)
                s = -self.qsearch(-beta, -alpha, ply + 1)
                b.pop()
                if s > best:
                    best = s
                if s > alpha:
                    alpha = s
                    if alpha >= beta:
                        return s
            return best
        stand = evaluate(b)
        if stand >= beta:
            return stand
        if stand > alpha:
            alpha = stand
        caps = []
        for m in b.generate_legal_captures():
            v = b.piece_type_at(m.to_square)
            vv = ORDER_VAL[v] if v else 100
            if not m.promotion and stand + vv + 200 < alpha:
                continue
            a = b.piece_type_at(m.from_square)
            caps.append((vv * 10 - a + (8000 if m.promotion else 0), m))
        if not caps:
            return alpha
        caps.sort(key=lambda t: t[0], reverse=True)
        for _, m in caps:
            b.push(m)
            s = -self.qsearch(-beta, -alpha, ply + 1)
            b.pop()
            if s >= beta:
                return s
            if s > alpha:
                alpha = s
        return alpha

    def negamax(self, depth, alpha, beta, ply, can_null):
        self.nodes += 1
        if (self.nodes & 7) == 0:
            self.check_time()
        b = self.board
        key = make_key(b)
        if ply > 0:
            if b.halfmove_clock >= 100:
                return 0
            if self.is_rep(key):
                return 0
            if ply >= 60:
                return evaluate(b)
        in_check = b.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.qsearch(alpha, beta, ply)

        pv = beta - alpha > 1
        ttmove = None
        ent = self.tt.get(key)
        if ent is not None:
            edepth, escore, eflag, emove = ent
            ttmove = emove
            if ply > 0 and edepth >= depth and not pv:
                if escore > MATE - 1000:
                    escore -= ply
                elif escore < -MATE + 1000:
                    escore += ply
                if eflag == 0:
                    return escore
                if eflag == 1 and escore >= beta:
                    return escore
                if eflag == 2 and escore <= alpha:
                    return escore

        futile = False
        if not in_check and not pv:
            ev = evaluate(b)
            if depth <= 3 and ev - 110 * depth >= beta and abs(beta) < MATE - 1000:
                return ev
            if (can_null and depth >= 3 and ev >= beta and
                    (b.occupied_co[b.turn] & ~(b.pawns | b.kings))):
                R = 2 + (depth >= 6)
                self.stack.append(key)
                b.push(chess.Move.null())
                try:
                    s = -self.negamax(depth - 1 - R, -beta, -beta + 1, ply + 1, False)
                finally:
                    b.pop()
                    self.stack.pop()
                if s >= beta:
                    if s > MATE - 1000:
                        s = beta
                    return s
            if depth <= 2 and ev + 150 * depth <= alpha:
                futile = True

        moves = list(b.legal_moves)
        if not moves:
            return -MATE + ply if in_check else 0

        scored = self.order_moves(moves, ttmove, ply)
        self.stack.append(key)
        best = -INF
        bestmove = None
        orig_alpha = alpha
        enemy = b.occupied_co[not b.turn]
        i = 0
        try:
            for _, m in scored:
                capture = ((enemy >> m.to_square) & 1) or (
                    m.to_square == b.ep_square and b.piece_type_at(m.from_square) == 1)
                promo = m.promotion
                b.push(m)
                gives_check = b.is_check()
                quiet = not capture and not promo and not gives_check
                if futile and quiet and i > 0:
                    b.pop()
                    i += 1
                    continue
                try:
                    if i == 0:
                        s = -self.negamax(depth - 1, -beta, -alpha, ply + 1, True)
                    else:
                        r = 0
                        if depth >= 3 and i >= 3 and quiet and not in_check:
                            r = 1 if i < 8 else 2
                            if r > depth - 2:
                                r = depth - 2
                        s = -self.negamax(depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
                        if s > alpha and r > 0:
                            s = -self.negamax(depth - 1, -alpha - 1, -alpha, ply + 1, True)
                        if alpha < s < beta:
                            s = -self.negamax(depth - 1, -beta, -alpha, ply + 1, True)
                finally:
                    b.pop()
                i += 1
                if s > best:
                    best = s
                    bestmove = m
                    if ply == 0:
                        self.iter_best = m
                if s > alpha:
                    alpha = s
                    if alpha >= beta:
                        if not capture and not promo:
                            if ply < 128:
                                kl = self.killers[ply]
                                if kl[0] != m:
                                    kl[1] = kl[0]
                                    kl[0] = m
                            idx = m.from_square * 64 + m.to_square
                            self.history[idx] += depth * depth
                            if self.history[idx] > 1000000:
                                self.history = [h // 2 for h in self.history]
                        break
        finally:
            self.stack.pop()

        if best >= beta:
            flag = 1
        elif best > orig_alpha:
            flag = 0
        else:
            flag = 2
        ss = best
        if ss > MATE - 1000:
            ss += ply
        elif ss < -MATE + 1000:
            ss -= ply
        self.tt[key] = (depth, ss, flag, bestmove)
        return best


ENGINE = Engine()


def choose(board, seconds):
    start = time.perf_counter()
    gc_was = gc.isenabled()
    gc.disable()
    try:
        return _choose(board, seconds, start)
    finally:
        if gc_was:
            gc.enable()


def _choose(board, seconds, start):
    moves = list(board.legal_moves)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]
    eng = ENGINE
    if len(eng.tt) > 300000:
        eng.tt.clear()
    eng.history = [h // 4 for h in eng.history]
    eng.killers = [[None, None] for _ in range(128)]
    eng.nodes = 0

    # fallback: best capture by MVV-LVA or first move
    best = moves[0]
    try:
        bc = -1
        for m in moves:
            if board.is_capture(m):
                v = board.piece_type_at(m.to_square) or 1
                if v > bc:
                    bc = v
                    best = m
    except Exception:
        pass

    # build repetition history
    stack = []
    try:
        hm = min(board.halfmove_clock, len(board.move_stack))
        tmp = board.copy()
        for _ in range(hm):
            tmp.pop()
            stack.append(make_key(tmp))
        stack.reverse()
    except Exception:
        stack = []
    eng.stack = stack
    eng.board = board
    root_len = len(board.move_stack)

    hard = seconds * 0.68
    soft = seconds * 0.28
    eng.deadline = start + hard
    legal_set = set(moves)

    for depth in range(1, 64):
        eng.iter_best = None
        try:
            score = eng.negamax(depth, -INF, INF, 0, True)
            if eng.iter_best is not None:
                best = eng.iter_best
        except Timeout:
            while len(board.move_stack) > root_len:
                board.pop()
            eng.stack = stack
            if eng.iter_best is not None:
                best = eng.iter_best
            break
        except Exception:
            while len(board.move_stack) > root_len:
                board.pop()
            break
        eng.stack = stack
        if abs(score) > MATE - 200:
            break
        if time.perf_counter() - start > soft:
            break

    if best not in legal_set:
        best = moves[0]
    return best