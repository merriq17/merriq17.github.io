"""Seeded corpus of mid-game positions reached by random legal play from the standard start."""
import random
import harness as h, inference_engine as ie

def corpus(n=30, seed=7, min_ply=6, max_ply=40):
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        g = h.standard_game()
        board, colour = g.boardState(), 'White'
        target = rng.randint(min_ply, max_ply)
        ok = True
        for _ in range(target):
            seqs = ie.legal_sequences(board, colour)
            if not seqs:
                ok = False
                break
            board = ie.apply_sequence(board, rng.choice(seqs))
            colour = ie.other(colour)
        if ok and len(ie.legal_sequences(board, colour)) > 1:
            out.append((board, colour))
    return out
