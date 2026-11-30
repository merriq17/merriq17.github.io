-- NBA 2023-24 playoffs: normalized schema (SQLite; standard SQL apart from the PRAGMA).
PRAGMA foreign_keys = ON;

CREATE TABLE season (
    season_id   TEXT PRIMARY KEY CHECK (season_id GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'),
    season_type TEXT NOT NULL CHECK (season_type IN ('Regular', 'Playoffs'))
);

CREATE TABLE conference (
    conf_code TEXT PRIMARY KEY CHECK (conf_code IN ('E', 'W')),
    name      TEXT NOT NULL UNIQUE
);

CREATE TABLE team (
    team_code TEXT PRIMARY KEY CHECK (length(team_code) = 3 AND team_code = upper(team_code)),
    name      TEXT NOT NULL UNIQUE,
    conf_code TEXT NOT NULL REFERENCES conference(conf_code)
);

CREATE TABLE position (
    pos_code TEXT PRIMARY KEY,
    name     TEXT NOT NULL UNIQUE
);

CREATE TABLE player (
    player_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL UNIQUE CHECK (length(trim(full_name)) > 0)
);

-- One row per player, season, and team. Values are per-game averages as published.
CREATE TABLE player_season (
    player_id     INTEGER NOT NULL REFERENCES player(player_id),
    season_id     TEXT    NOT NULL REFERENCES season(season_id),
    team_code     TEXT    NOT NULL REFERENCES team(team_code),
    pos_code      TEXT    NOT NULL REFERENCES position(pos_code),
    age           INTEGER NOT NULL CHECK (age BETWEEN 16 AND 50),
    games         INTEGER NOT NULL CHECK (games >= 1),
    games_started INTEGER NOT NULL CHECK (games_started BETWEEN 0 AND games),
    mp   REAL NOT NULL CHECK (mp BETWEEN 0 AND 60),
    fg   REAL NOT NULL CHECK (fg >= 0),   fga  REAL NOT NULL CHECK (fga >= fg),
    fg3  REAL NOT NULL CHECK (fg3 >= 0),  fg3a REAL NOT NULL CHECK (fg3a >= fg3),
    fg2  REAL NOT NULL CHECK (fg2 >= 0),  fg2a REAL NOT NULL CHECK (fg2a >= fg2),
    ft   REAL NOT NULL CHECK (ft >= 0),   fta  REAL NOT NULL CHECK (fta >= ft),
    fg_pct  REAL CHECK (fg_pct  BETWEEN 0 AND 1),   -- NULL = no measurable attempts
    fg3_pct REAL CHECK (fg3_pct BETWEEN 0 AND 1),
    fg2_pct REAL CHECK (fg2_pct BETWEEN 0 AND 1),
    ft_pct  REAL CHECK (ft_pct  BETWEEN 0 AND 1),
    efg_pct REAL CHECK (efg_pct BETWEEN 0 AND 1.5),
    orb REAL NOT NULL CHECK (orb >= 0), drb REAL NOT NULL CHECK (drb >= 0), trb REAL NOT NULL,
    ast REAL NOT NULL CHECK (ast >= 0), stl REAL NOT NULL CHECK (stl >= 0),
    blk REAL NOT NULL CHECK (blk >= 0), tov REAL NOT NULL CHECK (tov >= 0),
    pf  REAL NOT NULL CHECK (pf BETWEEN 0 AND 6),
    pts REAL NOT NULL CHECK (pts >= 0),
    -- internal consistency (per-game values are rounded to 0.1, so allow rounding error)
    CHECK (abs(orb + drb - trb) <= 0.15),
    CHECK (abs(fg2 + fg3 - fg) <= 0.15),
    CHECK (abs(fg2a + fg3a - fga) <= 0.15),
    CHECK (abs(2 * fg + fg3 + ft - pts) <= 0.25),
    PRIMARY KEY (player_id, season_id, team_code)
);
