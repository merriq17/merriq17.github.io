import random, time, json, collections
import harness as h, inference_engine as ie, search as sr, crosscheck as cc, tournament as tn

OUT = {}

def midgame(seed, plies):
    rng = random.Random(seed)
    g = h.standard_game(turn='White', comp='White')
    del h.MESSAGES[:]
    n = 0
    while n < plies and g.state == 'Play':
        side = g.pTurn
        tn.pol_random(g, rng, None)
        if g.pTurn != side: n += 1
    return g

def mv(m): return '%s-%s' % (h.sq(m[0], m[1]), h.sq(m[2], m[3]))
def seqs(s):
    if s[0] == 'step': return '%s-%s' % (h.sq(s[1], s[2]), h.sq(s[3], s[4]))
    path = [h.sq(*s[1])] + [h.sq(*l) for l in s[2]]
    return 'x'.join(path)

# ---------------- Run 1: heuristic function + weighted material ----------------
def run1():
    L = []
    L.append('RUN 1  Heuristic evaluation (evaluateBoard / pieceScore from Checkers_v24.py)')
    L.append('')
    t = h.make_game({(0, 0): ('White', 'Pawn'), (2, 2): ('White', 'King'), (5, 5): ('Black', 'King')}, 'White', 'White')
    L.append('Test position (the Milestone 2 weighted-scoring test): White = 1 pawn + 1 king, Black = 1 king')
    L.append(h.show(t)); L.append('')
    L.append('pieceScore(White) = %d      pieceScore(Black) = %d' % (t.pieceScore('White'), t.pieceScore('Black')))
    L.append('evaluateBoard(board, White) = %+d   evaluateBoard(board, Black) = %+d' % (t.evaluateBoard(t.boardState(), 'White'), t.evaluateBoard(t.boardState(), 'Black')))
    L.append('hasMorePieces() for White to move: %s   (raw piece count is 2 vs 1, weighted is 3 vs 2)' % t.hasMorePieces())
    L.append('')
    t2 = h.make_game({(0, 0): ('White', 'Pawn'), (2, 0): ('White', 'Pawn'), (4, 0): ('White', 'Pawn'),
                      (5, 5): ('Black', 'King'), (7, 7): ('Black', 'King')}, 'White', 'White')
    L.append('Why weighting matters: 3 white pawns vs 2 black kings')
    L.append('raw piece count : White 3 > Black 2   -> unweighted rule says White is ahead')
    L.append('weighted score  : White %d vs Black %d -> weighted rule says White is %s' % (t2.pieceScore('White'), t2.pieceScore('Black'), 'NOT ahead' if t2.pieceScore('White') <= t2.pieceScore('Black') else 'ahead'))
    L.append('evaluateBoard(board, White) = %+d' % t2.evaluateBoard(t2.boardState(), 'White'))
    return '\n'.join(L)

# ---------------- Run 2: minimax decision and depth sweep ----------------
def run2():
    g = midgame(11, 14)
    g.pTurn = 'Black'; g.compIsColour = 'Black'
    L = ['RUN 2  Weighted-material minimax (Milestone 2 method) on a mid-game position', '']
    L.append(h.show(g)); L.append(h.LEGEND); L.append('Black (computer) to move.'); L.append('')
    b = g.boardState()
    L.append('Heuristic score of this position for Black: %+d' % g.evaluateBoard(b, 'Black'))
    cnt = sr.Counter()
    best, bs, scored = sr.m2_choose(g, 'Black', 3, cnt)
    L.append(''); L.append('Candidate moves scored by minimax at depth 3 (positive favours Black):')
    for m, s in scored: L.append('   %-8s  score %+d%s' % (mv(m), s, '   <- chosen' if m == best else ''))
    L.append(''); L.append('Depth sweep from the same position:')
    L.append('   depth   chosen   score   nodes searched   time (ms)')
    for d in (1, 2, 3, 4, 5):
        c = sr.Counter(); t = time.time()
        bm, s, _ = sr.m2_choose(g, 'Black', d, c)
        L.append('   %5d   %-7s  %+5d   %14d   %9.1f' % (d, mv(bm), s, c.nodes, (time.time() - t) * 1000))
    return '\n'.join(L)

