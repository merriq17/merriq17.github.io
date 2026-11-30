"""Finds a small position where the Milestone 2 pipeline and the combined pipeline choose differently (used by Run 7)."""
import random, pickle, harness as h, inference_engine as ie, search as sr, crosscheck as cc
rng = random.Random(7); found = []
for _ in range(4000):
    pcs = cc.random_position(rng)
    if len(pcs) > 8: continue
    for colour in ('White', 'Black'):
        g = h.make_game(pcs, turn=colour, comp=colour); b = g.boardState()
        seqs = ie.legal_sequences(b, colour)
        if not any(s[0] == 'jump' and len(s[2]) > 1 for s in seqs): continue
        m, ms, _ = sr.m2_choose(g, colour, 3, sr.Counter())
        s, ss, _ = sr.comb_choose(g, colour, 3, sr.Counter())
        if tuple(m) != ie.first_step(s):
            found.append((len(pcs), len(seqs), pcs, colour, m, ms, s, ss))
found.sort(key=lambda t: (t[0], t[1]))
pickle.dump(found[:10], open('found.pkl', 'wb'))
print(len(found), 'examples; smallest uses', found[0][0], 'pieces')
