"""Export the analysis views to CSV files that the rebuilt Tableau dashboard connects to."""
import csv, os, sqlite3
HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = ['v_player_stats', 'v_team_summary', 'v_position_summary', 'v_three_point_leaders']
if __name__ == '__main__':
    con = sqlite3.connect(os.path.join(HERE, 'nba.db'))
    os.makedirs(os.path.join(HERE, 'tableau'), exist_ok=True)
    for v in VIEWS:                                     # names come from the fixed list above, not from input
        cur = con.execute('SELECT * FROM ' + v)
        with open(os.path.join(HERE, 'tableau', v[2:] + '.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow([c[0] for c in cur.description]); w.writerows(cur)
        print('wrote tableau/%s.csv' % v[2:])
