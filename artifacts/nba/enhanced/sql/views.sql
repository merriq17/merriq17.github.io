-- Reusable analysis views. These also feed the rebuilt Tableau dashboard.

-- Flat, readable player rows with estimated playoff totals (per-game value x games).
CREATE VIEW v_player_stats AS
SELECT p.full_name AS player, ps.season_id, s.season_type, ps.team_code, t.name AS team,
       c.name AS conference, ps.pos_code, pos.name AS position, ps.age, ps.games, ps.games_started,
       ps.mp, ps.pts, ps.trb, ps.ast, ps.stl, ps.blk, ps.tov,
       ps.fg_pct, ps.fg3_pct, ps.ft_pct, ps.efg_pct, ps.fg3a,
       round(ps.pts * ps.games, 0)  AS est_total_pts,
       round(ps.mp * ps.games, 0)   AS est_total_min,
       round(ps.fg3a * ps.games, 0) AS est_total_3pa
FROM player_season ps
JOIN player p      ON p.player_id = ps.player_id
JOIN season s      ON s.season_id = ps.season_id
JOIN team t        ON t.team_code = ps.team_code
JOIN conference c  ON c.conf_code = t.conf_code
JOIN position pos  ON pos.pos_code = ps.pos_code;

-- Team scoring rebuilt from player rows. Averaging players' per-game points (the original
-- dashboard) measures roster depth, not team scoring. Team games = most games by any player.
CREATE VIEW v_team_summary AS
SELECT ps.team_code, t.name AS team, c.name AS conference,
       max(ps.games)                                         AS team_games,
       count(*)                                              AS players_used,
       round(sum(ps.pts * ps.games) / max(ps.games), 1)      AS est_team_ppg,
       round(avg(ps.pts), 1)                                 AS avg_player_ppg
FROM player_season ps
JOIN team t       ON t.team_code = ps.team_code
JOIN conference c ON c.conf_code = t.conf_code
GROUP BY ps.team_code, t.name, c.name;

-- Minutes by position: average minutes per player and estimated total minutes, instead of
-- a sum of per-game averages.
CREATE VIEW v_position_summary AS
SELECT pos.pos_code, pos.name AS position, count(*) AS players,
       round(avg(ps.mp), 1)              AS avg_mpg,
       round(sum(ps.mp * ps.games), 0)   AS est_total_min,
       round(avg(ps.pts), 1)             AS avg_ppg
FROM player_season ps
JOIN position pos ON pos.pos_code = ps.pos_code
GROUP BY pos.pos_code, pos.name;

-- 3-point leaders with a minimum sample (about 10 attempts) so 1-for-1 shooters do not top the list.
CREATE VIEW v_three_point_leaders AS
SELECT player, team_code, games, fg3a, est_total_3pa, fg3_pct
FROM v_player_stats
WHERE fg3_pct IS NOT NULL AND est_total_3pa >= 10;
