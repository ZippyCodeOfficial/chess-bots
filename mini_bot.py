import time

import chess

VALUES = [0, 1, 3, 3, 5, 9, 0]
positions = 0


def material(board):
    score = 0
    for piece in board.piece_map().values():
        value = VALUES[piece.piece_type]
        score += value if piece.color == board.turn else -value
    return score


def search(board, depth):
    global positions
    positions += 1
    if not board.legal_moves:
        return -1000 if board.is_check() else 0
    if depth == 0:
        return material(board)
    best = -1000
    for move in board.legal_moves:
        board.push(move)
        score = -search(board, depth - 1)
        board.pop()
        best = max(best, score)
    return best


board = chess.Board("8/5Qpk/2p2p1p/3p3P/3Bb3/2P2qP1/5P1K/8 w - - 5 45")
for depth in range(1, 5):
    positions = 0
    start = time.perf_counter()
    search(board, depth)
    seconds = time.perf_counter() - start
    print(f"depth {depth}: {positions:,} positions, {seconds:.2f} s")
