"""
Forward-chaining production system for checkers legality.

Knowledge base (facts, plain tuples):
    ('occupied', x, y, colour, rank)    colour 'White'|'Black', rank 'Pawn'|'King'
    ('empty', x, y)
    ('turn', colour)
Production rules (each rule reads facts and asserts new facts):
    R1 STEP       occupied piece of the side to move + empty diagonal square ahead (or any
                  diagonal for a king)                          -> ('step', x, y, nx, ny)
    R2 CAPTURE    own piece + adjacent opponent piece + empty square directly beyond
                                                                -> ('jump', x, y, mx, my, lx, ly)
    R3 FORCED     any 'jump' fact exists                         -> ('must_capture',)
    R4 LEGAL      steps are legal unless must_capture; jumps are always legal
                                                                -> ('legal', x, y, tx, ty)
    R5 PROMOTE    a legal move that lands on the far row         -> ('promotes', x, y, tx, ty)
    R6 CONTINUE   after a jump, if the same piece can jump again, the turn is not over; the
                  chain is extended until no jump remains       -> ('sequence', ...)
Forward chaining repeats the rules, stratum by stratum, until no rule can assert a new fact.
"""

DIRS = (-1, 1)

def _forward(colour, rank):
    return (1,) if colour == 'White' else (-1,)

def _dys(colour, rank):
    return (-1, 1) if rank == 'King' else _forward(colour, rank)

def _promo_row(colour):
    return 7 if colour == 'White' else 0

def other(colour):
    return 'Black' if colour == 'White' else 'White'

def board_to_facts(board, turn):
    facts = {('turn', turn)}
    for x in range(8):
        for y in range(8):
            p = board[x][y]
            if p is None:
                facts.add(('empty', x, y))
            else:
                facts.add(('occupied', x, y, p[:5], 'King' if p.endswith('K') else 'Pawn'))
    return facts

