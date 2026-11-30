"""Short match: enhanced search (0.1 s per move) vs the original combined search (depth 3), colours alternate."""
import sys, json, tournament as tm, enhanced_search as es

def pol_enhanced(g, rng, stats):
    r = es.choose(g.boardState(), g.pTurn, time_limit=0.1)
    stats['nodes'] += r.nodes
    seq = r.move
    if seq is None: return
    if seq[0] == 'step':
        _, x, y, nx, ny = seq; g.Action(x, y); g.Action(nx, ny)
    else:
        (x, y), hops = seq[1], seq[3]; g.Action(x, y)
        for (mx, my) in hops: g.Action(mx, my)

tm.POLICIES['enhanced'] = pol_enhanced
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    res = tm.match('enhanced', 'combined', n, 5000)
    s = tm.summarize(res, 'enhanced', 'combined')
    print(s, 'errors', sum(r['errors'] for r in res))
    json.dump({'summary': s, 'games': res}, open('match_results.json', 'w'))
