import unittest, time, itertools
import harness as h, inference_engine as ie, enhanced_search as es, positions

CORPUS = positions.corpus(14, seed=11)

def empty():
    return [[None] * 8 for _ in range(8)]

def put(board, spec):
    for (x, y), p in spec.items():
        board[x][y] = p
    return board

def ref_negamax(board, colour, depth):
    """Plain minimax with no pruning, no table, no ordering: the definition of the right answer."""
    seqs = ie.legal_sequences(board, colour)
    if not seqs:
        return -es.WIN
    if depth == 0:
        return es.evaluate(board, colour)
    o = ie.other(colour)
    return max(-ref_negamax(ie.apply_sequence(board, s), o, depth - 1) for s in seqs)

def ref_alphabeta(board, colour, depth, a=-10**6, b=10**6):
    seqs = ie.legal_sequences(board, colour)
    if not seqs:
        return -es.WIN
    if depth == 0:
        return es.evaluate(board, colour)
    best = -10**6
    for s in seqs:
        best = max(best, -ref_alphabeta(ie.apply_sequence(board, s), ie.other(colour), depth - 1, -b, -a))
        a = max(a, best)
        if a >= b:
            break
    return best

CONFIGS = list(itertools.product([False, True], repeat=3))   # order, tt, cache

class Evaluation(unittest.TestCase):
    def test_matches_game_evaluate(self):
        g = h.standard_game()
        for b, c in CORPUS:
            for col in ('White', 'Black'):
                self.assertEqual(es.evaluate(b, col), g.evaluateBoard(b, col))

class Correctness(unittest.TestCase):
    def test_value_equals_plain_minimax_every_config(self):
        for depth in (1, 2, 3, 4):
            for b, c in CORPUS[:8]:
                want = ref_negamax(b, c, depth)
                for o, t, k in CONFIGS:
                    r = es.Searcher(o, t, k).choose(b, c, depth=depth)
                    self.assertEqual(r.score, want, (depth, o, t, k))

    def test_depth_five_agrees_with_alphabeta(self):
        for b, c in CORPUS[:4]:
            want = ref_alphabeta(b, c, 5)
            r = es.Searcher().choose(b, c, depth=5)
            self.assertEqual(r.score, want)
            self.assertEqual(r.depth, 5)

    def test_reused_table_never_changes_values(self):
        s = es.Searcher()                      # one table shared across positions and depths
        for depth in (1, 2, 3, 4, 4):    # entries from a deeper search legitimately answer a shallower one, so only ascend
            for b, c in CORPUS[:6]:
                self.assertEqual(s.choose(b, c, depth=depth).score, ref_negamax(b, c, depth))

    def test_tiny_table_still_correct(self):
        s = es.Searcher(tt_limit=5)
        for b, c in CORPUS[:6]:
            self.assertEqual(s.choose(b, c, depth=4).score, ref_negamax(b, c, 4))
            self.assertLessEqual(len(s.tt), 5)

    def test_same_board_other_side_not_confused(self):
        s = es.Searcher()                       # one searcher, so cache and table are shared by both sides
        for b, _ in CORPUS[:10]:
            for side in ('White', 'Black', 'White'):
                self.assertEqual(s.choose(b, side, depth=3).score, ref_negamax(b, side, 3), side)

    def test_window_contract_with_shared_table(self):
        """Fail-soft alpha-beta contract: inside the window the value is exact, outside it is a true bound.
        Many different windows on one shared table is what exposes wrong bound flags."""
        import random
        rng = random.Random(5)
        for depth in (3, 4):
            s = es.Searcher()
            for b, c in CORPUS[:8]:
                truth = ref_negamax(b, c, depth)
                for _ in range(12):
                    a = rng.randint(-6, 5); w = rng.randint(1, 4)
                    r = s.negamax(b, c, depth, a, a + w)
                    if a < r < a + w:
                        self.assertEqual(r, truth, (depth, a, a + w))
                    elif r <= a:
                        self.assertLessEqual(truth, r, (depth, a, a + w))
                    else:
                        self.assertGreaterEqual(truth, r, (depth, a, a + w))

    def test_deterministic(self):
        b, c = CORPUS[3]
        self.assertEqual(es.choose(b, c, depth=4).move, es.choose(b, c, depth=4).move)

