import chess
import time
import gc

MATE = 100000
MATE_BOUND = MATE - 1000
INF = 10 ** 9

PV = [0, 100, 320, 330, 500, 900, 20000]
PH = [0, 0, 1, 1, 2, 4, 0]
MGV = [0, 82, 337, 365, 477, 1025, 0]
EGV = [0, 94, 281, 297, 512, 936, 0]

mg_pawn = [0]*8 + [98,134,61,95,68,126,34,-11, -6,7,26,31,65,56,25,-20, -14,13,6,21,23,12,17,-23,
 -27,-2,-5,12,17,6,10,-25, -26,-4,-4,-10,3,3,33,-12, -35,-1,-20,-23,-15,24,38,-22] + [0]*8
eg_pawn = [0]*8 + [178,173,158,134,147,132,165,187, 94,100,85,67,56,53,82,84, 32,24,13,5,-2,4,17,17,
 13,9,-3,-7,-7,-8,3,-1, 4,7,-6,1,0,-5,-1,-8, 13,8,8,10,13,0,2,-7] + [0]*8
mg_knight = [-167,-89,-34,-49,61,-97,-15,-107, -73,-41,72,36,23,62,7,-17, -47,60,37,65,84,129,73,44,
 -9,17,19,53,37,69,18,22, -13,4,16,13,28,19,21,-8, -23,-9,12,10,19,17,25,-16,
 -29,-53,-12,-3,-1,18,-14,-19, -105,-21,-58,-33,-17,-28,-19,-23]
eg_knight = [-58,-38,-13,-28,-31,-27,-63,-99, -25,-8,-25,-2,-9,-25,-24,-52, -24,-20,10,9,-1,-9,-19,-41,
 -17,3,22,22,22,11,8,-18, -18,-6,16,25,16,17,4,-18, -23,-3,-1,15,10,-3,-20,-22,
 -42,-20,-10,-5,-2,-20,-23,-44, -29,-51,-23,-15,-22,-18,-50,-64]
mg_bishop = [-29,4,-82,-37,-25,-42,7,-8, -26,16,-18,-13,30,59,18,-47, -16,37,43,40,35,50,37,-2,
 -4,5,19,50,37,37,7,-2, -6,13,13,26,34,12,10,4, 0,15,15,15,14,27,18,10,
 4,15,16,0,7,21,33,1, -33,-3,-14,-21,-13,-12,-39,-21]
eg_bishop = [-14,-21,-11,-8,-7,-9,-17,-24, -8,-4,7,-12,-3,-13,-4,-14, 2,-8,0,-1,-2,6,0,4,
 -3,9,12,9,14,10,3,2, -6,3,13,19,7,10,-3,-9, -12,-3,8,10,13,3,-7,-15,
 -14,-18,-7,-1,4,-9,-15,-27, -23,-9,-23,-5,-9,-16,-5,-17]
mg_rook = [32,42,32,51,63,9,31,43, 27,32,58,62,80,67,26,44, -5,19,26,36,17,45,61,16,
 -24,-11,7,26,24,35,-8,-20, -36,-26,-12,-1,9,-7,6,-23, -45,-25,-16,-17,3,0,-5,-33,
 -44,-16,-20,-9,-1,11,-6,-71, -19,-13,1,17,16,7,-37,-26]
eg_rook = [13,10,18,15,12,12,8,5, 11,13,13,11,-3,3,8,3, 7,7,7,5,4,-3,-5,-3,
 4,3,13,1,2,1,-1,2, 3,5,8,4,-5,-6,-8,-11, -4,0,-5,-1,-7,-12,-8,-16,
 -6,-6,0,2,-9,-9,-11,-3, -9,2,3,-1,-5,-13,4,-20]
mg_queen = [-28,0,29,12,59,44,43,45, -24,-39,-5,1,-16,57,28,54, -13,-17,7,8,29,56,47,57,
 -27,-27,-16,-16,-1,17,-2,1, -9,-26,-9,-10,-2,-4,3,-3, -14,2,-11,-2,-5,2,14,5,
 -35,-8,11,2,8,15,-3,1, -1,-18,-9,10,-15,-25,-31,-50]
