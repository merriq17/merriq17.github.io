# Checkers AI evaluation (IT-450 final project)

Everything here runs with plain Python 3 (no packages, no display needed).

    CheckersFinal-master/   the checkers game exactly as supplied (Python 2 + Tkinter), Milestone 2 version
    eval/harness.py         loads Checkers_v24.py unchanged (two Python 2 integer-division fixes, window stubbed out)
    eval/inference_engine.py  forward-chaining production system, rules R1 to R6
    eval/search.py          minimax / alpha-beta over the game's moves and over the inference engine's turns
    eval/crosscheck.py      compares the engine and simulatedMoves() with the game's own movesAvailable()
    eval/tournament.py      plays full games through the game's own Action() / rule code
    eval/experiments.py     produces run1.txt ... run8.txt (the console output shown in Appendix A)
    eval/render.py          turns run*.txt into fig_run*.png

To repeat everything:

    cd eval
    python3 run_all.py        # 3 matches x 40 games, about 4 minutes, writes all_results.json
    python3 find_example.py   # picks the worked example for Run 7
    python3 experiments.py    # writes run1.txt ... run8.txt
    python3 render.py         # writes fig_run1.png ... fig_run8.png

The game itself is Python 2 / Tkinter and is not modified. The harness replaces only the graphics and
message-box modules so the game's real rule code (moveIsValid, move, clickInPlay, movesAvailable) and the
Milestone 2 AI (simulatedMoves, minimax, getBestMove, evaluateBoard) can run without a window.
