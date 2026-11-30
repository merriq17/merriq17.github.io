"""
Build nba.db from the source CSV with data quality checks.

    python3 load.py [csv] [db]

Every row is checked before it is inserted. Rows that fail are written to the report with the reason
and are not loaded; the database constraints are a second line of defense. All inserts use
parameterized statements.
"""
import csv, os, sqlite3, sys, collections
import reference as ref

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ['Rk', 'Player', 'Pos', 'Age', 'Tm', 'G', 'GS', 'MP', 'FG', 'FGA', 'FG%', '3P', '3PA', '3P%', '2P', '2PA',
        '2P%', 'eFG%', 'FT', 'FTA', 'FT%', 'ORB', 'DRB', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF', 'PTS']
INTS = {'Rk', 'Age', 'G', 'GS'}
TEXT = {'Player', 'Pos', 'Tm'}
PCT_FOR = {'FG%': 'FGA', '3P%': '3PA', '2P%': '2PA', 'FT%': 'FTA', 'eFG%': 'FGA'}

def connect(db_path):
    con = sqlite3.connect(db_path)
    con.execute('PRAGMA foreign_keys = ON')
    return con

def run_sql(con, name):
    with open(os.path.join(HERE, 'sql', name), encoding='utf-8') as f:
        con.executescript(f.read())

def parse(raw):
    """Convert one CSV row to typed values. Blank numbers become None. Raises ValueError on bad input."""
    row = {}
    for c in COLS:
        v = (raw.get(c) or '').strip()
        if c in TEXT:
            row[c] = v
        elif v == '':
            row[c] = None
        else:
            row[c] = int(float(v)) if c in INTS else float(v)
    return row

def check(row, seen):
    """Return a list of problems (empty means the row is good). Also normalizes zero-attempt percentages."""
    problems, notes = [], []
    for c in COLS:
        if c not in PCT_FOR and row[c] in (None, ''):
            problems.append('missing ' + c)
    if problems:
        return problems, notes
    if row['Tm'] not in {t[0] for t in ref.TEAMS}: problems.append('unknown team ' + row['Tm'])
    if row['Pos'] not in {p[0] for p in ref.POSITIONS}: problems.append('unknown position ' + row['Pos'])
    if not 16 <= row['Age'] <= 50: problems.append('age out of range')
    if row['G'] < 1: problems.append('games < 1')
    if not 0 <= row['GS'] <= row['G']: problems.append('games started outside 0..games')
    if not 0 <= row['MP'] <= 60: problems.append('minutes out of range')
    for m, a in (('FG', 'FGA'), ('3P', '3PA'), ('2P', '2PA'), ('FT', 'FTA')):
        if row[m] > row[a]: problems.append(m + ' made > attempted')
    if abs(row['ORB'] + row['DRB'] - row['TRB']) > 0.15: problems.append('ORB + DRB != TRB')
    if abs(2 * row['FG'] + row['3P'] + row['FT'] - row['PTS']) > 0.25: problems.append('points do not add up')
    key = (row['Player'].lower(), row['Tm'])
    if key in seen: problems.append('duplicate player/team row')
    seen.add(key)
    # A 0.0 percentage with 0.0 attempts per game means "no measurable attempts", not "0 percent".
    # Storing it as 0 pulls averages down, so it becomes NULL.
    for pct, att in PCT_FOR.items():
        v = row[pct]
        if v is not None and not 0 <= v <= (1.5 if pct == 'eFG%' else 1):
            problems.append(pct + ' out of range')
        if row[att] == 0 and v == 0:
            row[pct] = None
            notes.append(pct + ' 0.0 with no attempts -> NULL')
        elif row[att] == 0 and v:
            notes.append(pct + ' kept: attempts round to 0.0 per game but some were made')
    return problems, notes

def build(csv_path, db_path, report_path=None):
    if os.path.exists(db_path):
        os.remove(db_path)
    con = connect(db_path)
    run_sql(con, 'schema.sql')
    con.executemany('INSERT INTO conference VALUES (?, ?)', ref.CONFERENCES)
    con.executemany('INSERT INTO team VALUES (?, ?, ?)', ref.TEAMS)
    con.executemany('INSERT INTO position VALUES (?, ?)', ref.POSITIONS)
    con.execute('INSERT INTO season VALUES (?, ?)', ref.SEASON)

    loaded, rejected, note_counts, seen = 0, [], collections.Counter(), set()
    with open(csv_path, newline='', encoding='utf-8') as f:
        for i, raw in enumerate(csv.DictReader(f), start=2):
            try:
                row = parse(raw)
            except ValueError as e:
                rejected.append((i, raw.get('Player', '?'), ['unreadable value: %s' % e])); continue
            problems, notes = check(row, seen)
            if problems:
                rejected.append((i, row['Player'], problems)); continue
            for n in notes: note_counts[n] += 1
            try:
                with con:
                    cur = con.execute('INSERT INTO player (full_name) VALUES (?) '
                                      'ON CONFLICT(full_name) DO UPDATE SET full_name = excluded.full_name '
                                      'RETURNING player_id', (row['Player'],))
                    pid = cur.fetchone()[0]
                    con.execute('INSERT INTO player_season (player_id, season_id, team_code, pos_code, age, games, '
                                'games_started, mp, fg, fga, fg3, fg3a, fg2, fg2a, ft, fta, fg_pct, fg3_pct, '
                                'fg2_pct, ft_pct, efg_pct, orb, drb, trb, ast, stl, blk, tov, pf, pts) '
                                'VALUES (' + ','.join('?' * 30) + ')', (
                        pid, ref.SEASON[0], row['Tm'], row['Pos'], row['Age'], row['G'], row['GS'], row['MP'],
                        row['FG'], row['FGA'], row['3P'], row['3PA'], row['2P'], row['2PA'], row['FT'], row['FTA'],
                        row['FG%'], row['3P%'], row['2P%'], row['FT%'], row['eFG%'],
                        row['ORB'], row['DRB'], row['TRB'], row['AST'], row['STL'], row['BLK'], row['TOV'],
                        row['PF'], row['PTS']))
                loaded += 1
            except sqlite3.IntegrityError as e:
                rejected.append((i, row['Player'], ['database constraint: %s' % e]))
    run_sql(con, 'indexes.sql')
    run_sql(con, 'views.sql')
    con.commit()

    lines = ['DATA QUALITY REPORT', 'source: %s' % os.path.basename(csv_path),
             'rows loaded: %d' % loaded, 'rows rejected: %d' % len(rejected)]
    for line, name, probs in rejected:
        lines.append('  line %d (%s): %s' % (line, name, '; '.join(probs)))
    lines.append('normalizations:')
    for n, k in sorted(note_counts.items()):
        lines.append('  %-60s %d rows' % (n, k))
    fk = con.execute('PRAGMA foreign_key_check').fetchall()
    lines.append('foreign key violations: %d' % len(fk))
    lines.append('integrity check: %s' % con.execute('PRAGMA integrity_check').fetchone()[0])
    report = '\n'.join(lines)
    if report_path:
        with open(report_path, 'w') as f:
            f.write(report + '\n')
    con.close()
    return loaded, rejected, report

if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data', 'NBA_playoffs_2023_24.csv')
    db = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'nba.db')
    print(build(src, db, os.path.join(HERE, 'data_quality_report.txt'))[2])
