"""
Reusable, parameterized queries. User input is always passed as a bound parameter (?), never pasted
into the SQL text, so input such as  x'; DROP TABLE player; --  is treated as an ordinary string.
Values that cannot be parameters (column names, LIMIT) are checked against an allow list or a type.
"""
import sqlite3

SORTABLE = {'pts': 'pts', 'trb': 'trb', 'ast': 'ast', 'stl': 'stl', 'blk': 'blk', 'mp': 'mp'}

def _limit(n):
    if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= 100:
        raise ValueError('limit must be an integer from 1 to 100')
    return n

def top_players(con, team_code=None, stat='pts', limit=10):
    if stat not in SORTABLE:
        raise ValueError('unknown stat: %r' % (stat,))
    sql = ('SELECT player, team_code, games, ' + SORTABLE[stat] + ' FROM v_player_stats '
           'WHERE (? IS NULL OR team_code = ?) ORDER BY ' + SORTABLE[stat] + ' DESC, player LIMIT ?')
    return con.execute(sql, (team_code, team_code, _limit(limit))).fetchall()

def players_by_position(con, pos_code, min_games=1):
    return con.execute('SELECT player, team_code, games, mp, pts FROM v_player_stats '
                       'WHERE pos_code = ? AND games >= ? ORDER BY pts DESC, player',
                       (pos_code, int(min_games))).fetchall()

def search_player(con, fragment):
    """Case-insensitive name search. LIKE wildcards in the input are escaped so they match literally."""
    esc = fragment.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    return con.execute("SELECT player, team_code, pts FROM v_player_stats "
                       "WHERE player LIKE ? ESCAPE '\\' ORDER BY player", ('%' + esc + '%',)).fetchall()

def three_point_leaders(con, limit=10):
    return con.execute('SELECT player, team_code, est_total_3pa, fg3_pct FROM v_three_point_leaders '
                       'ORDER BY fg3_pct DESC, est_total_3pa DESC LIMIT ?', (_limit(limit),)).fetchall()

def team_summary(con):
    return con.execute('SELECT team_code, team_games, est_team_ppg, avg_player_ppg FROM v_team_summary '
                       'ORDER BY est_team_ppg DESC').fetchall()