# ---------------- Run 3: alpha-beta ----------------
def run3():
    L = ['RUN 3  Plain minimax vs alpha-beta pruning (same evaluateBoard, same positions)', '']
    L.append('   position  depth  plain move (nodes)   alpha-beta move (nodes)   same?  fewer nodes')
    tp = tb = 0; same = tot = 0
    for seed, plies, colour in [(11, 14, 'Black'), (21, 10, 'White'), (33, 16, 'Black'), (45, 12, 'White'), (57, 20, 'Black')]:
        g = midgame(seed, plies)
        if g.state != 'Play': continue
        g.pTurn = colour; g.compIsColour = colour
        for d in (3, 4, 5):
            c1, c2 = sr.Counter(), sr.Counter()
            m1, s1, _ = sr.m2_choose(g, colour, d, c1)
            m2, s2, _ = sr.m2_choose(g, colour, d, c2, prune=True)
            tot += 1; same += (m1 == m2); tp += c1.nodes; tb += c2.nodes
            L.append('   seed %-4d  %5d  %-6s (%6d)        %-6s (%6d)           %-4s   %5.1f%%' % (seed, d, mv(m1), c1.nodes, mv(m2), c2.nodes, 'yes' if m1 == m2 else 'NO', 100.0 * (1 - c2.nodes / float(c1.nodes))))
    L.append(''); L.append('Chose the same move in %d of %d searches; total nodes %d (plain) vs %d (alpha-beta), %.1f%% fewer.' % (same, tot, tp, tb, 100.0 * (1 - tb / float(tp))))
    # same test for the combined (forward-chaining) method
    cs = ct = cp = ca = 0
    for seed, plies, colour in [(11, 14, 'Black'), (21, 10, 'White'), (33, 16, 'Black'), (45, 12, 'White'), (57, 20, 'Black')]:
        g = midgame(seed, plies)
        if g.state != 'Play': continue
        g.pTurn = colour; g.compIsColour = colour
        for d in (3, 4):
            c1, c2 = sr.Counter(), sr.Counter()
            s1, _, _ = sr.comb_choose(g, colour, d, c1)
            s2, _ = sr.comb_choose_ab(g, colour, d, c2)
            ct += 1; cs += (s1 == s2); cp += c1.nodes; ca += c2.nodes
    L.append('Combined (forward-chaining) method, depths 3 and 4: same turn chosen in %d of %d searches; nodes %d vs %d (%.1f%% fewer).' % (cs, ct, cp, ca, 100.0 * (1 - ca / float(cp))))
    return '\n'.join(L)

# ---------------- Run 4: inference system on a forced-capture position ----------------
def run4():
    g = h.make_game({(2, 2): ('White', 'Pawn'), (3, 3): ('Black', 'Pawn'), (5, 5): ('Black', 'Pawn'),
                     (0, 2): ('White', 'Pawn'), (6, 0): ('White', 'Pawn'), (7, 7): ('Black', 'Pawn')}, 'White', 'White')
    e = ie.Engine(g.boardState(), 'White')
    L = ['RUN 4  Forward-chaining inference system on a forced-capture position', '']
    L.append(h.show(g)); L.append(h.LEGEND); L.append('White to move.'); L.append('')
    facts = sorted(e.facts)
    occ = [f for f in facts if f[0] == 'occupied']
    L.append('Knowledge base: %d facts (%d occupied, %d empty, 1 turn). Occupied-square facts:' % (len(facts), len(occ), len([f for f in facts if f[0] == 'empty'])))
    for f in occ: L.append('   occupied(%s, %s, %s, %s)' % (h.sq(f[1], f[2]), f[1:3][0] if False else '', f[3], f[4]) if False else '   occupied(%s, %s, %s)' % (h.sq(f[1], f[2]), f[3], f[4]))
    L.append('   turn(White)')
    e.run()
    L.append(''); L.append('Facts derived, in the order the rules fired:')
    for rule, f in e.log:
        if f[0] == 'step': d = 'step(%s -> %s)' % (h.sq(f[1], f[2]), h.sq(f[3], f[4]))
        elif f[0] == 'jump': d = 'jump(%s over %s to %s)' % (h.sq(f[1], f[2]), h.sq(f[3], f[4]), h.sq(f[5], f[6]))
        elif f[0] == 'legal': d = 'legal(%s -> %s)' % (h.sq(f[1], f[2]), h.sq(f[3], f[4]))
        elif f[0] == 'sequence': d = 'sequence(%s)' % seqs(('jump',) + f[1])
        else: d = f[0] + '()'
        L.append('   %-18s %s' % (rule, d))
    L.append(''); L.append('Rule firing counts: ' + ', '.join('%s=%d' % kv for kv in sorted(e.fired.items())))
    L.append(''); L.append('Complete legal turns derived:')
    for s in e.legal_sequences(): L.append('   ' + seqs(s) + ('   (double jump)' if s[0] == 'jump' and len(s[2]) > 1 else ''))
    L.append(''); L.append("Game's own movesAvailable(): " + ', '.join(sorted(mv(m) for m in g.movesAvailable())))
    L.append('Inference first steps       : ' + ', '.join(sorted(mv(m) for m in e.legal_first_steps())))
    L.append('Quiet moves such as A3-B4 and G1-F2/H2 are correctly absent: R3 (forced capture) removed them.')
    return '\n'.join(L)

