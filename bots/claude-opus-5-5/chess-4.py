import chess
import time
import gc

INF = 10 ** 9
MATE = 100000

# ---------------- PeSTO evaluation tables (index 0 = a8) ----------------
mg_pawn = [
      0,   0,   0,   0,   0,   0,  0,   0,
     98, 134,  61,  95,  68, 126, 34, -11,
     -6,   7,  26,  31,  65,  56, 25, -20,
    -14,  13,   6,  21,  23,  12, 17, -23,
    -27,  -2,  -5,  12,  17,   6, 10, -25,
    -26,  -4,  -4, -10,   3,   3, 33, -12,
    -35,  -1, -20, -23, -15,  24, 38, -22,
      0,   0,   0,   0,   0,   0,  0,   0]
eg_pawn = [
      0,   0,   0,   0,   0,   0,   0,   0,
    178, 173, 158, 134, 147, 132, 165, 187,
     94, 100,  85,  67,  56,  53,  82,  84,
     32,  24,  13,   5,  -2,   4,  17,  17,
     13,   9,  -3,  -7,  -7,  -8,   3,  -1,
      4,   7,  -6,   1,   0,  -5,  -1,  -8,
     13,   8,   8,  10,  13,   0,   2,  -7,
      0,   0,   0,   0,   0,   0,   0,   0]
mg_knight = [
    -167, -89, -34, -49,  61, -97, -15, -107,
     -73, -41,  72,  36,  23,  62,   7,  -17,
     -47,  60,  37,  65,  84, 129,  73,   44,
      -9,  17,  19,  53,  37,  69,  18,   22,
     -13,   4,  16,  13,  28,  19,  21,   -8,
     -23,  -9,  12,  10,  19,  17,  25,  -16,
     -29, -53, -12,  -3,  -1,  18, -14,  -19,
    -105, -21, -58, -33, -17, -28, -19,  -23]
eg_knight = [
    -58, -38, -13, -28, -31, -27, -63, -99,
    -25,  -8, -25,  -2,  -9, -25, -24, -52,
    -24, -20,  10,   9,  -1,  -9, -19, -41,
    -17,   3,  22,  22,  22,  11,   8, -18,
    -18,  -6,  16,  25,  16,  17,   4, -18,
    -23,  -3,  -1,  15,  10,  -3, -20, -22,
    -42, -20, -10,  -5,  -2, -20, -23, -44,
    -29, -51, -23, -15, -22, -18, -50, -64]
mg_bishop = [
    -29,   4, -82, -37, -25, -42,   7,  -8,
    -26,  16, -18, -13,  30,  59,  18, -47,
    -16,  37,  43,  40,  35,  50,  37,  -2,
     -4,   5,  19,  50,  37,  37,   7,  -2,
     -6,  13,  13,  26,  34,  12,  10,   4,
      0,  15,  15,  15,  14,  27,  18,  10,
      4,  15,  16,   0,   7,  21,  33,   1,
    -33,  -3, -14, -21, -13, -12, -39, -21]
eg_bishop = [
    -14, -21, -11,  -8, -7,  -9, -17, -24,
     -8,  -4,   7, -12, -3, -13,  -4, -14,
      2,  -8,   0,  -1, -2,   6,   0,   4,
     -3,   9,  12,   9, 14,  10,   3,   2,
     -6,   3,  13,  19,  7,  10,  -3,  -9,
    -12,  -3,   8,  10, 13,   3,  -7, -15,
    -14, -18,  -7,  -1,  4,  -9, -15, -27,
    -23,  -9, -23,  -5, -9, -16,  -5, -17]
mg_rook = [
     32,  42,  32,  51, 63,  9,  31,  43,
     27,  32,  58,  62, 80, 67,  26,  44,
     -5,  19,  26,  36, 17, 45,  61,  16,
    -24, -11,   7,  26, 24, 35,  -8, -20,
    -36, -26, -12,  -1,  9, -7,   6, -23,
    -45, -25, -16, -17,  3,  0,  -5, -33,
    -44, -16, -20,  -9, -1, 11,  -6, -71,
    -19, -13,   1,  17, 16,  7, -37, -26]
