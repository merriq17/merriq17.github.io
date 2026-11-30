import os, sqlite3, tempfile, unittest, csv, shutil
import load, queries as q

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'data', 'NBA_playoffs_2023_24.csv')

def source_rows():
    with open(SRC, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.db = os.path.join(cls.dir, 't.db')
        cls.loaded, cls.rejected, _ = load.build(SRC, cls.db)
        cls.con = load.connect(cls.db)
    @classmethod
    def tearDownClass(cls):
        cls.con.close(); shutil.rmtree(cls.dir)

    def build_with(self, rows):
        """Build a database from modified source rows and return (loaded, rejected)."""
        d = tempfile.mkdtemp(); p = os.path.join(d, 'src.csv')
        with open(p, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=load.COLS); w.writeheader(); w.writerows(rows)
        res = load.build(p, os.path.join(d, 'x.db'))
        shutil.rmtree(d)
        return res[0], res[1]

class Loading(Base):
    def test_every_row_loaded(self):
        self.assertEqual(self.loaded, 214)
        self.assertEqual(self.rejected, [])
        self.assertEqual(self.con.execute('SELECT count(*) FROM player_season').fetchone()[0], 214)

    def test_totals_match_source(self):
        src = sum(float(r['PTS']) for r in source_rows())
        db = self.con.execute('SELECT sum(pts) FROM player_season').fetchone()[0]
        self.assertAlmostEqual(src, db, places=6)

    def test_lookup_tables_and_keys(self):
        self.assertEqual(self.con.execute('SELECT count(*) FROM team').fetchone()[0], 16)
        self.assertEqual(self.con.execute('PRAGMA foreign_key_check').fetchall(), [])

    def test_zero_attempt_percentages_are_null(self):
        n = self.con.execute('SELECT count(*) FROM player_season WHERE fg3a = 0 AND fg3_pct = 0').fetchone()[0]
        self.assertEqual(n, 0)
        allen = self.con.execute("SELECT fg3_pct FROM v_player_stats WHERE player = 'Jarrett Allen'").fetchone()[0]
        self.assertIsNone(allen)

    def test_made_shots_with_rounded_attempts_kept(self):
        v = self.con.execute("SELECT fg3_pct FROM v_player_stats WHERE player = 'Dereck Lively II'").fetchone()[0]
        self.assertEqual(v, 1.0)

class Validation(Base):
    def bad(self, **change):
        rows = source_rows()[:3]
        rows[1].update(change)
        loaded, rejected = self.build_with(rows)
        self.assertEqual(loaded, 2, change)
        self.assertEqual(len(rejected), 1)
        return rejected[0][2]

    def test_rejects_started_more_than_played(self): self.bad(GS='99')
    def test_rejects_made_more_than_attempted(self): self.bad(FG='30')
    def test_rejects_unknown_team(self): self.bad(Tm='XYZ')
    def test_rejects_unknown_position(self): self.bad(Pos='QB')
    def test_rejects_percentage_over_one(self): self.bad(**{'3P%': '1.7'})
    def test_rejects_missing_value(self): self.bad(PTS='')
    def test_rejects_text_in_number(self): self.bad(AST='lots')
    def test_rejects_points_that_do_not_add_up(self): self.bad(PTS='80')

    def test_rejects_duplicate(self):
        rows = source_rows()[:3]; rows.append(dict(rows[0]))
        loaded, rejected = self.build_with(rows)
        self.assertEqual((loaded, len(rejected)), (3, 1))

class Constraints(Base):
    """The database rejects bad data even if a program skips the loader's checks."""
    def insert(self, **change):
        row = dict(self.con.execute('SELECT * FROM player_season LIMIT 1').fetchone() and
                   zip([c[1] for c in self.con.execute('PRAGMA table_info(player_season)')],
                       self.con.execute('SELECT * FROM player_season LIMIT 1').fetchone()))
        row.update(team_code='BOS' if row['team_code'] != 'BOS' else 'NYK'); row.update(change)
        cols = ','.join(row)
        with self.assertRaises(sqlite3.IntegrityError):
            with self.con:
                self.con.execute('INSERT INTO player_season (%s) VALUES (%s)' % (cols, ','.join('?' * len(row))),
                                 list(row.values()))

    def test_fk_team(self): self.insert(team_code='ZZZ')
    def test_fk_player(self): self.insert(player_id=99999)
    def test_check_games_started(self): self.insert(games=2, games_started=3)
    def test_check_pct(self): self.insert(fg_pct=1.2)
    def test_check_rebounds(self): self.insert(trb=50)

class Views(Base):
    def test_player_view_has_every_row(self):
        self.assertEqual(self.con.execute('SELECT count(*) FROM v_player_stats').fetchone()[0], 214)

    def test_three_point_leaders_need_a_sample(self):
        rows = q.three_point_leaders(self.con, 100)
        self.assertTrue(all(r[2] >= 10 for r in rows))
        self.assertNotIn('Daniel Theis', [r[0] for r in rows])

    def test_team_ppg_is_team_level(self):
        for team, games, ppg, avg in q.team_summary(self.con):
            self.assertGreater(ppg, 80); self.assertLess(ppg, 130); self.assertLess(avg, 20)

    def test_positions_cover_all_players(self):
        self.assertEqual(self.con.execute('SELECT sum(players) FROM v_position_summary').fetchone()[0], 214)

class Queries(Base):
    def test_top_players_team_filter(self):
        rows = q.top_players(self.con, 'BOS', limit=3)
        self.assertEqual(rows[0][0], 'Jayson Tatum')
        self.assertTrue(all(r[1] == 'BOS' for r in rows))

    def test_injection_is_plain_text(self):
        for evil in ["x'; DROP TABLE player; --", "' OR '1'='1", "%", "_"]:
            self.assertEqual(q.search_player(self.con, evil), [])
            self.assertEqual(q.top_players(self.con, evil), [])
        self.assertEqual(self.con.execute('SELECT count(*) FROM player').fetchone()[0], 214)

    def test_search_is_case_insensitive(self):
        self.assertIn('Jayson Tatum', [r[0] for r in q.search_player(self.con, 'tatum')])

    def test_stat_and_limit_allow_lists(self):
        for bad in ('pts; DROP TABLE player', 'name', ''):
            with self.assertRaises(ValueError): q.top_players(self.con, stat=bad)
        for bad in (0, 101, '5', True, 2.5):
            with self.assertRaises(ValueError): q.top_players(self.con, limit=bad)

class Indexes(Base):
    def test_team_query_uses_index(self):
        p = ' '.join(r[3] for r in self.con.execute(
            'EXPLAIN QUERY PLAN SELECT pts FROM player_season WHERE team_code = ? ORDER BY pts DESC LIMIT 10', ('BOS',)))
        self.assertIn('idx_ps_team_pts', p)
        self.assertNotIn('TEMP B-TREE', p)

if __name__ == '__main__':
    unittest.main()
