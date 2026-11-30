"""
Enhanced search for the checkers AI (CS 499 enhancement).

Improvements over the original depth-limited minimax / alpha-beta in search.py:
  1. Move ordering      : captures (longest chain first), then best material after the move, then the table's best move.
  2. Transposition table: hash map keyed on (board, side to move) storing value, depth, bound type
                          (EXACT / LOWER / UPPER) and best move.
  3. Move cache         : the forward-chaining engine is run once per position, not once per visit.
  4. Iterative deepening: depth 1, 2, 3, ... until a time or node budget runs out; the best move from the
                          last completed depth is always returned, so a move is available at any time.

The evaluation function is the same weighted material count the original uses (pawn 1, king 2), and a
side with no legal turn loses (-10000), so at a fixed depth the root value equals the original's.
Negamax form: every value is from the point of view of the side to move.
"""
import time
import inference_engine as ie

EXACT, LOWER, UPPER = 0, 1, 2
WIN = 10000
INF = 10 ** 6

def evaluate(board, colour):
    """Same weights as Checkers_v24.evaluateBoard: own pawn +1, own king +2, opponent's -1 / -2."""
    score = 0
    for row in board:
        for p in row:
            if p is None:
                continue
            v = 2 if p.endswith('K') else 1
            score += v if p.startswith(colour) else -v
    return score

def board_key(board):
    return tuple(tuple(row) for row in board)

class TimeUp(Exception):
    pass

class Result:
    def __init__(self):
        self.move = None
        self.score = None
        self.depth = 0            # deepest fully completed iteration
        self.nodes = 0
        self.engine_calls = 0
        self.tt_hits = 0
        self.cutoffs = 0
        self.seconds = 0.0
        self.timed_out = False
        self.per_depth = []       # (depth, nodes, seconds, score)

def move_order_key(seq, board, colour):
    """Smaller sorts first: longer capture chains, then moves whose resulting material is best for the
    mover (this ranks promotions high), then the rest in engine order (sort is stable)."""
    gain = evaluate(ie.apply_sequence(board, seq), colour)
    if seq[0] == 'jump':
        return (0, -len(seq[3]), -gain)
    return (1, 0, -gain)