eg_rook = [
    13, 10, 18, 15, 12,  12,   8,   5,
    11, 13, 13, 11, -3,   3,   8,   3,
     7,  7,  7,  5,  4,  -3,  -5,  -3,
     4,  3, 13,  1,  2,   1,  -1,   2,
     3,  5,  8,  4, -5,  -6,  -8, -11,
    -4,  0, -5, -1, -7, -12,  -8, -16,
    -6, -6,  0,  2, -9,  -9, -11,  -3,
    -9,  2,  3, -1, -5, -13,   4, -20]
mg_queen = [
    -28,   0,  29,  12,  59,  44,  43,  45,
    -24, -39,  -5,   1, -16,  57,  28,  54,
    -13, -17,   7,   8,  29,  56,  47,  57,
    -27, -27, -16, -16,  -1,  17,  -2,   1,
     -9, -26,  -9, -10,  -2,  -4,   3,  -3,
    -14,   2, -11,  -2,  -5,   2,  14,   5,
    -35,  -8,  11,   2,   8,  15,  -3,   1,
     -1, -18,  -9,  10, -15, -25, -31, -50]
eg_queen = [
     -9,  22,  22,  27,  27,  19,  10,  20,
    -17,  20,  32,  41,  58,  25,  30,   0,
    -20,   6,   9,  49,  47,  35,  19,   9,
      3,  22,  24,  45,  57,  40,  57,  36,
    -18,  28,  19,  47,  31,  34,  39,  23,
    -16, -27,  15,   6,   9,  17,  10,   5,
    -22, -23, -30, -16, -16, -23, -36, -32,
    -33, -28, -22, -43,  -5, -32, -20, -41]
mg_king = [
    -65,  23,  16, -15, -56, -34,   2,  13,
     29,  -1, -20,  -7,  -8,  -4, -38, -29,
     -9,  24,   2, -16, -20,   6,  22, -22,
    -17, -20, -12, -27, -30, -25, -14, -36,
    -49,  -1, -27, -39, -46, -44, -33, -51,
    -14, -14, -22, -46, -44, -30, -15, -27,
      1,   7,  -8, -64, -43, -16,   9,   8,
    -15,  36,  12, -54,   8, -28,  24,  14]
eg_king = [
    -74, -35, -18, -18, -11,  15,   4, -17,
    -12,  17,  14,  17,  17,  38,  23,  11,
     10,  17,  23,  15,  20,  45,  44,  13,
     -8,  22,  24,  27,  26,  33,  26,   3,
    -18,  -4,  21,  24,  27,  23,   9, -11,
    -19,  -3,  11,  21,  23,  16,   7,  -9,
    -27, -11,   4,  13,  14,   4,  -5, -17,
    -53, -34, -21, -11, -28, -14, -24, -43]

MGV = [0, 82, 337, 365, 477, 1025, 0]
EGV = [0, 94, 281, 297, 512, 936, 0]
PHASE = [0, 0, 1, 1, 2, 4, 0]
VAL = [0, 100, 320, 330, 500, 900, 0]

TABLES = [None, (mg_pawn, eg_pawn), (mg_knight, eg_knight), (mg_bishop, eg_bishop),
          (mg_rook, eg_rook), (mg_queen, eg_queen), (mg_king, eg_king)]

MG = [[[0] * 64 for _ in range(7)] for _ in range(2)]
EG = [[[0] * 64 for _ in range(7)] for _ in range(2)]
for pt in range(1, 7):
    mt, et = TABLES[pt]
    for sq in range(64):
        MG[1][pt][sq] = MGV[pt] + mt[sq ^ 56]
        EG[1][pt][sq] = EGV[pt] + et[sq ^ 56]
        MG[0][pt][sq] = MGV[pt] + mt[sq]
        EG[0][pt][sq] = EGV[pt] + et[sq]

FILE_MASK = [chess.BB_FILES[f] for f in range(8)]
ADJ_MASK = []
for f in range(8):
    m = 0
    if f > 0:
        m |= chess.BB_FILES[f - 1]
    if f < 7:
        m |= chess.BB_FILES[f + 1]
    ADJ_MASK.append(m)

