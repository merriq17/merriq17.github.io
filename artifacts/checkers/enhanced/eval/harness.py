"""
Headless harness for CheckersFinal-master/Checkers_v24.py (Python 2 / Tkinter game).

The game's own code is loaded unchanged except for two Python 2 -> 3 integer
division fixes, and the graphics and message-box modules are replaced with
do-nothing stubs. This lets the game's real rule code (moveIsValid, move,
clickInPlay, movesAvailable) and the Milestone 2 AI (simulatedMoves, minimax,
getBestMove, evaluateBoard) run without a window.
"""
import sys, types, os

class _Null:
    def __init__(self, *a, **k): pass
    def __getattr__(self, n): return lambda *a, **k: None

_g = types.ModuleType('graphics')
for _n in ['GraphWin', 'Point', 'Text', 'Rectangle', 'Circle']:
    setattr(_g, _n, _Null)
sys.modules['graphics'] = _g

_tk = types.ModuleType('tkMessageBox')
_tk.messages = []
_tk.showinfo = lambda title, msg: _tk.messages.append((title, msg))
sys.modules['tkMessageBox'] = _tk
MESSAGES = _tk.messages

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'CheckersFinal-master', 'Checkers_v24.py')
_src = open(SRC).read()
_src = _src.replace('(X-x)/2', '(X-x)//2').replace('(Y-y)/2', '(Y-y)//2')
_src = _src.replace('\ngame = Checkers()', '\n')
NS = {}
exec(compile(_src, 'Checkers_v24.py', 'exec'), NS)
Checkers, Tile = NS['Checkers'], NS['Tile']

def make_game(pieces, turn='White', comp='Black'):
    """pieces: {(x,y): ('White'|'Black', 'Pawn'|'King')}"""
    g = Checkers.__new__(Checkers)
    g.BoardDimension = 8
    g.win = _Null()
    g.state = 'Play'
    g.is1P = True
    g.pTurn = turn
    g.compIsColour = comp
    g.placeColour, g.placeRank, g.placeType = 'White', 'Pawn', 'Place'
    g.selectedTileAt, g.pieceCaptured, g.hasMoved = [], False, False
    g.moves, g.badMoves = [], []
    g.tiles = [[Tile(g.win, i, j, False) for j in range(8)] for i in range(8)]
    for (x, y), (col, rank) in pieces.items():
        g.tiles[x][y] = Tile(g.win, x, y, True, col, rank)
    return g

def standard_game(turn='White', comp='Black'):
    g = make_game({}, turn, comp)
    g.StandardSetup()
    g.state, g.pTurn, g.compIsColour = 'Play', turn, comp
    return g

def pieces_of(g):
    out = {}
    for x in range(8):
        for y in range(8):
            t = g.tiles[x][y]
            if t.isPiece:
                out[(x, y)] = (t.pieceColour, t.pieceRank)
    return out

def show(board_or_game, marks=None):
    """ASCII board; y=7 at top. W/B pawns, w/b kings is wrong way round, so: W,B pawns; WK,BK kings."""
    b = board_or_game.boardState() if hasattr(board_or_game, 'boardState') else board_or_game
    lines = ['    A  B  C  D  E  F  G  H']
    for y in range(7, -1, -1):
        row = ['%d  ' % (y + 1)]
        for x in range(8):
            p = b[x][y]
            if p is None:
                row.append(' . ' if (x + y) % 2 == 0 else '   ')
            else:
                s = {'WhiteP': 'w', 'WhiteK': 'W', 'BlackP': 'b', 'BlackK': 'B'}[p]
                row.append(' ' + s + ' ')
        lines.append(''.join(row))
    return '\n'.join(lines)

LEGEND = 'w/b = white/black pawn, W/B = white/black king.  Columns A-H = x 0-7, rows 1-8 = y 0-7.'
def sq(x, y): return 'ABCDEFGH'[x] + str(y + 1)
