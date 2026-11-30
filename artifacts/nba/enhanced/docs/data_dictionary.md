# Data Dictionary: NBA 2023-24 Playoffs Database

Source: per-game playoff statistics for 214 players (the NBA.csv file behind the original Tableau workbook).
All statistics are per-game averages rounded to 0.1, as published. Percentages are stored from 0 to 1.

## Tables

| Table | Primary key | Description |
| --- | --- | --- |
| season | season_id | A season and its type (Regular or Playoffs). Format `2023-24`. |
| conference | conf_code | `E` Eastern, `W` Western. |
| team | team_code | Three-letter code (for example `BOS`), full name, conference (FK). |
| position | pos_code | PG, SG, SF, PF, C. |
| player | player_id | One row per player. `full_name` is unique and not blank. |
| player_season | (player_id, season_id, team_code) | Per-game stats for one player, season, and team. |

## player_season columns

| Column | Type | Meaning | Rules |
| --- | --- | --- | --- |
| player_id | INTEGER | FK to player | required |
| season_id | TEXT | FK to season | required |
| team_code | TEXT | FK to team | required |
| pos_code | TEXT | FK to position | required |
| age | INTEGER | Age during the season | 16 to 50 |
| games, games_started | INTEGER | Games played and started | games >= 1, 0 <= started <= games |
| mp | REAL | Minutes per game | 0 to 60 |
| fg, fga | REAL | Field goals made and attempted | fga >= fg |
| fg3, fg3a | REAL | 3-pointers made and attempted | fg3a >= fg3 |
| fg2, fg2a | REAL | 2-pointers made and attempted | fg2a >= fg2; fg2 + fg3 = fg (within 0.15) |
| ft, fta | REAL | Free throws made and attempted | fta >= ft |
| fg_pct, fg3_pct, fg2_pct, ft_pct | REAL | Shooting percentages | 0 to 1, NULL when there are no measurable attempts |
| efg_pct | REAL | Effective FG% ((FG + 0.5 x 3P) / FGA) | 0 to 1.5, NULL when FGA is 0 |
| orb, drb, trb | REAL | Offensive, defensive, total rebounds | orb + drb = trb (within 0.15) |
| ast, stl, blk, tov | REAL | Assists, steals, blocks, turnovers | >= 0 |
| pf | REAL | Personal fouls | 0 to 6 |
| pts | REAL | Points | 2 x FG + 3P + FT = PTS (within 0.25) |

## Views

| View | Purpose |
| --- | --- |
| v_player_stats | Flat player rows with team, conference, and position names, plus estimated totals (per-game value x games). |
| v_team_summary | Estimated team points per game = sum(player pts x games) / team games, where team games is the most games played by any player on the team. Also shows the old measure (average of players' per-game points) for comparison. |
| v_position_summary | Average minutes per player and estimated total minutes by position. |
| v_three_point_leaders | 3P% for players with about 10 or more estimated attempts. |

## Data quality rules (load.py)

- Required values present and numeric; team and position must exist in the lookup tables.
- Range and consistency checks listed above; duplicate player and team rows are rejected.
- A percentage of 0.0 with 0.0 attempts per game is converted to NULL, because it means "no attempts", not "0 percent".
  A percentage above 0 with 0.0 attempts is kept (attempts were made but round to 0.0 per game).
- Rejected rows are listed in data_quality_report.txt with the reason. The database constraints repeat the key rules.

## Known limits

- Per-game values are rounded, so estimated totals are approximate.
- Team points per game is an estimate rebuilt from player rows, not the official team total.