PASS_W = [0] * 64
PASS_B = [0] * 64
for sq in range(64):
    f, r = sq & 7, sq >> 3
    mw = mb = 0
    for ff in (f - 1, f, f + 1):
        if 0 <= ff < 8:
            for rr in range(8):
                if rr > r:
                    mw |= 1 << (rr * 8 + ff)
                if rr < r:
                    mb |= 1 << (rr * 8 + ff)
    PASS_W[sq] = mw
    PASS_B[sq] = mb

PASSED_MG = [0, 0, 5, 10, 15, 25, 40, 0]
PASSED_EG = [0, 5, 10, 20, 35, 60, 100, 0]

CENTER_DIST = [0] * 64
for sq in range(64):
    f, r = sq & 7, sq >> 3
    CENTER_DIST[sq] = max(3 - f, f - 4) + max(3 - r, r - 4)

scan = chess.scan_reversed
popcount = chess.popcount


def evaluate(b):
    occ = b.occupied
    if popcount(occ) <= 4 and b.is_insufficient_material():
        return 0
    wocc = b.occupied_co[1]
    bocc = b.occupied_co[0]
    bbs = (b.pawns, b.knights, b.bishops, b.rooks, b.queens, b.kings)
    mg = eg = 0
    ph = 0
    MGw, MGb, EGw, EGb = MG[1], MG[0], EG[1], EG[0]
    for pt in range(1, 7):
        bb = bbs[pt - 1]
        tmw, tew = MGw[pt], EGw[pt]
        tmb, teb = MGb[pt], EGb[pt]
        w = bb & wocc
        bl = bb & bocc
        for sq in scan(w):
            mg += tmw[sq]
            eg += tew[sq]
        for sq in scan(bl):
            mg -= tmb[sq]
            eg -= teb[sq]
        if PHASE[pt]:
            ph += PHASE[pt] * (popcount(w) + popcount(bl))
    wp = b.pawns & wocc
    bp = b.pawns & bocc
    for sq in scan(wp):
        f = sq & 7
        if not (PASS_W[sq] & bp):
            r = sq >> 3
            mg += PASSED_MG[r]
            eg += PASSED_EG[r]
        if not (ADJ_MASK[f] & wp):
            mg -= 10
            eg -= 15
    for sq in scan(bp):
        f = sq & 7
        if not (PASS_B[sq] & wp):
            r = 7 - (sq >> 3)
            mg -= PASSED_MG[r]
            eg -= PASSED_EG[r]
        if not (ADJ_MASK[f] & bp):
            mg += 10
            eg += 15
    pawns = b.pawns
    for sq in scan(b.rooks & wocc):
        fm = FILE_MASK[sq & 7]
        if not (fm & pawns):
            mg += 20
        elif not (fm & wp):
            mg += 10
    for sq in scan(b.rooks & bocc):
        fm = FILE_MASK[sq & 7]
        if not (fm & pawns):
            mg -= 20
        elif not (fm & bp):
            mg -= 10
    if popcount(b.bishops & wocc) >= 2:
        mg += 30
        eg += 50
    if popcount(b.bishops & bocc) >= 2:
        mg -= 30
        eg -= 50
    if ph > 24:
        ph = 24
    score = (mg * ph + eg * (24 - ph)) // 24
    # mop-up: drive lone king to the edge
    if score > 300 and bocc == (b.kings & bocc):
        wk = (b.kings & wocc).bit_length() - 1
        bk = (b.kings & bocc).bit_length() - 1
        d = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
        score += 10 * CENTER_DIST[bk] + 4 * (14 - d) + 200
    elif score < -300 and wocc == (b.kings & wocc):
        wk = (b.kings & wocc).bit_length() - 1
        bk = (b.kings & bocc).bit_length() - 1
        d = abs((wk & 7) - (bk & 7)) + abs((wk >> 3) - (bk >> 3))
        score -= 10 * CENTER_DIST[wk] + 4 * (14 - d) + 200
    return (score if b.turn else -score) + 10


