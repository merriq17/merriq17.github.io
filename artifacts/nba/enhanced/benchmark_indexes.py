"""
Compare query plans and timing with and without the indexes.

The real table has only 214 rows, which SQLite reads in microseconds either way, so the plans are
shown on the real data and the timing is measured on a scaled copy (each row repeated under 1,000
synthetic seasons, 214,000 rows). The scaled copy is for timing only and is never used for analysis.
"""
import os, sqlite3, time, statistics, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
QUERIES = {
    'Top 10 scorers on one team':
        ("SELECT player_id, pts FROM player_season WHERE team_code = ? ORDER BY pts DESC LIMIT 10", ('BOS',)),
    'League top 10 scorers in a season':
        ("SELECT player_id, pts FROM player_season WHERE season_id = ? ORDER BY pts DESC LIMIT 10", ('2023-24',)),
    'Count players at a position':
        ("SELECT count(*) FROM player_season WHERE pos_code = ?", ('C',)),
}
INDEXES = ['idx_ps_team_pts', 'idx_ps_season_pts', 'idx_ps_pos']

def plan(con, sql, args):
    return ' | '.join(r[3] for r in con.execute('EXPLAIN QUERY PLAN ' + sql, args))

def timed(con, sql, args, reps=30):
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); con.execute(sql, args).fetchall(); ts.append(time.perf_counter() - t)
    return 1000 * statistics.median(ts)

def drop(con):
    for i in INDEXES: con.execute('DROP INDEX IF EXISTS ' + i)

def add(con):
    with open(os.path.join(HERE, 'sql', 'indexes.sql')) as f:
        con.executescript(f.read())

def scaled_copy(src, factor=1000):
    d = tempfile.mkdtemp(); path = os.path.join(d, 'scaled.db'); shutil.copy(src, path)
    con = sqlite3.connect(path)
    con.execute('PRAGMA foreign_keys = OFF')
    for k in range(1, factor):
        sid = '%04d-%02d' % (1000 + k, k % 100)
        con.execute('INSERT INTO season VALUES (?, ?)', (sid, 'Regular'))
        con.execute('INSERT INTO player_season SELECT player_id, ?, team_code, pos_code, age, games, games_started, mp, '
                    'fg, fga, fg3, fg3a, fg2, fg2a, ft, fta, fg_pct, fg3_pct, fg2_pct, ft_pct, efg_pct, orb, drb, trb, '
                    'ast, stl, blk, tov, pf, pts FROM player_season WHERE season_id = ?', (sid, '2023-24'))
    con.commit(); con.execute('ANALYZE')
    return con, d

if __name__ == '__main__':
    real = sqlite3.connect(os.path.join(HERE, 'nba.db'))
    out = ['QUERY PLANS ON THE REAL DATA (214 rows)']
    for name, (sql, args) in QUERIES.items():
        drop(real); before = plan(real, sql, args); add(real); after = plan(real, sql, args)
        out += ['', name, '  without indexes: ' + before, '  with indexes:    ' + after]
    con, d = scaled_copy(os.path.join(HERE, 'nba.db'))
    n = con.execute('SELECT count(*) FROM player_season').fetchone()[0]
    out += ['', 'MEDIAN TIME PER QUERY ON THE SCALED COPY (%d rows, 30 runs each)' % n]
    for name, (sql, args) in QUERIES.items():
        drop(con); a = timed(con, sql, args); add(con); con.execute('ANALYZE'); b = timed(con, sql, args)
        out.append('  %-36s %8.2f ms -> %7.3f ms  (%.0fx faster)' % (name, a, b, a / b))
    out.append('  Note: without the new indexes, the season query on the scaled copy can already skip-scan the')
    out.append('  composite primary key (player_id, season_id, team_code), so the new index helps it less.')
    shutil.rmtree(d)
    text = '\n'.join(out); print(text)
    open(os.path.join(HERE, 'index_benchmark.txt'), 'w').write(text + '\n')