# ---------------- Run 5: cross-check on random positions ----------------
def run5():
    stats, ex = cc.run(3000, 450)
    L = ['RUN 5  Agreement with the game\'s own rules on 3,000 random positions (both colours to move)', '']
    L.append('   positions checked (position x side to move)         %d' % stats['positions checked'])
    L.append('   forward-chaining legal moves == movesAvailable()    %d' % stats['engine == game rules'])
    L.append('   simulatedMoves() (minimax generator) == game rules  %d' % stats['simulatedMoves == game rules'])
    L.append('   disagreements found                                 %d' % (stats['engine != game rules'] + stats['simulatedMoves != game rules']))
    # multi-jump frequency
    rng = random.Random(450); multi = single = total = 0; misjudged = 0
    for _ in range(3000):
        pcs = cc.random_position(rng)
        for colour in ('White', 'Black'):
            g = h.make_game(pcs, turn=colour, comp=colour)
            b = g.boardState()
            sq_ = ie.legal_sequences(b, colour)
            jumps = [s for s in sq_ if s[0] == 'jump']
            if not jumps: continue
            total += 1
            if any(len(s[2]) > 1 for s in jumps): multi += 1
            for s in jumps:
                fs = ie.first_step(s)
                if len(s[2]) > 1 and g.applySimMove(b, list(fs)) != ie.apply_sequence(b, s):
                    misjudged += 1; break
    L.append(''); L.append('Positions where the side to move must capture: %d' % total)
    L.append('   ...of which a multi-jump (2+ captures in one turn) is available: %d (%.1f%%)' % (multi, 100.0 * multi / total))
    L.append('   ...of which the minimax simulation (applySimMove) stops after one jump,')
    L.append('      so the board it scores differs from the board the game produces: %d' % misjudged)
    return '\n'.join(L), stats

# ---------------- Run 6: the stall ----------------
def run6():
    L = ['RUN 6  What the Milestone 2 computer does in the middle of a multi-jump', '']
    for seed in range(1000, 1040):
        white, black = ('m2', 'random') if (seed - 1000) % 2 == 0 else ('random', 'm2')
        rng = random.Random(seed); del h.MESSAGES[:]
        g = h.standard_game('White', 'White'); names = {'White': white, 'Black': black}
        turns = 0; same = 0
        while g.state == 'Play' and turns < 150:
            side = g.pTurn
            pol = tn.pol_random if turns < tn.OPENING_PLIES else tn.POLICIES[names[side]]
            before = tn.key(g)
            snap = (g.boardState(), side, list(g.selectedTileAt), g.pieceCaptured)
            nmsg = len(h.MESSAGES)
            pol(g, rng, {'nodes': 0})
            if tn.key(g) == before:
                same += 1
                if same >= 1 and names[side] == 'm2':
                    board, sd, sel, pc = snap
                    L.append('Found in game seed %d (Milestone 2 computer playing %s).' % (seed, sd)); L.append('')
                    gg = h.make_game({}, sd, sd)
                    for x in range(8):
                        for y in range(8):
                            p = board[x][y]
                            if p: gg.tiles[x][y] = h.Tile(gg.win, x, y, True, p[:5], 'King' if p.endswith('K') else 'Pawn')
                    L.append(h.show(gg)); L.append(h.LEGEND)
                    L.append('%s has just made the first jump of a multi-jump with the piece on %s.' % (sd, h.sq(*sel)))
                    L.append('The game now requires that same piece to keep jumping (selectedTileAt=%s, pieceCaptured=%s).' % (h.sq(*sel), pc)); L.append('')
                    gg.selectedTileAt, gg.pieceCaptured = sel, pc
                    bm = gg.getBestMove(3)
                    L.append('getBestMove(3) searches every piece and returns: %s' % mv(bm))
                    L.append('That move starts on %s, not %s.%s' % (h.sq(bm[0], bm[1]), h.sq(*sel), '  (It captures the piece on %s.)' % h.sq(bm[2], bm[3]) if board[bm[2]][bm[3]] else ''))
                    gg.compIsColour = sd; del h.MESSAGES[:]
                    st0 = tn.key(gg)
                    for k in range(3): gg.CompTurn()
                    L.append('CompTurn() called 3 times: board changed = %s, game messages = %s' % (tn.key(gg) != st0, [m for t_, m in h.MESSAGES][:1]))
                    L.append('Result: the game rejects the move every time and the computer asks for it again. The program stops responding.')
                    L.append(''); L.append('With the combined method, rule R6 builds the whole jump chain as ONE turn, so the')
                    L.append('program is never asked to choose a move in the middle of a jump.')
                    return '\n'.join(L), seed
            elif g.pTurn != side: turns += 1
    return 'no stall found', None