eg_queen = [-9,22,22,27,27,19,10,20, -17,20,32,41,58,25,30,0, -20,6,9,49,47,35,19,9,
 3,22,24,45,57,40,57,36, -18,28,19,47,31,34,39,23, -16,-27,15,6,9,17,10,5,
 -22,-23,-30,-16,-16,-23,-36,-32, -33,-28,-22,-43,-5,-32,-20,-41]
mg_king = [-65,23,16,-15,-56,-34,2,13, 29,-1,-20,-7,-8,-4,-38,-29, -9,24,2,-16,-20,6,22,-22,
 -17,-20,-12,-27,-30,-25,-14,-36, -49,-1,-27,-39,-46,-44,-33,-51, -14,-14,-22,-46,-44,-30,-15,-27,
 1,7,-8,-64,-43,-16,9,8, -15,36,12,-54,8,-28,24,14]
eg_king = [-74,-35,-18,-18,-11,15,4,-17, -12,17,14,17,17,38,23,11, 10,17,23,15,20,45,44,13,
 -8,22,24,27,26,33,26,3, -18,-4,21,24,27,23,9,-11, -19,-3,11,21,23,16,7,-9,
 -27,-11,4,13,14,4,-5,-17, -53,-34,-21,-11,-28,-14,-24,-43]

MGT = [None, mg_pawn, mg_knight, mg_bishop, mg_rook, mg_queen, mg_king]
EGT = [None, eg_pawn, eg_knight, eg_bishop, eg_rook, eg_queen, eg_king]

MG = [[[0]*64 for _ in range(7)] for _ in range(2)]
EG = [[[0]*64 for _ in range(7)] for _ in range(2)]
for pt in range(1, 7):
    for sq in range(64):
        MG[1][pt][sq] = MGV[pt] + MGT[pt][sq ^ 56]
        EG[1][pt][sq] = EGV[pt] + EGT[pt][sq ^ 56]
        MG[0][pt][sq] = -(MGV[pt] + MGT[pt][sq])
        EG[0][pt][sq] = -(EGV[pt] + EGT[pt][sq])

CMD = [0]*64
for sq in range(64):
    f, r = sq & 7, sq >> 3
    CMD[sq] = max(3 - f, f - 4) + max(3 - r, r - 4)

NULL = chess.Move.null()


class Timeout(Exception):
    pass


def poskey(b):
    return (b.pawns, b.knights, b.bishops, b.rooks, b.queens, b.kings,
            b.occupied_co[1], b.occupied, b.turn, b.castling_rights, b.ep_square)


