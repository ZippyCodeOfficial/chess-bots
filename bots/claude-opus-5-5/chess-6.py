import time
import chess

# ---------------------------------------------------------------------------
# PeSTO evaluation tables (index 0 = a8 ... 63 = h1, from White's point of view)
# ---------------------------------------------------------------------------
MG_VAL = [0, 82, 337, 365, 477, 1025, 0]
EG_VAL = [0, 94, 281, 297, 512, 936, 0]
PHASE_W = [0, 0, 1, 1, 2, 4, 0]
SEE_VAL = [0, 100, 320, 330, 500, 900, 20000]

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

# MG[color][ptype][square] -> signed value (white positive)
MG = [[None] * 7, [None] * 7]
EG = [[None] * 7, [None] * 7]
for _pt in range(1, 7):
    MG[1][_pt] = [MG_VAL[_pt] + MG_T[_pt][sq ^ 56] for sq in range(64)]
    EG[1][_pt] = [EG_VAL[_pt] + EG_T[_pt][sq ^ 56] for sq in range(64)]
    MG[0][_pt] = [-(MG_VAL[_pt] + MG_T[_pt][sq]) for sq in range(64)]
    EG[0][_pt] = [-(EG_VAL[_pt] + EG_T[_pt][sq]) for sq in range(64)]

INF = 10 ** 7
MATE = 100000
MATE_BOUND = MATE - 1000
EXACT, LOWER, UPPER = 0, 1, 2
NULL_MOVE = chess.Move.null()


class Timeout(Exception):
    pass


def _key(board):
    try:
        return board._transposition_key()
    except Exception:
        import chess.polyglot
        return chess.polyglot.zobrist_hash(board)