class Moves(unittest.TestCase):
    def test_move_is_legal(self):
        for b, c in CORPUS:
            r = es.choose(b, c, depth=3)
            self.assertIn(r.move, ie.legal_sequences(b, c))

    def test_forced_capture_taken(self):
        b = put(empty(), {(2, 2): 'WhiteP', (3, 3): 'BlackP', (0, 0): 'WhiteP', (6, 6): 'BlackP'})
        r = es.choose(b, 'White', depth=3)
        self.assertEqual(r.move[0], 'jump')

    def test_prefers_double_jump(self):
        b = put(empty(), {(0, 0): 'WhiteP', (1, 1): 'BlackP', (3, 3): 'BlackP', (6, 0): 'WhiteP', (7, 7): 'BlackP'})
        seqs = ie.legal_sequences(b, 'White')
        r = es.choose(b, 'White', depth=2)
        self.assertEqual(len(r.move[3]), 2)
        self.assertIn(r.move, seqs)

    def test_finds_forced_win(self):
        b = put(empty(), {(2, 2): 'WhiteP', (3, 3): 'BlackP'})
        r = es.choose(b, 'White', depth=4)
        self.assertEqual(r.score, es.WIN)
        self.assertEqual(r.move[0], 'jump')

    def test_wins_by_capturing_last_piece(self):
        b = put(empty(), {(3, 3): 'BlackP', (2, 2): 'WhiteP'})   # Black jumps the last white piece
        r = es.choose(b, 'Black', depth=3)
        self.assertEqual(r.score, es.WIN)
        w = put(empty(), {(3, 3): 'BlackP', (2, 2): 'WhiteP'})
        self.assertEqual(es.choose(w, 'White', depth=3).score, es.WIN)   # White moves first and captures

    def test_no_moves_returns_none(self):
        b = put(empty(), {(0, 0): 'BlackP'})
        r = es.choose(b, 'White', depth=3)
        self.assertIsNone(r.move)

class Ordering(unittest.TestCase):
    def test_longer_capture_chains_come_first(self):
        b = put(empty(), {(0, 2): 'WhiteP', (1, 3): 'BlackP', (4, 0): 'WhiteP', (3, 1): 'BlackP', (6, 6): 'BlackP'})
        engine_order = ie.legal_sequences(b, 'White')
        lens = [len(m[3]) for m in engine_order]
        self.assertNotEqual(lens, sorted(lens, reverse=True), 'premise: engine order differs from chain order')
        got = [len(m[3]) for m in es.Searcher().moves(b, 'White', es.board_key(b))]
        self.assertEqual(got, sorted(got, reverse=True))
        self.assertEqual(len(got), len(engine_order))

    def test_ordering_off_keeps_engine_order(self):
        b = put(empty(), {(0, 2): 'WhiteP', (1, 3): 'BlackP', (4, 0): 'WhiteP', (3, 1): 'BlackP', (6, 6): 'BlackP'})
        got = es.Searcher(use_order=False).moves(b, 'White', es.board_key(b))
        self.assertEqual(got, ie.legal_sequences(b, 'White'))

class Efficiency(unittest.TestCase):
    def total(self, o, t, k, depth=5, n=6):
        nodes = calls = 0
        for b, c in CORPUS[:n]:
            r = es.Searcher(o, t, k).choose(b, c, depth=depth)
            nodes += r.nodes; calls += r.engine_calls
        return nodes, calls

    def test_ordering_reduces_nodes(self):
        plain, _ = self.total(False, False, False)
        ordered, _ = self.total(True, False, False)
        self.assertLess(ordered, plain * 0.95)

    def test_table_reduces_nodes_and_hits(self):
        ordered, _ = self.total(True, False, False)
        tt, _ = self.total(True, True, False)
        self.assertLess(tt, ordered)
        s = es.Searcher()
        self.assertGreater(sum(s.choose(b, c, depth=5).tt_hits for b, c in CORPUS[:4]), 0)

    def test_cache_cuts_engine_calls(self):
        _, a = self.total(True, True, False)
        _, b = self.total(True, True, True)
        self.assertLess(b, a)

class Budget(unittest.TestCase):
    def test_time_limit_respected_and_move_returned(self):
        for b, c in CORPUS[:5]:
            t = time.perf_counter()
            r = es.choose(b, c, time_limit=0.08)
            el = time.perf_counter() - t
            self.assertLess(el, 0.5)
            self.assertIsNotNone(r.move)
            self.assertIn(r.move, ie.legal_sequences(b, c))

    def test_tiny_budget_still_returns_move(self):
        b, c = CORPUS[0]
        r = es.choose(b, c, node_limit=1)
        self.assertIsNotNone(r.move)
        self.assertTrue(r.timed_out)
        self.assertEqual(r.depth, 0)

    def test_more_time_reaches_deeper(self):
        b, c = CORPUS[2]
        a = es.choose(b, c, time_limit=0.02)
        z = es.choose(b, c, time_limit=1.0)
        self.assertGreaterEqual(z.depth, a.depth)
        self.assertGreater(z.depth, 3)

    def test_iterative_deepening_depths_consecutive(self):
        b, c = CORPUS[1]
        r = es.choose(b, c, depth=4)
        self.assertEqual([d for d, *_ in r.per_depth], [1, 2, 3, 4])
        self.assertFalse(r.timed_out)

    def test_node_limit_bounds_work(self):
        b, c = CORPUS[4]
        r = es.choose(b, c, node_limit=300)
        self.assertLessEqual(r.nodes, 301)

if __name__ == '__main__':
    unittest.main()