class Engine:
    def __init__(self):
        self.tt = {}
        self.hist = [0] * 8192

    def delta(self, m):
        b = self.b
        fr, to = m.from_square, m.to_square
        p = b.piece_type_at(fr)
        c = 1 if b.turn else 0
        mgt = MG[c]; egt = EG[c]
        dm = -mgt[p][fr]; de = -egt[p][fr]; dp = 0
        promo = m.promotion
        if promo:
            dm += mgt[promo][to]; de += egt[promo][to]; dp += PH[promo]
        else:
            dm += mgt[p][to]; de += egt[p][to]
        cap = b.piece_type_at(to)
        o = 1 - c
        if cap:
            dm -= MG[o][cap][to]; de -= EG[o][cap][to]; dp -= PH[cap]
        elif p == 1 and to == b.ep_square and (fr & 7) != (to & 7):
            cs = to - 8 if c else to + 8
            dm -= MG[o][1][cs]; de -= EG[o][1][cs]
        elif p == 6 and abs(to - fr) == 2:
            if to > fr:
                rf, rt = fr + 3, fr + 1
            else:
                rf, rt = fr - 4, fr - 1
            dm += mgt[4][rt] - mgt[4][rf]
            de += egt[4][rt] - egt[4][rf]
        return dm, de, dp

    def evaluate(self, mg, eg, ph):
        b = self.b
        p = ph if ph < 24 else 24
        if p <= 6 and abs(eg) > 250:
            winner = eg > 0
            loser = not winner
            if not (b.pawns & b.occupied_co[loser]):
                wk = b.king(winner); lk = b.king(loser)
                if wk is not None and lk is not None:
                    md = abs((wk & 7) - (lk & 7)) + abs((wk >> 3) - (lk >> 3))
                    bonus = 10 * CMD[lk] + 4 * (14 - md)
                    eg += bonus if winner else -bonus
        s = (mg * p + eg * (24 - p)) // 24
        return (s if b.turn else -s) + 10

    def qs(self, alpha, beta, ply, mg, eg, ph):
        self.nodes += 1
        if not (self.nodes & 63) and time.perf_counter() > self.deadline:
            raise Timeout()
        stand = self.evaluate(mg, eg, ph)
        if stand >= beta:
            return stand
        if stand > alpha:
            alpha = stand
        if ply > 60:
            return stand
        b = self.b
        opp = not b.turn
        pat = b.piece_type_at
        caps = []
        for m in b.generate_legal_captures():
            v = pat(m.to_square) or 1
            a = pat(m.from_square)
            if not m.promotion and stand + PV[v] + 200 < alpha:
                continue
            caps.append((PV[v] * 10 - PV[a] // 10 + (PV[m.promotion] if m.promotion else 0), m, a, v))
        if not caps:
            return alpha
        caps.sort(key=lambda x: x[0], reverse=True)
        for _, m, a, v in caps:
            if not m.promotion and PV[a] > PV[v] + 50 and b.is_attacked_by(opp, m.to_square):
                continue
            dm, de, dp = self.delta(m)
            b.push(m)
            s = -self.qs(-beta, -alpha, ply + 1, mg + dm, eg + de, ph + dp)
            b.pop()
            if s > alpha:
                alpha = s
                if s >= beta:
                    return s
        return alpha

    def order(self, moves, ttm, ply):
        b = self.b
        pat = b.piece_type_at
        killers = self.killers[ply]
        h = self.hist
        base = 4096 if b.turn else 0
        out = []
        for m in moves:
            to = m.to_square
            v = pat(to)
            if v:
                s = 100000 + PV[v] * 10 - PV[pat(m.from_square)] // 10
                q = False
            elif m.promotion:
                s = 90000 + m.promotion
                q = False
            else:
                q = True
                if m == killers[0] or m == killers[1]:
                    s = 80000
                else:
                    s = h[base + m.from_square * 64 + to]
                    if s > 70000:
                        s = 70000
            if m == ttm:
                s = 1000000
            out.append((s, q, m))
        out.sort(key=lambda x: x[0], reverse=True)
        return out

    def search(self, depth, alpha, beta, ply, mg, eg, ph, do_null):
        self.nodes += 1
        if not (self.nodes & 63) and time.perf_counter() > self.deadline:
            raise Timeout()
        b = self.b
        key = poskey(b)
        if key in self.rep:
            return 0
        if b.halfmove_clock >= 100:
            return 0
        in_check = b.is_check()
        if in_check:
            depth += 1
        if depth <= 0:
            return self.qs(alpha, beta, ply, mg, eg, ph)
        if ply > 100:
            return self.evaluate(mg, eg, ph)

        ttm = None
        tte = self.tt.get(key)
        if tte is not None:
            td, ts, tf, ttm = tte
            if td >= depth:
                if ts > MATE_BOUND:
                    ts -= ply
                elif ts < -MATE_BOUND:
                    ts += ply
                if tf == 0:
                    return ts
                if tf == 1 and ts >= beta:
                    return ts
                if tf == 2 and ts <= alpha:
                    return ts

        pv = beta - alpha > 1
        ev = None
        if not in_check and not pv:
            ev = self.evaluate(mg, eg, ph)
            if depth <= 3 and ev - 100 * depth >= beta and abs(beta) < MATE_BOUND:
                return ev
            if do_null and depth >= 3 and ev >= beta and \
                    (b.occupied_co[b.turn] & ~(b.pawns | b.kings)):
                R = 3 if depth >= 6 else 2
                b.push(NULL)
                s = -self.search(depth - 1 - R, -beta, -beta + 1, ply + 1, mg, eg, ph, False)
                b.pop()
                if s >= beta:
                    return beta if s > MATE_BOUND else s

        moves = list(b.generate_legal_moves())
        if not moves:
            return -MATE + ply if in_check else 0
        ordered = self.order(moves, ttm, ply)

        futile = (ev is not None and depth <= 2 and ev + 150 * depth <= alpha)

        self.rep.add(key)
        best = -INF
        bestm = None
        orig_alpha = alpha
        i = 0
        for _, q, m in ordered:
            if futile and i > 0 and q:
                i += 1
                continue
            dm, de, dp = self.delta(m)
            b.push(m)
            nmg, neg, nph = mg + dm, eg + de, ph + dp
            if i == 0:
                s = -self.search(depth - 1, -beta, -alpha, ply + 1, nmg, neg, nph, True)
            else:
                r = 0
                if depth >= 3 and i >= 3 and q and not in_check:
                    r = 1
                    if i >= 8 and depth >= 5:
                        r = 2
                s = -self.search(depth - 1 - r, -alpha - 1, -alpha, ply + 1, nmg, neg, nph, True)
                if s > alpha and (r > 0 or s < beta):
                    s = -self.search(depth - 1, -beta, -alpha, ply + 1, nmg, neg, nph, True)
            b.pop()
            i += 1
            if s > best:
                best = s
                bestm = m
                if s > alpha:
                    alpha = s
                    if alpha >= beta:
                        if q:
                            k = self.killers[ply]
                            if k[0] != m:
                                k[1] = k[0]
                                k[0] = m
                            idx = (4096 if b.turn else 0) + m.from_square * 64 + m.to_square
                            self.hist[idx] += depth * depth
                        break
        self.rep.discard(key)

        if best <= orig_alpha:
            flag = 2
        elif best >= beta:
            flag = 1
        else:
            flag = 0
        ss = best
        if ss > MATE_BOUND:
            ss += ply
        elif ss < -MATE_BOUND:
            ss -= ply
        self.tt[key] = (depth, ss, flag, bestm)
        return best

    def root(self, depth, moves, mg, eg, ph):
        b = self.b
        alpha, beta = -INF, INF
        best = None
        for i, m in enumerate(moves):
            dm, de, dp = self.delta(m)
            b.push(m)
            if i == 0:
                s = -self.search(depth - 1, -beta, -alpha, 1, mg + dm, eg + de, ph + dp, True)
            else:
                s = -self.search(depth - 1, -alpha - 1, -alpha, 1, mg + dm, eg + de, ph + dp, True)
                if s > alpha:
                    s = -self.search(depth - 1, -beta, -alpha, 1, mg + dm, eg + de, ph + dp, True)
            b.pop()
            if s > alpha:
                alpha = s
                best = m
                self.cur_best = m
        return alpha, best

    def run(self, board, seconds, start, legal):
        self.b = board
        self.deadline = start + seconds * 0.6
        self.nodes = 0
        self.killers = [[None, None] for _ in range(256)]
        self.hist = [h >> 3 for h in self.hist]
        if len(self.tt) > 400000:
            self.tt = {}

        # repetition history
        rep = set()
        try:
            tmp = board.copy()
            n = min(board.halfmove_clock, len(tmp.move_stack))
            for _ in range(n):
                tmp.pop()
                rep.add(poskey(tmp))
        except Exception:
            pass
        rep.add(poskey(board))
        self.rep = rep

        mg = eg = ph = 0
        for sq, p in board.piece_map().items():
            c = 1 if p.color else 0
            mg += MG[c][p.piece_type][sq]
            eg += EG[c][p.piece_type][sq]
            ph += PH[p.piece_type]

        tte = self.tt.get(poskey(board))
        ttm = tte[3] if tte else None
        moves = [m for _, _, m in self.order(legal, ttm, 0)]
        best = moves[0]
        for depth in range(1, 100):
            self.cur_best = None
            try:
                score, mv = self.root(depth, moves, mg, eg, ph)
            except Timeout:
                if self.cur_best is not None:
                    best = self.cur_best
                break
            if mv is not None:
                best = mv
                moves.remove(mv)
                moves.insert(0, mv)
            if score > MATE_BOUND:
                break
            if time.perf_counter() - start > seconds * 0.4:
                break
        return best


_engine = Engine()


def choose(board, seconds):
    start = time.perf_counter()
    legal = list(board.legal_moves)
    if not legal:
        return None
    if len(legal) == 1:
        return legal[0]
    gc_was = gc.isenabled()
    gc.disable()
    try:
        mv = _engine.run(board, seconds, start, legal)
        if mv in legal:
            return mv
        return legal[0]
    except Exception:
        return legal[0]
    finally:
        if gc_was:
            gc.enable()