if __name__ == '__main__':
    r1, r2, r3, r4 = run1(), run2(), run3(), run4()
    r5, stats = run5()
    r6, seed = run6()
    for i, t in enumerate([r1, r2, r3, r4, r5, r6], 1):
        open('run%d.txt' % i, 'w').write(t + '\n')
        print(t); print('\n' + '=' * 90 + '\n')

# ---------------- Run 7: input -> output example ----------------
def run7():
    import pickle
    n, nseq, pcs, colour, m, ms, s, ss = pickle.load(open('found.pkl', 'rb'))[0]
    g = h.make_game(pcs, turn=colour, comp=colour)
    b = g.boardState()
    L = ['RUN 7  Worked example: one position through both pipelines', '']
    L.append(h.show(g)); L.append(h.LEGEND); L.append('%s (computer) to move.' % colour); L.append('')
    L.append('INPUT   board from boardState(): %d pieces; heuristic score for %s: %+d' % (len(pcs), colour, g.evaluateBoard(b, colour)))
    L.append('')
    L.append('PIPELINE A  Milestone 2 (simulatedMoves -> minimax depth 3 -> getBestMove)')
    c = sr.Counter(); bm, bs, scored = sr.m2_choose(g, colour, 3, c)
    for mm, sc in scored:
        nb = g.applySimMove(b, mm)
        L.append('   %-8s search score %+d   (board after move scores %+d for %s)' % (mv(mm), sc, g.evaluateBoard(nb, colour), colour))
    L.append('   OUTPUT: %s  (nodes searched: %d)' % (mv(bm), c.nodes))
    L.append(''); L.append('PIPELINE B  Combined (forward chaining -> legal turns -> same minimax depth 3)')
    e = ie.Engine(b, colour).run()
    L.append('   rules fired: ' + ', '.join('%s=%d' % kv for kv in sorted(e.fired.items())))
    c2 = sr.Counter(); bseq, bsc, scored2 = sr.comb_choose(g, colour, 3, c2)
    for ss_, sc in scored2:
        nb = ie.apply_sequence(b, ss_)
        L.append('   %-12s search score %+d   (board after turn scores %+d for %s)' % (seqs(ss_), sc, g.evaluateBoard(nb, colour), colour))
    L.append('   OUTPUT: %s  (nodes searched: %d)' % (seqs(bseq), c2.nodes))
    L.append('')
    L.append('Difference: pipeline A scores a capture as a single jump and ends the turn;')
    L.append('pipeline B knows the same piece must keep jumping, so it sees the full chain')
    L.append('(two captures) and plays it.')
    return '\n'.join(L)

def run8():
    import collections
    R = json.load(open('all_results.json'))
    L = ['RUN 8  Complete games played through the game\'s own rule code (Action, movesAvailable)', '']
    L.append('Setup: standard start, 4 random opening plies, colours alternated, 40 games per match,')
    L.append('150-turn limit (a game that reaches it is scored a draw), depth 3 for both search methods.')
    L.append('')
    L.append('   %-38s A wins  B wins  draws  hung  avg turns' % 'match')
    names = {'m2': 'M2 heuristic', 'combined': 'Combined', 'random': 'Random legal'}
    for key_, res in R.items():
        a, b = key_.split(' vs ')
        wa = sum(1 for r in res if (r['white'] == a and r['result'] == 'White') or (r['black'] == a and r['result'] == 'Black'))
        wb = sum(1 for r in res if (r['white'] == b and r['result'] == 'White') or (r['black'] == b and r['result'] == 'Black'))
        dr = sum(1 for r in res if r['result'] == 'Draw'); hu = sum(1 for r in res if r['result'] == 'Stall')
        L.append('   %-38s %6d  %6d  %5d  %4d  %9.1f' % (names[a] + ' (A) v ' + names[b] + ' (B)', wa, wb, dr, hu, sum(r['turns'] for r in res) / float(len(res))))
    L.append('')
    tm = collections.defaultdict(lambda: [0, 0.0])
    for res in R.values():
        for r in res:
            for col in ('white', 'black'):
                pol = r[col]; tm[pol][0] += r['stats'][col]['calls']; tm[pol][1] += r['stats'][col]['time']
    L.append('Average decision time per call (pure Python, unoptimised):')
    for p in ('random', 'm2', 'combined'):
        L.append('   %-14s %6.1f ms   (%d calls)' % (names[p], 1000 * tm[p][1] / tm[p][0], tm[p][0]))
    L.append('')
    L.append('"hung" = the game stopped responding: the computer kept asking for a move the game rejects.')
    return '\n'.join(L)

if __name__ == '__main__':
    t = run7(); open('run7.txt', 'w').write(t + '\n'); print(t)
    t = run8(); open('run8.txt', 'w').write(t + '\n'); print(t)
