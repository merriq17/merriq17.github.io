"""Search routines used in the evaluation. All of them use the game's own evaluateBoard()."""
import harness as h, inference_engine as ie

class Counter:
    def __init__(self): self.nodes = 0

# ---- Milestone 2 method: weighted-material minimax over the game's simulatedMoves() --------
def m2_minimax(g, board, colour, maxc, depth, cnt):
    cnt.nodes += 1
    moves = g.simulatedMoves(board, colour)
    if not moves:
        return -10000 if colour == maxc else 10000
    if depth == 0:
        return g.evaluateBoard(board, maxc)
    other = ie.other(colour)
    vals = (m2_minimax(g, g.applySimMove(board, m), other, maxc, depth - 1, cnt) for m in moves)
    return max(vals) if colour == maxc else min(vals)

def m2_alphabeta(g, board, colour, maxc, depth, alpha, beta, cnt):
    cnt.nodes += 1
    moves = g.simulatedMoves(board, colour)
    if not moves:
        return -10000 if colour == maxc else 10000
    if depth == 0:
        return g.evaluateBoard(board, maxc)
    other = ie.other(colour)
    if colour == maxc:
        best = -99999
        for m in moves:
            best = max(best, m2_alphabeta(g, g.applySimMove(board, m), other, maxc, depth - 1, alpha, beta, cnt))
            alpha = max(alpha, best)
            if alpha >= beta: break
        return best
    best = 99999
    for m in moves:
        best = min(best, m2_alphabeta(g, g.applySimMove(board, m), other, maxc, depth - 1, alpha, beta, cnt))
        beta = min(beta, best)
        if alpha >= beta: break
    return best

def m2_choose(g, colour, depth, cnt, prune=False):
    board = g.boardState()
    moves = g.simulatedMoves(board, colour)
    if not moves: return None, None, []
    best, bs, scored = moves[0], -99999, []
    for m in moves:
        nb = g.applySimMove(board, m)
        if prune:
            s = m2_alphabeta(g, nb, ie.other(colour), colour, depth - 1, bs if bs > -99999 else -99999, 99999, cnt)
            # with a raised lower bound, scores <= bs are only bounds, never new bests
        else:
            s = m2_minimax(g, nb, ie.other(colour), colour, depth - 1, cnt)
        scored.append((m, s))
        if s > bs: best, bs = m, s
    return best, bs, scored

# ---- Combined method: forward-chaining legal sequences + the same heuristic minimax -------
def comb_minimax(g, board, colour, maxc, depth, cnt):
    cnt.nodes += 1
    seqs = ie.legal_sequences(board, colour)
    if not seqs:
        return -10000 if colour == maxc else 10000
    if depth == 0:
        return g.evaluateBoard(board, maxc)
    other = ie.other(colour)
    vals = (comb_minimax(g, ie.apply_sequence(board, s), other, maxc, depth - 1, cnt) for s in seqs)
    return max(vals) if colour == maxc else min(vals)

def comb_choose(g, colour, depth, cnt):
    board = g.boardState()
    seqs = ie.legal_sequences(board, colour)
    if not seqs: return None, None, []
    best, bs, scored = seqs[0], -99999, []
    for s in seqs:
        v = comb_minimax(g, ie.apply_sequence(board, s), ie.other(colour), colour, depth - 1, cnt)
        scored.append((s, v))
        if v > bs: best, bs = s, v
    return best, bs, scored

def comb_alphabeta(g, board, colour, maxc, depth, alpha, beta, cnt):
    cnt.nodes += 1
    seqs = ie.legal_sequences(board, colour)
    if not seqs:
        return -10000 if colour == maxc else 10000
    if depth == 0:
        return g.evaluateBoard(board, maxc)
    other = ie.other(colour)
    if colour == maxc:
        best = -99999
        for s in seqs:
            best = max(best, comb_alphabeta(g, ie.apply_sequence(board, s), other, maxc, depth - 1, alpha, beta, cnt))
            alpha = max(alpha, best)
            if alpha >= beta: break
        return best
    best = 99999
    for s in seqs:
        best = min(best, comb_alphabeta(g, ie.apply_sequence(board, s), other, maxc, depth - 1, alpha, beta, cnt))
        beta = min(beta, best)
        if alpha >= beta: break
    return best

def comb_choose_ab(g, colour, depth, cnt):
    board = g.boardState()
    seqs = ie.legal_sequences(board, colour)
    if not seqs: return None, None
    best, bs = seqs[0], -99999
    for s in seqs:
        v = comb_alphabeta(g, ie.apply_sequence(board, s), ie.other(colour), colour, depth - 1, bs, 99999, cnt)
        if v > bs: best, bs = s, v
    return best, bs
