"""Plays the three 40-game matches and saves all_results.json (about 4 minutes)."""
import json, time, tournament as t
out = {}
for a, b in [('m2', 'random'), ('combined', 'random'), ('combined', 'm2')]:
    t0 = time.time()
    res = t.match(a, b, 40, 1000)
    out[a + ' vs ' + b] = res
    print(a, 'vs', b, t.summarize(res, a, b), round(time.time() - t0), 's', flush=True)
json.dump(out, open('all_results.json', 'w'))