class Engine:
    def __init__(self, board, turn):
        self.turn = turn
        self.facts = board_to_facts(board, turn)
        self.fired = {}          # rule name -> number of facts asserted
        self.log = []            # (rule, fact) in firing order

    # --- helpers -------------------------------------------------------
    def _assert(self, rule, fact):
        if fact not in self.facts:
            self.facts.add(fact)
            self.fired[rule] = self.fired.get(rule, 0) + 1
            self.log.append((rule, fact))
            return True
        return False

    def _pieces(self):
        return sorted(f for f in self.facts if f[0] == 'occupied' and f[3] == self.turn)

    def _occupant(self, x, y):
        for rank in ('Pawn', 'King'):
            for col in ('White', 'Black'):
                if ('occupied', x, y, col, rank) in self.facts:
                    return col, rank
        return None

    # --- rules ---------------------------------------------------------
    def r1_step(self):
        n = 0
        for (_, x, y, c, r) in self._pieces():
            for dx in DIRS:
                for dy in _dys(c, r):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 8 and 0 <= ny < 8 and ('empty', nx, ny) in self.facts:
                        n += self._assert('R1 step', ('step', x, y, nx, ny))
        return n

    def r2_capture(self):
        n = 0
        for (_, x, y, c, r) in self._pieces():
            for dx in DIRS:
                for dy in _dys(c, r):
                    mx, my, lx, ly = x + dx, y + dy, x + 2 * dx, y + 2 * dy
                    if not (0 <= lx < 8 and 0 <= ly < 8):
                        continue
                    occ = self._occupant(mx, my)
                    if occ and occ[0] != c and ('empty', lx, ly) in self.facts:
                        n += self._assert('R2 capture', ('jump', x, y, mx, my, lx, ly))
        return n

    def r3_forced(self):
        if any(f[0] == 'jump' for f in self.facts):
            return self._assert('R3 forced capture', ('must_capture',))
        return 0

    def r4_legal(self):
        n = 0
        must = ('must_capture',) in self.facts
        for f in sorted(self.facts):
            if f[0] == 'step' and not must:
                n += self._assert('R4 legal move', ('legal', f[1], f[2], f[3], f[4]))
            elif f[0] == 'jump':
                n += self._assert('R4 legal move', ('legal', f[1], f[2], f[3], f[4]))
        return n

    def r5_promote(self):
        n = 0
        for f in sorted(self.facts):
            if f[0] == 'legal':
                _, x, y, tx, ty = f
                occ = self._occupant(x, y)
                if not occ or occ[1] != 'Pawn':
                    continue
                landing_y = ty + (ty - y) if self._occupant(tx, ty) else ty   # jumps land one further
                if landing_y == _promo_row(occ[0]):
                    n += self._assert('R5 promotion', ('promotes', x, y, tx, ty))
        return n

    def r6_continue(self):
        """Extend every jump into maximal chains (the game forces a piece to keep jumping)."""
        seqs = []
        def extend(start, colour, rank, x, y, captured, landings, hops):
            moved = False
            for dx in DIRS:
                for dy in _dys(colour, rank):
                    mx, my, lx, ly = x + dx, y + dy, x + 2 * dx, y + 2 * dy
                    if not (0 <= lx < 8 and 0 <= ly < 8) or (mx, my) in captured:
                        continue
                    occ = self._occupant(mx, my)
                    if not (occ and occ[0] != colour):
                        continue
                    # landing must be empty; the mover's own start square counts as vacated,
                    # captured squares count as empty
                    free = (('empty', lx, ly) in self.facts or (lx, ly) == start or (lx, ly) in captured)
                    if not free:
                        continue
                    moved = True
                    nrank = 'King' if ly == _promo_row(colour) else rank
                    extend(start, colour, nrank, lx, ly, captured + [(mx, my)], landings + [(lx, ly)],
                           hops + [(mx, my)])
            if not moved and captured:
                seqs.append((start, tuple(landings), tuple(hops), rank))
        for f in sorted(self.facts):
            if f[0] == 'jump':
                _, x, y, mx, my, lx, ly = f
                col, rank = self._occupant(x, y)
                nrank = 'King' if ly == _promo_row(col) else rank
                extend((x, y), col, nrank, lx, ly, [(mx, my)], [(lx, ly)], [(mx, my)])
        n = 0
        for s in sorted(set(seqs)):
            n += self._assert('R6 continue jump', ('sequence',) + (s,))
        return n

    # --- control loop --------------------------------------------------
    def run(self):
        # Stratum 1: derive steps and jumps
        while self.r1_step() + self.r2_capture():
            pass
        # Stratum 2: forced capture (needs all jump facts first)
        self.r3_forced()
        # Stratum 3: legal moves, promotions, jump chains
        while self.r4_legal() + self.r5_promote() + self.r6_continue():
            pass
        return self

    def legal_first_steps(self):
        return sorted((f[1], f[2], f[3], f[4]) for f in self.facts if f[0] == 'legal')

    def legal_sequences(self):
        """Complete turns: ('step', x, y, nx, ny) or ('jump', start, landings, hops, final_rank)."""
        out = []
        must = ('must_capture',) in self.facts
        if not must:
            for f in sorted(self.facts):
                if f[0] == 'step':
                    out.append(('step', f[1], f[2], f[3], f[4]))
        for f in sorted(self.facts):
            if f[0] == 'sequence':
                s = f[1]
                out.append(('jump', s[0], s[1], s[2], s[3]))
        return out

def legal_sequences(board, colour):
    return Engine(board, colour).run().legal_sequences()

def apply_sequence(board, seq):
    nb = [row[:] for row in board]
    if seq[0] == 'step':
        _, x, y, nx, ny = seq
        piece = nb[x][y]
        nb[x][y] = None
        if piece == 'WhiteP' and ny == 7: piece = 'WhiteK'
        if piece == 'BlackP' and ny == 0: piece = 'BlackK'
        nb[nx][ny] = piece
        return nb
    _, (x, y), landings, hops, rank = seq
    colour = nb[x][y][:5]
    nb[x][y] = None
    for (mx, my) in hops:
        nb[mx][my] = None
    fx, fy = landings[-1]
    nb[fx][fy] = colour + ('K' if rank == 'King' else 'P')
    return nb

def first_step(seq):
    """Project a sequence onto the game's [x, y, X, Y] click format (target = jumped square for captures)."""
    if seq[0] == 'step':
        return (seq[1], seq[2], seq[3], seq[4])
    return (seq[1][0], seq[1][1], seq[3][0][0], seq[3][0][1])