class Engine:
    def __init__(self):
        self.tt = {}
        self.htab = [[0] * 4096, [0] * 4096]

    # -------------------------------------------------------------------
    def delta(self, m, mg, eg, ph):
        b = self.board
        c = b.turn
        frm = m.from_square
        to = m.to_square
        pt = b.piece_type_at(frm)
        MGc = MG[c]
        EGc = EG[c]
        mg -= MGc[pt][frm]
        eg -= EGc[pt][frm]
        if m.promotion:
            np_ = m.promotion
            mg += MGc[np_][to]
            eg += EGc[np_][to]
            ph += PHASE_W[np_]
        else:
            mg += MGc[pt][to]
            eg += EGc[pt][to]
        if pt == 6 and abs(to - frm) == 2:
            if to > frm:
                rf, rt = frm + 3, frm + 1
            else:
                rf, rt = frm - 4, frm - 1
            R = MGc[4]
            E = EGc[4]
            mg += R[rt] - R[rf]
            eg += E[rt] - E[rf]
        else:
            cap = b.piece_type_at(to)
            opp = not c
            if cap:
                mg -= MG[opp][cap][to]
                eg -= EG[opp][cap][to]
                ph -= PHASE_W[cap]
            elif pt == 1 and (to - frm) % 8 != 0:
                capsq = to - 8 if c else to + 8
                mg -= MG[opp][1][capsq]
                eg -= EG[opp][1][capsq]
        return mg, eg, ph

    def evaluate(self, mg, eg, ph):
        b = self.board
        p = ph if ph < 24 else 24
        if p < 0:
            p = 0
        s = (mg * p + eg * (24 - p)) // 24
        if p <= 6 and (s > 200 or s < -200):
            strong = s > 0
            sk = b.king(strong)
            lk = b.king(not strong)
            if sk is not None and lk is not None:
                lf, lr = lk & 7, lk >> 3
                cd = max(3 - lf, lf - 4) + max(3 - lr, lr - 4)
                md = abs(lf - (sk & 7)) + abs(lr - (sk >> 3))
                bonus = 12 * cd + 5 * (14 - md)
                s += bonus if strong else -bonus
        if p <= 2 and not (b.pawns):
            # no pawns: tiny material edges are drawn
            if -400 < s < 400:
                s //= 8
        return (s if b.turn else -s) + 10

    # -------------------------------------------------------------------
    def order(self, moves, ttm, ply):
        b = self.board
        k = self.killers[ply] if ply < 128 else (None, None)
        ht = self.htab[b.turn]
        scored = []
        pta = b.piece_type_at
        for m in moves:
            if m == ttm:
                s = 10 ** 8
            else:
                to = m.to_square
                v = pta(to)
                if v:
                    s = 10 ** 7 + v * 10 - pta(m.from_square)
                elif m.promotion:
                    s = 9 * 10 ** 6 + m.promotion
                elif m == k[0]:
                    s = 8 * 10 ** 6
                elif m == k[1]:
                    s = 7 * 10 ** 6
                else:
                    s = ht[m.from_square * 64 + to]
            scored.append((s, m))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [m for _, m in scored]

    # -------------------------------------------------------------------
    def qs(self, alpha, beta, ply, mg, eg, ph):
        self.nodes += 1
        if (self.nodes & 31) == 0 and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.board
        if ply > 80:
            return self.evaluate(mg, eg, ph)
        in_check = b.is_check()
        if in_check:
            moves = list(b.generate_legal_moves())
            if not moves:
                return -MATE + ply
            best = -INF
            moves = self.order(moves, None, ply if ply < 128 else 127)
            stand = None
        else:
            stand = self.evaluate(mg, eg, ph)
            if stand >= beta:
                return stand
            if stand > alpha:
                alpha = stand
            best = stand
            caps = list(b.generate_legal_captures())
            if not caps:
                return stand
            pta = b.piece_type_at
            sc = []
            opp = not b.turn
            for m in caps:
                v = pta(m.to_square) or 1
                a = pta(m.from_square)
                if not m.promotion:
                    if stand + SEE_VAL[v] + 200 < alpha:
                        continue
                    if a != 6 and SEE_VAL[a] > SEE_VAL[v] + 50 and b.is_attacked_by(opp, m.to_square):
                        continue
                sc.append((v * 10 - a, m))
            sc.sort(key=lambda x: x[0], reverse=True)
            moves = [m for _, m in sc]
        for m in moves:
            nmg, neg, nph = self.delta(m, mg, eg, ph)
            b.push(m)
            score = -self.qs(-beta, -alpha, ply + 1, nmg, neg, nph)
            b.pop()
            if score > best:
                best = score
                if score > alpha:
                    alpha = score
                    if score >= beta:
                        return score
        return best

    # -------------------------------------------------------------------
    def search(self, depth, alpha, beta, ply, mg, eg, ph, null_ok):
        self.nodes += 1
        if (self.nodes & 31) == 0 and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.board
        key = _key(b)
        if key in self.path or self.hist.get(key, 0) >= 1 or b.halfmove_clock >= 100:
            return 0
        if ply > 60:
            return self.evaluate(mg, eg, ph)
        in_check = b.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.qs(alpha, beta, ply, mg, eg, ph)

        pv = beta - alpha > 1
        tte = self.tt.get(key)
        ttmove = None
        if tte is not None:
            tdepth, tscore, tflag, ttmove = tte
            if tdepth >= depth and not pv:
                if tscore > MATE_BOUND:
                    tscore -= ply
                elif tscore < -MATE_BOUND:
                    tscore += ply
                if tflag == EXACT:
                    return tscore
                if tflag == LOWER and tscore >= beta:
                    return tscore
                if tflag == UPPER and tscore <= alpha:
                    return tscore

        ev = None
        if not in_check:
            ev = self.evaluate(mg, eg, ph)
            if not pv and depth <= 3 and ev - 120 * depth >= beta and beta > -MATE_BOUND:
                return ev
            if (null_ok and not pv and depth >= 3 and ev >= beta
                    and (b.occupied_co[b.turn] & ~(b.pawns | b.kings))):
                R = 3 if depth >= 6 else 2
                b.push(NULL_MOVE)
                score = -self.search(depth - 1 - R, -beta, -beta + 1, ply + 1, mg, eg, ph, False)
                b.pop()
                if score >= beta:
                    return beta if score > MATE_BOUND else score

        moves = list(b.generate_legal_moves())
        if not moves:
            return -MATE + ply if in_check else 0
        moves = self.order(moves, ttmove, ply if ply < 128 else 127)

        futile = (not pv and not in_check and depth <= 2 and ev is not None
                  and ev + 120 + 120 * depth <= alpha)
        lmp_limit = 4 + 4 * depth * depth if (not pv and not in_check and depth <= 3) else 999

        orig_alpha = alpha
        best = -INF
        bestmove = None
        self.path.add(key)
        nd = depth - 1
        searched = 0
        for i, m in enumerate(moves):
            quiet = not m.promotion and not b.is_capture(m)
            if quiet and searched > 0 and i >= lmp_limit and best > -MATE_BOUND:
                continue
            nmg, neg, nph = self.delta(m, mg, eg, ph)
            b.push(m)
            gives_check = b.is_check()
            if futile and quiet and searched > 0 and not gives_check:
                b.pop()
                continue
            if searched == 0:
                score = -self.search(nd, -beta, -alpha, ply + 1, nmg, neg, nph, True)
            else:
                r = 0
                if depth >= 3 and i >= 3 and quiet and not in_check and not gives_check:
                    r = 1 if i < 8 else 2
                    if pv:
                        r -= 1
                    if r > nd - 1:
                        r = max(0, nd - 1)
                score = -self.search(nd - r, -alpha - 1, -alpha, ply + 1, nmg, neg, nph, True)
                if score > alpha and r > 0:
                    score = -self.search(nd, -alpha - 1, -alpha, ply + 1, nmg, neg, nph, True)
                if score > alpha and score < beta:
                    score = -self.search(nd, -beta, -alpha, ply + 1, nmg, neg, nph, True)
            b.pop()
            searched += 1
            if score > best:
                best = score
                bestmove = m
                if score > alpha:
                    alpha = score
                    if score >= beta:
                        if quiet:
                            if ply < 128:
                                kl = self.killers[ply]
                                if kl[0] != m:
                                    kl[1] = kl[0]
                                    kl[0] = m
                            ht = self.htab[b.turn]
                            idx = m.from_square * 64 + m.to_square
                            ht[idx] += depth * depth
                            if ht[idx] > 1000000:
                                for j in range(4096):
                                    ht[j] //= 2
                        break
        self.path.discard(key)

        if searched == 0:
            return alpha if ev is None else ev
        if best <= orig_alpha:
            flag = UPPER
        elif best >= beta:
            flag = LOWER
        else:
            flag = EXACT
        st = best
        if st > MATE_BOUND:
            st += ply
        elif st < -MATE_BOUND:
            st -= ply
        self.tt[key] = (depth, st, flag, bestmove)
        return best

    # -------------------------------------------------------------------
    def root(self, depth, moves, mg, eg, ph):
        b = self.board
        alpha = -INF
        beta = INF
        best = None
        bestscore = -INF
        for i, m in enumerate(moves):
            nmg, neg, nph = self.delta(m, mg, eg, ph)
            b.push(m)
            if i == 0:
                score = -self.search(depth - 1, -beta, -alpha, 1, nmg, neg, nph, True)
            else:
                score = -self.search(depth - 1, -alpha - 1, -alpha, 1, nmg, neg, nph, True)
                if score > alpha:
                    score = -self.search(depth - 1, -beta, -alpha, 1, nmg, neg, nph, True)
            b.pop()
            if score > bestscore:
                bestscore = score
                best = m
                if score > alpha:
                    alpha = score
                self.partial_best = m
        moves.remove(best)
        moves.insert(0, best)
        return best, bestscore

    def choose(self, board, seconds):
        start = time.perf_counter()
        budget = max(0.02, seconds * 0.6)
        self.deadline = start + budget
        self.board = board
        self.nodes = 0
        self.killers = [[None, None] for _ in range(130)]
        self.path = set()
        if len(self.tt) > 400000:
            self.tt.clear()
        for t in self.htab:
            for j in range(4096):
                t[j] >>= 3

        # history for repetition detection
        self.hist = {}
        try:
            tmp = board.copy()
            n = min(board.halfmove_clock, len(tmp.move_stack))
            self.hist[_key(tmp)] = 1
            for _ in range(n):
                tmp.pop()
                k = _key(tmp)
                self.hist[k] = self.hist.get(k, 0) + 1
        except Exception:
            pass

        mg = eg = ph = 0
        for sq, p in board.piece_map().items():
            mg += MG[p.color][p.piece_type][sq]
            eg += EG[p.color][p.piece_type][sq]
            ph += PHASE_W[p.piece_type]

        moves = list(board.generate_legal_moves())
        best = moves[0]
        tte = self.tt.get(_key(board))
        moves = self.order(moves, tte[3] if tte else None, 0)
        best = moves[0]
        if len(moves) == 1:
            return best
        try:
            for depth in range(1, 64):
                self.partial_best = None
                m, score = self.root(depth, moves, mg, eg, ph)
                best = m
                if abs(score) > MATE_BOUND:
                    break
                if time.perf_counter() - start > budget * 0.45:
                    break
        except Timeout:
            if self.partial_best is not None:
                best = self.partial_best
        return best


_ENGINE = Engine()


def choose(board, seconds):
    try:
        legal = list(board.legal_moves)
        if not legal:
            return None
        mv = _ENGINE.choose(board.copy(), seconds)
        if mv is not None and mv in legal:
            return mv
        return legal[0]
    except Exception:
        try:
            return next(iter(board.legal_moves))
        except Exception:
            return None