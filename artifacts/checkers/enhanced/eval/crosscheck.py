import random, collections
import harness as h, inference_engine as ie

def random_position(rng):
    squares = [(x, y) for x in range(8) for y in range(8) if (x + y) % 2 == 0]
    rng.shuffle(squares)
    nw, nb = rng.randint(1, 12), rng.randint(1, 12)
    pieces = {}
    for col, n in (('White', nw), ('Black', nb)):
        placed = 0
        while placed < n and squares:
            x, y = squares.pop()
            king = rng.random() < 0.25
            if not king and ((col == 'White' and y == 7) or (col == 'Black' and y == 0)):
                king = True     # a pawn cannot stand on its own promotion row
            pieces[(x, y)] = (col, 'King' if king else 'Pawn')
            placed += 1
    return pieces

def run(n=3000, seed=450):
    rng = random.Random(seed)
    stats = collections.Counter()
    examples = collections.defaultdict(list)
    for _ in range(n):
        pieces = random_position(rng)
        for colour in ('White', 'Black'):
            g = h.make_game(pieces, turn=colour, comp=colour)
            board = g.boardState()
            eng = set(ie.Engine(board, colour).run().legal_first_steps())
            game = set(map(tuple, g.movesAvailable()))
            sim = set(map(tuple, g.simulatedMoves(board, colour)))
            stats['positions checked'] += 1
            if eng == game: stats['engine == game rules'] += 1
            else:
                stats['engine != game rules'] += 1
                if len(examples['eng']) < 3: examples['eng'].append((pieces, colour, eng ^ game))
            if sim == game: stats['simulatedMoves == game rules'] += 1
            else:
                stats['simulatedMoves != game rules'] += 1
                if len(examples['sim']) < 3: examples['sim'].append((pieces, colour, sim ^ game))
            if game and any(m for m in game): stats['positions with >=1 legal move'] += 1
    return stats, examples

if __name__ == '__main__':
    stats, ex = run()
    for k, v in sorted(stats.items()): print('%-34s %d' % (k, v))
    for k, lst in ex.items():
        print(k, len(lst))
        for pcs, col, diff in lst: print('  ', col, sorted(diff), len(pcs))
