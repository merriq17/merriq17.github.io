-- Indexes for the most common queries (see benchmark_indexes.py for the plans before and after).
CREATE INDEX IF NOT EXISTS idx_ps_team_pts ON player_season (team_code, pts DESC);  -- top scorers on a team
CREATE INDEX IF NOT EXISTS idx_ps_season_pts ON player_season (season_id, pts DESC); -- league scoring leaders
CREATE INDEX IF NOT EXISTS idx_ps_pos ON player_season (pos_code);                   -- position filters and summaries
