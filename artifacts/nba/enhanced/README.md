# NBA 2023-24 Playoffs: SQL Database (CS 499 Databases Enhancement)

Plain Python 3 and SQLite (built in). No packages needed.

    python3 load.py                # builds nba.db and data_quality_report.txt
    python3 -m unittest test_nba   # 28 tests
    python3 benchmark_indexes.py   # query plans and timing, writes index_benchmark.txt
    python3 export_for_tableau.py  # writes tableau/*.csv from the views

| Path | Contents |
| --- | --- |
| sql/schema.sql | Normalized tables with primary keys, foreign keys, and CHECK constraints |
| sql/indexes.sql | Indexes for the most common queries |
| sql/views.sql | Reusable analysis views |
| load.py | Validating loader (parameterized inserts, data quality report) |
| queries.py | Parameterized query functions with allow lists for sort columns and limits |
| reference.py | Team, conference, and position lookup data |
| test_nba.py | Tests for loading, validation, constraints, views, injection safety, and index use |
| docs/data_dictionary.md | Tables, columns, rules, and views |
| tableau/ | CSV exports for the rebuilt dashboard |

## Rebuilding the Tableau dashboard

1. Open NBA Stats.twbx and connect to tableau/player_stats.csv, team_summary.csv, three_point_leaders.csv, and position_summary.csv.
2. Sheet 1: team scoring uses est_team_ppg from team_summary instead of AVG(PTS).
3. Sheet 3: 3-point leaders use three_point_leaders (minimum sample) instead of every player.
4. Sheet 4: minutes by position uses avg_mpg or est_total_min instead of SUM(MP).
5. Sheet 2 (top scorers) can stay as it is, pointed at player_stats.