class Searcher:
    def __init__(self, use_order=True, use_tt=True, use_cache=True, tt_limit=1_000_000):
        self.use_order, self.use_tt, self.use_cache = use_order, use_tt, use_cache
        self.tt_limit = tt_limit
        self.tt = {}
        self.cache = {}
        self.killers = {}          # remaining depth -> up to two moves that caused a cutoff
        self.reset_counters()
        self.deadline = None
        self.node_limit = None

    def reset_counters(self):
        self.nodes = self.engine_calls = self.tt_hits = self.cutoffs = 0

    # ---- move generation ------------------------------------------------------------------
    def moves(self, board, colour, key):
        ck = (key, colour)
        if self.use_cache and ck in self.cache:
            return self.cache[ck]
        self.engine_calls += 1
        seqs = ie.legal_sequences(board, colour)
        if self.use_order:
            seqs = sorted(seqs, key=lambda m: move_order_key(m, board, colour))     # stable: equal keys keep engine order
        if self.use_cache:
            self.cache[ck] = seqs
        return seqs

    def _check_budget(self):
        if self.node_limit is not None and self.nodes >= self.node_limit:
            raise TimeUp()
        if self.deadline is not None and (self.nodes & 63) == 0 and time.perf_counter() >= self.deadline:
            raise TimeUp()

    # ---- negamax alpha-beta with transposition table ----------------------------------------
    def negamax(self, board, colour, depth, alpha, beta):
        self.nodes += 1
        self._check_budget()
        key = board_key(board)
        alpha0 = alpha
        tt_move = None
        if self.use_tt:
            e = self.tt.get((key, colour))
            if e is not None:
                v, d, flag, mv = e
                tt_move = mv
                if d >= depth:
                    self.tt_hits += 1
                    if flag == EXACT:
                        return v
                    if flag == LOWER:
                        alpha = max(alpha, v)
                    else:
                        beta = min(beta, v)
                    if alpha >= beta:
                        return v
        seqs = self.moves(board, colour, key)
        if not seqs:
            return -WIN
        if depth == 0:
            return evaluate(board, colour)
        if self.use_order and tt_move is not None and tt_move in seqs and seqs[0] != tt_move:
            seqs = [tt_move] + [s for s in seqs if s != tt_move]
        if self.use_order:
            ks = self.killers.get(depth)
            if ks:
                front = [m for m in ks if m in seqs and m != seqs[0]]
                if front:
                    seqs = front + [m for m in seqs if m not in front]
        other = ie.other(colour)
        best, best_move = -INF, None
        for s in seqs:
            v = -self.negamax(ie.apply_sequence(board, s), other, depth - 1, -beta, -alpha)
            if v > best:
                best, best_move = v, s
            if best > alpha:
                alpha = best
            if alpha >= beta:
                self.cutoffs += 1
                if self.use_order and s[0] == 'step':       # captures are already tried first
                    ks = self.killers.setdefault(depth, [])
                    if s not in ks:
                        ks.insert(0, s)
                        del ks[2:]
                break
        if self.use_tt:
            flag = UPPER if best <= alpha0 else (LOWER if best >= beta else EXACT)
            old = self.tt.get((key, colour))
            if old is None or old[1] <= depth:
                if len(self.tt) >= self.tt_limit:
                    self.tt.clear()
                self.tt[(key, colour)] = (best, depth, flag, best_move)
        return best

    def root(self, board, colour, depth, order):
        """Search every root move; returns (best_move, best_score, scored_list)."""
        key = board_key(board)
        other = ie.other(colour)
        alpha, best, best_move, scored = -INF, -INF, None, []
        for s in order:
            v = -self.negamax(ie.apply_sequence(board, s), other, depth - 1, -INF, -alpha)
            scored.append((s, v))
            if v > best:
                best, best_move = v, s
            if best > alpha:
                alpha = best
        return best_move, best, scored

    # ---- public entry point -------------------------------------------------------------------
    def choose(self, board, colour, depth=None, time_limit=None, node_limit=None, max_depth=12):
        """
        depth given        : fixed-depth search (iterative deepening up to that depth, no time limit).
        time_limit/nodes   : keep deepening until the budget is spent (up to max_depth).
        """
        t0 = time.perf_counter()
        self.reset_counters()
        self.deadline = (t0 + time_limit) if time_limit else None
        self.node_limit = node_limit
        res = Result()
        key = board_key(board)
        order = list(self.moves(board, colour, key))
        if not order:
            res.seconds = time.perf_counter() - t0
            res.engine_calls = self.engine_calls
            return res
        res.move = order[0]
        target = depth if depth else max_depth
        for d in range(1, target + 1):
            n0, t1 = self.nodes, time.perf_counter()
            try:
                mv, sc, scored = self.root(board, colour, d, order)
            except TimeUp:
                res.timed_out = True
                break
            res.move, res.score, res.depth = mv, sc, d
            res.per_depth.append((d, self.nodes - n0, time.perf_counter() - t1, sc))
            if abs(sc) >= WIN:                 # forced win or loss found, deeper search cannot change it
                break
            # best-first order for the next iteration
            order = [s for s, _ in sorted(scored, key=lambda p: -p[1])]
            if len(order) > 1 and order[0] != mv:
                order = [mv] + [s for s in order if s != mv]
        res.nodes, res.engine_calls = self.nodes, self.engine_calls
        res.tt_hits, res.cutoffs = self.tt_hits, self.cutoffs
        res.seconds = time.perf_counter() - t0
        return res

def choose(board, colour, depth=None, time_limit=None, node_limit=None, max_depth=12, searcher=None):
    s = searcher or Searcher()
    return s.choose(board, colour, depth, time_limit, node_limit, max_depth)