class TimeUp(Exception):
    pass


EXACT, LOWER, UPPER = 0, 1, 2
NULL = chess.Move.null()


class Engine:
    def __init__(self):
        self.tt = {}
        self.hist = [0] * 8192
        self.killers = [[None, None] for _ in range(130)]
        self.rep = {}
        self.deadline = 0.0
        self.cur_best = None

    def order(self, b, moves, ttm, ply):
        k1, k2 = self.killers[ply] if ply < 128 else (None, None)
        hist = self.hist
        base = 0 if b.turn else 4096
        pta = b.piece_type_at
        isc = b.is_capture
        sc = []
        for m in moves:
            if m == ttm:
                s = 100000000
            elif isc(m):
                v = pta(m.to_square) or 1
                s = 10000000 + v * 100 - (pta(m.from_square) or 0)
            elif m.promotion:
                s = 9000000 + m.promotion
            elif m == k1:
                s = 8000000
            elif m == k2:
                s = 7900000
            else:
                s = hist[base + m.from_square * 64 + m.to_square]
            sc.append((s, m))
        sc.sort(key=lambda x: x[0], reverse=True)
        return [m for _, m in sc]

    def qs(self, b, alpha, beta, ply):
        if time.perf_counter() > self.deadline:
            raise TimeUp()
        if ply > 60:
            return evaluate(b)
        if b.is_check():
            moves = list(b.legal_moves)
            if not moves:
                return -MATE + ply
            best = -INF
            for m in self.order(b, moves, None, min(ply, 127)):
                b.push(m)
                s = -self.qs(b, -beta, -alpha, ply + 1)
                b.pop()
                if s > best:
                    best = s
                    if s > alpha:
                        alpha = s
                        if alpha >= beta:
                            break
            return best
        stand = evaluate(b)
        if stand >= beta:
            return stand
        if stand > alpha:
            alpha = stand
        pta = b.piece_type_at
        caps = []
        for m in b.generate_legal_captures():
            v = pta(m.to_square) or 1
            if not m.promotion and stand + VAL[v] + 200 < alpha:
                continue
            caps.append((v * 100 - (pta(m.from_square) or 0) + (800 if m.promotion else 0), m))
        if not caps:
            return stand
        caps.sort(key=lambda x: x[0], reverse=True)
        best = stand
        for _, m in caps:
            b.push(m)
            s = -self.qs(b, -beta, -alpha, ply + 1)
            b.pop()
            if s > best:
                best = s
                if s > alpha:
                    alpha = s
                    if alpha >= beta:
                        break
        return best

    def search(self, b, depth, alpha, beta, ply, can_null):
        if time.perf_counter() > self.deadline:
            raise TimeUp()
        if b.halfmove_clock >= 100:
            return 0
        key = b._transposition_key()
        if key in self.rep:
            return 0
        if ply >= 100:
            return evaluate(b)
        in_check = b.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.qs(b, alpha, beta, ply)
        pv = beta - alpha > 1
        ttm = None
        e = self.tt.get(key)
        if e is not None:
            d, flag, sc, ttm = e
            if d >= depth and not pv:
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
        static = None
        if not in_check and not pv:
            static = evaluate(b)
            if depth <= 3 and static - 100 * depth >= beta and abs(beta) < MATE - 1000:
                return static
            if can_null and depth >= 3 and static >= beta and \
                    ((b.knights | b.bishops | b.rooks | b.queens) & b.occupied_co[b.turn]):
                b.push(NULL)
                s = -self.search(b, depth - 3, -beta, -beta + 1, ply + 1, False)
                b.pop()
                if s >= beta and s < MATE - 1000:
                    return beta
        moves = list(b.legal_moves)
        if not moves:
            return -MATE + ply if in_check else 0
        ordered = self.order(b, moves, ttm, ply)
        futile = (static is not None and depth <= 2 and static + 150 * depth <= alpha)
        self.rep[key] = 1
        best = -INF
        bestm = None
        a0 = alpha
        isc = b.is_capture
        for i, m in enumerate(ordered):
            quiet = not m.promotion and not isc(m)
            if futile and quiet and i > 0:
                continue
            b.push(m)
            gives = b.is_check()
            if i == 0:
                s = -self.search(b, depth - 1, -beta, -alpha, ply + 1, True)
            else:
                r = 0
                if depth >= 3 and quiet and not in_check and not gives and i >= 3:
                    r = 1
                    if i >= 8 and depth >= 5:
                        r = 2
                s = -self.search(b, depth - 1 - r, -alpha - 1, -alpha, ply + 1, True)
                if s > alpha and r:
                    s = -self.search(b, depth - 1, -alpha - 1, -alpha, ply + 1, True)
                if s > alpha and s < beta:
                    s = -self.search(b, depth - 1, -beta, -alpha, ply + 1, True)
            b.pop()
            if s > best:
                best = s
                bestm = m
                if s > alpha:
                    alpha = s
                    if alpha >= beta:
                        if quiet:
                            k = self.killers[ply]
                            if k[0] != m:
                                k[1] = k[0]
                                k[0] = m
                            idx = (0 if b.turn else 4096) + m.from_square * 64 + m.to_square
                            self.hist[idx] = min(self.hist[idx] + depth * depth, 5000000)
                        break
        del self.rep[key]
        if best <= a0:
            flag = UPPER
        elif best >= beta:
            flag = LOWER
        else:
            flag = EXACT
        sc = best
        if sc > MATE - 1000:
            sc += ply
        elif sc < -MATE + 1000:
            sc -= ply
        self.tt[key] = (depth, flag, sc, bestm)
        return best

    def root(self, b, depth, moves, prev):
        alpha, beta = -INF, INF
        ordered = [prev] + [m for m in self.order(b, moves, prev, 0) if m != prev]
        key = b._transposition_key()
        self.rep[key] = self.rep.get(key, 0) + 1
        bestm = None
        for i, m in enumerate(ordered):
            b.push(m)
            if i == 0:
                s = -self.search(b, depth - 1, -beta, -alpha, 1, True)
            else:
                s = -self.search(b, depth - 1, -alpha - 1, -alpha, 1, True)
                if s > alpha:
                    s = -self.search(b, depth - 1, -beta, -alpha, 1, True)
            b.pop()
            if s > alpha:
                alpha = s
                bestm = m
                self.cur_best = m
        self.rep[key] -= 1
        if self.rep[key] <= 0:
            del self.rep[key]
        return alpha, bestm

    def choose(self, board, seconds):
        start = time.perf_counter()
        moves = list(board.legal_moves)
        if len(moves) == 1:
            return moves[0]
        self.deadline = start + seconds * 0.55
        soft = start + seconds * 0.3
        self.killers = [[None, None] for _ in range(130)]
        self.hist = [h // 8 for h in self.hist]
        if len(self.tt) > 300000:
            self.tt.clear()
        # repetition history (positions since last irreversible move)
        self.rep = {}
        popped = []
        try:
            n = min(board.halfmove_clock, len(board.move_stack))
            for _ in range(n):
                popped.append(board.pop())
                k = board._transposition_key()
                self.rep[k] = self.rep.get(k, 0) + 1
        except Exception:
            pass
        for m in reversed(popped):
            board.push(m)

        best = self.order(board, moves, None, 0)[0]
        gc_was = gc.isenabled()
        gc.disable()
        try:
            for depth in range(1, 64):
                self.cur_best = None
                try:
                    score, mv = self.root(board, depth, moves, best)
                except TimeUp:
                    if self.cur_best is not None:
                        best = self.cur_best
                    break
                if mv is not None:
                    best = mv
                if score > MATE - 500 or score < -MATE + 500:
                    break
                if time.perf_counter() > soft:
                    break
        finally:
            if gc_was:
                gc.enable()
        if best not in moves:
            best = moves[0]
        return best


_engine = Engine()


def choose(board, seconds):
    try:
        mv = _engine.choose(board, seconds)
        if mv is not None:
            return mv
    except Exception:
        pass
    return next(iter(board.legal_moves))