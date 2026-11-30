"""Benchmarks: original search vs the enhanced search on the same seeded positions.
Writes bench_results.json and prints the tables used in the narrative."""
import time, json, statistics as st
import harness as h, search as sr, enhanced_search as es, positions, inference_engine as ie

G = h.standard_game()            # only its evaluateBoard() is used by the original routines
P = positions.corpus(20, seed=2026)

class CountingEngine:
    """Counts how many times the original search runs the inference engine."""
    def __init__(self): self.calls = 0; self.orig = ie.legal_sequences
    def __enter__(self):
        def wrapped(b, c):
            self.calls += 1
            return self.orig(b, c)
        ie.legal_sequences = wrapped; return self
    def __exit__(self, *a): ie.legal_sequences = self.orig

def original(board, colour, depth, prune):
    cnt = sr.Counter()
    # original root loop (search.comb_choose / comb_choose_ab) on an explicit board
    seqs = ie.legal_sequences(board, colour); best = -99999
    for s in seqs:
        nb = ie.apply_sequence(board, s)
        if prune: v = sr.comb_alphabeta(G, nb, ie.other(colour), colour, depth - 1, best, 99999, cnt)
        else:     v = sr.comb_minimax(G, nb, ie.other(colour), colour, depth - 1, cnt)
        best = max(best, v)
    return best, cnt.nodes

def row(name, depth, f):
    nodes, calls, secs, scores = [], [], [], []
    for b, c in P:
        with CountingEngine() as ce:
            t = time.perf_counter(); sc, n = f(b, c, depth); dt = time.perf_counter() - t
        nodes.append(n); calls.append(ce.calls); secs.append(dt); scores.append(sc)
    return {'method': name, 'depth': depth, 'nodes': sum(nodes), 'engine_calls': sum(calls),
            'ms_per_move': 1000 * st.mean(secs), 'ms_max': 1000 * max(secs), 'scores': scores}

def enh(o, t, k):
    def f(b, c, d):
        r = es.Searcher(o, t, k).choose(b, c, depth=d)
        return r.score, r.nodes
    return f

if __name__ == '__main__':
    out = {'fixed': [], 'budget': []}
    for depth in (3, 4, 5, 6):
        rows = []
        if depth <= 4:
            rows.append(row('Original minimax', depth, lambda b, c, d: original(b, c, d, False)))
        rows.append(row('Original alpha-beta', depth, lambda b, c, d: original(b, c, d, True)))
        rows.append(row('+ move ordering', depth, enh(True, False, False)))
        rows.append(row('+ ordering + table', depth, enh(True, True, False)))
        rows.append(row('Enhanced (all)', depth, enh(True, True, True)))
        ref = rows[-1]['scores']
        for r in rows:
            r['same_value_as_enhanced'] = all(a == b for a, b in zip(r['scores'], ref)) if r['method'] != 'Original alpha-beta' else None
            print('d=%d %-22s nodes %8d  engine %8d  %8.1f ms/move (max %7.1f)' % (depth, r['method'], r['nodes'], r['engine_calls'], r['ms_per_move'], r['ms_max']), flush=True)
        out['fixed'] += rows
    for tl in (0.1, 0.25, 0.5, 1.0):
        depths, secs = [], []
        for b, c in P:
            t = time.perf_counter(); r = es.choose(b, c, time_limit=tl); secs.append(time.perf_counter() - t); depths.append(r.depth)
        d = {'time_limit': tl, 'mean_depth': st.mean(depths), 'min_depth': min(depths), 'max_depth': max(depths),
             'mean_ms': 1000 * st.mean(secs), 'max_ms': 1000 * max(secs)}
        print(d, flush=True); out['budget'].append(d)
    json.dump(out, open('bench_results.json', 'w'), indent=1)
