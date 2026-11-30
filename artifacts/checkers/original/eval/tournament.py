import random, sys, time, json, multiprocessing as mp
import harness as h, inference_engine as ie, search as sr

DEPTH = 3
MAX_TURNS = 150
OPENING_PLIES = 4

def key(g):
    return (tuple(map(tuple, g.boardState())) if False else str(g.boardState()), g.pTurn, tuple(g.selectedTileAt), g.pieceCaptured, g.state)

def pol_random(g, rng, stats):
    mv = [tuple(m) for m in g.movesAvailable()]
    if g.pieceCaptured and g.selectedTileAt:
        mv = [m for m in mv if [m[0], m[1]] == g.selectedTileAt]
    if not mv: return
    x, y, X, Y = rng.choice(mv)
    if g.selectedTileAt == []: g.Action(x, y)
    g.Action(X, Y)

def pol_m2(g, rng, stats):
    """Milestone 2 behaviour: the game's own CompTurn() (minimax depth 3 over simulatedMoves)."""
    g.compIsColour = g.pTurn
    g.CompTurn()

def pol_combined(g, rng, stats):
    colour = g.pTurn
    cnt = sr.Counter()
    seq, score, _ = sr.comb_choose(g, colour, DEPTH, cnt)
    stats['nodes'] += cnt.nodes
    if seq is None: return
    if seq[0] == 'step':
        _, x, y, nx, ny = seq
        g.Action(x, y); g.Action(nx, ny)
    else:
        (x, y), hops = seq[1], seq[3]
        g.Action(x, y)
        for (mx, my) in hops:
            g.Action(mx, my)

POLICIES = {'random': pol_random, 'm2': pol_m2, 'combined': pol_combined}

def play(white, black, seed):
    rng = random.Random(seed)
    del h.MESSAGES[:]
    g = h.standard_game(turn='White', comp='White')
    stats = {'white': {'calls': 0, 'time': 0.0, 'nodes': 0}, 'black': {'calls': 0, 'time': 0.0, 'nodes': 0}}
    names = {'White': white, 'Black': black}
    turns, stall, same, last = 0, False, 0, None
    while g.state == 'Play' and turns < MAX_TURNS:
        side = g.pTurn
        pol = pol_random if turns < OPENING_PLIES else POLICIES[names[side]]
        before = key(g)
        t = time.time()
        pol(g, rng, stats['white' if side == 'White' else 'black'])
        dt = time.time() - t
        if turns >= OPENING_PLIES:
            s = stats['white' if side == 'White' else 'black']; s['calls'] += 1; s['time'] += dt
        after = key(g)
        if after == before:
            same += 1
            if same >= 3: stall = True; break
        else:
            same = 0
        if g.pTurn != side: turns += 1
    winner = None
    for title, msg in reversed(h.MESSAGES):
        if title == 'Winner': winner = msg.split()[0]; break
        if title == 'Defeat': winner = msg.split('!')[1].split()[0]; break
    errors = sum(1 for t, m in h.MESSAGES if t == 'Error')
    result = 'Stall' if stall else (winner if winner else 'Draw')
    return {'white': white, 'black': black, 'seed': seed, 'result': result, 'turns': turns,
            'errors': errors, 'stats': stats}

def _job(a): return play(*a)

def match(a, b, n, base_seed):
    jobs = []
    for i in range(n):
        if i % 2 == 0: jobs.append((a, b, base_seed + i))
        else: jobs.append((b, a, base_seed + i))
    with mp.Pool(min(mp.cpu_count(), 8)) as pool:
        return pool.map(_job, jobs)

def summarize(res, a, b):
    out = {a: 0, b: 0, 'Draw': 0, 'Stall': 0}
    stall_by = {a: 0, b: 0}
    for r in res:
        if r['result'] == 'Draw': out['Draw'] += 1
        elif r['result'] == 'Stall':
            out['Stall'] += 1
        else:
            who = r['white'] if r['result'] == 'White' else r['black']
            out[who] += 1
    return out

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    allres = {}
    for a, b in [('m2', 'random'), ('combined', 'random'), ('combined', 'm2')]:
        t = time.time()
        res = match(a, b, n, 1000)
        allres[a + ' vs ' + b] = res
        print(a, 'vs', b, summarize(res, a, b), 'errors', sum(r['errors'] for r in res), round(time.time() - t, 1), 's', flush=True)
    json.dump(allres, open('tournament_results.json', 'w'))
