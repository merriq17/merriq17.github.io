# CS 499 Enhancement: Algorithms and Data Structures (Checkers AI)

New files in eval/ (the original files are unchanged):

| File | Purpose |
| --- | --- |
| enhanced_search.py | Negamax alpha-beta with move ordering (captures and longest chains first, then material, then killer moves and the table's best move), a transposition table with EXACT/LOWER/UPPER bounds, a move cache for the rule engine, and iterative deepening with a time or node budget |
| positions.py | Seeded corpus of mid-game positions used by the tests and benchmarks |
| test_enhanced.py | 24 unit tests (values match plain minimax at depths 1 to 5, bound contract, move legality, forced wins, time limits, ordering, efficiency) |
| mutate.py | Injects 10 deliberate bugs into the search and confirms the tests catch each one (10 of 10 caught) |
| bench.py | Nodes, engine calls, and time per move at depths 3 to 6, and depth reached under a time budget; writes bench_results.json |
| match_enhanced.py | Games between the enhanced AI (0.1 s per move) and the original (depth 3); writes match_results.json |

Run (plain Python 3, no packages):

    cd eval
    python3 -m unittest test_enhanced
    python3 mutate.py
    python3 bench.py
    python3 match_enhanced.py 10
