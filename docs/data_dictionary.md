# Data dictionary

Columns of `data/processed/offensive_features_<season>.parquet`, one row per team-season.

**Role:** **core** = enters the similarity measures. **support** = kept for checks and explanation.
Core features were checked on 2015-16 → 2016-17: each must keep teams in a similar order year to year (rank r ≥ 0.5) and not duplicate another core feature (|r| < 0.75), except within the shot mix, whose rates are parts of one distribution. Correlations are across the 30 teams in 2016-17. Recheck once all seasons are built.
All features are rates or proportions of team choices (attempts, possessions, touches). Efficiency is in `team_performance_<season>.parquet` only.

Sources (all regular season, Totals): **Box** = `LeagueDashTeamStats` (Base / Advanced / Scoring), **Zones** = `LeagueDashTeamShotLocations` (By Zone), **Track** = `LeagueDashPtStats` (team or player), **Synergy** = `SynergyPlayTypes` (offensive), **Players** = `LeagueDashPlayerStats` requested per team.

## Layer 1: where teams shoot

| Feature | Role | Formula | Source | Note |
|---|---|---|---|---|
| `three_point_rate` | core | 3PA / FGA | Box | Shot mix, together with the three rates below |
| `restricted_area_rate` | core | RA FGA / FGA | Zones | |
| `paint_non_ra_rate` | core | Paint non-RA FGA / FGA | Zones | |
| `midrange_rate` | core | Midrange FGA / FGA | Zones | The four mix rates sum to about 1 (unclassified and backcourt shots are the remainder) |
| `corner_three_share` | support (core in revised) | Corner 3PA / (corner + above-the-break 3PA) | Zones | Backcourt heaves excluded. Team rank r about 0.5 year to year, but split-half r 0.69: real change, not noise |
| `above_break_three_share` | support | 1 − corner share | Zones | Complement |
| `three_pa_per_100` | support | 3PA / POSS × 100 | Box | Mixes 3PA rate with pace |
| `*_fga` zone counts, `unclassified_fga` | support | Raw counts | Zones | Unclassified = official FGA − zone total (0–33 per team) |

## Layer 2: how teams create shots

| Feature | Role | Formula | Source | Note |
|---|---|---|---|---|
| `catch_shoot_three_share` | core | C&S 3PA / (C&S + pull-up 3PA) | Track | C&S + pull-up covers about 98% of 3PA |
| `pull_up_three_share` | support | 1 − C&S share | Track | Complement |
| `drives_per_100` | core | Drives / tracked POSS × 100 | Track, Box | Tracked POSS = POSS × tracked GP / GP |
| `paint_touches_per_100` | core | Paint touches / tracked POSS × 100 | Track | Watch: faster drop in 2017-18 |
| `post_touches_per_100` | support | Post touches / tracked POSS × 100 | Track | Overlaps post-up frequency (r = 0.90) |
| `pace` | support | NBA.com possessions per 48 min | Box | Overlaps transition frequency (r = 0.77) |
| `isolation_frequency`, `pnr_ball_handler_frequency`, `pnr_roll_man_frequency`, `post_up_frequency`, `handoff_frequency`, `off_screen_frequency`, `cut_frequency`, `transition_frequency`, `spot_up_frequency` | core | Play-type POSS / total POSS of these 9 types | Synergy | Play-type mix (sums to 1). Only the final action of each possession is tagged |
| `putback_frequency`, `misc_frequency` | support | Play-type POSS / POSS of all 11 types | Synergy | Outcome-driven / catch-all |
| `synergy_poss` | support | Total Synergy possessions | Synergy | About 11% above NBA.com POSS |
| `assisted_3pm_share`, `assisted_fgm_share` | support | Assisted makes / makes | Box (Scoring) | Made shots only. r = 0.88 with C&S share (2016-17) |
| Raw counts (`catch_shoot_*`, `pull_up_*`, `drives`, `paint_touches`, `post_touches`, `*_gp`) | support | | Track | |

## Layer 3: who controls the offense

| Feature | Role | Formula | Source | Note |
|---|---|---|---|---|
| `passes_per_100` | core | Passes made / tracked POSS × 100 | Track | |
| `avg_sec_per_touch` | core | Source-defined | Track | |
| `avg_drib_per_touch` | support | Source-defined | Track | Overlaps seconds per touch (r = 0.90) |
| `fga_hhi` | core | Σ (player FGA share)² | Players | Per player-team stint. 1/HHI = effective number of shooters |
| `three_pa_hhi` | core | Σ (player 3PA share)² | Players | Borderline persistence (rank r = 0.49); kept for the 3PT question, recheck with more seasons |
| `touches_hhi` | support | Σ (player touches share)² | Track (player) | Overlaps minutes and possession-time HHI (r = 0.88) |
| `possession_time_hhi` | core | Σ (player time-of-possession share)² | Track (player) | |
| `minutes_hhi` | support | Σ (player minutes share)² | Players | Rotation depth. Overlaps FGA HHI (r = 0.80) |
| `*_top1_share`, `*_top3_share` | support | Largest / top-3 player shares | Players, Track | Easier to read than HHI. Duplicate it |
| `passes_made`, `touches`, `time_of_poss`, `passing_gp` | support | Raw totals | Track | `time_of_poss` in minutes |

## Revised five-layer framework (`src/specs.py`)

Built by `src.features.extended.panel()`, which adds the columns below to the baseline table. Evidence for each choice: `notebooks/06_feature_validation.ipynb`. Each feature appears in one layer only.

| Layer | Core features | Note |
|---|---|---|
| Shot selection | 4 zone rates, `corner_three_share` | Corner share promoted: split-half r 0.69, max overlap 0.24 |
| Shot creation | `catch_shoot_three_share`, `drives_per_100`, half-court play mix (one item) | Drives dropped in the break-free version |
| Ball movement | `passes_per_100`, `avg_sec_per_touch` | Dropped in the break-free version (2024-25 break) |
| Tempo | `pace`, `transition_frequency` | Transition only here, not in the play mix |
| Responsibility | `fga_hhi_per_minutes`, `three_pa_hhi_per_minutes`, `possession_time_hhi_per_minutes` | Ball-time version dropped in the break-free version |

## Candidate features (added in the extended analysis)

| Feature | Role | Formula | Source | Coverage | Note |
|---|---|---|---|---|---|
| `hc_<type>` (8) | core (revised) | Play-type POSS / POSS of the 8 half-court types | Synergy | 2012-13 → | The 9-type mix without transition, renormalised |
| `fga_hhi_per_minutes`, `three_pa_hhi_per_minutes`, `possession_time_hhi_per_minutes` | core (revised) | HHI / `minutes_hhi` | Players, Track | 2013-14 → | 1 = spread exactly like playing time. Minutes HHI explains 43-75% of raw HHIs, 1-5% of these |
| `catch_shoot_fga_share` | support | C&S FGA / FGA | Track | 2013-14 → | Overlaps zero-dribble share (0.77); steps up in 2024-25 |
| `catch_shoot_2pa_rate`, `pull_up_2pa_rate` | support | C&S or pull-up 2PA / FGA | Track | 2013-14 → | Overlap midrange rate (0.76, 0.86) |
| `zero_dribble_share` | support | 0-dribble FGA / FGA | `LeagueDashTeamPtShot` | 2013-14 → | Overlaps potential assists (0.88); steps up in 2024-25 |
| `potential_ast_per_100` | support | Potential assists / tracked POSS × 100 | Track | 2013-14 → | Split-half r 0.61; steps up in 2024-25 |
| `touches_per_100` | excluded | Touches / tracked POSS × 100 | Track | 2013-14 → | Identical to passes per 100 (r 1.00) |
| `early_clock_share`, `late_clock_share` | support | FGA with 24-18 / 7-0 s left ÷ FGA with a known clock | `LeagueDashTeamPtShot` | 2013-14 → | Overlap transition / pace (0.90, 0.80); rule change 2018-19 |
| `poss_used_hhi` | excluded | HHI of FGA + 0.44 FTA + TOV | Players | 2013-14 → | Identical to FGA HHI (0.99) |
| `assisted_2pm_share` | support | Assisted 2PM / 2PM | Box (Scoring) | 2000-01 → | Made shots only |
| `ft_rate` | sensitivity | FTA / FGA | Box | 2000-01 → | Execution and referees as well as style |
| `oreb_pct` | sensitivity | Offensive rebound % | Box (Advanced) | 2000-01 → | Size, effort and opponents |

`history(season)` returns the shot-selection layer plus `pace`, `ft_rate`, `oreb_pct` and assisted shares for any season from 2000-01 (no tracking or play types).

## Excluded by design

FG%, 3P%, eFG%, TS%, offensive/net rating, points per possession, Synergy PPP and percentiles, win %, offensive rebound rate, free-throw rate and turnover rate. They are driven by execution, player quality or opponents rather than style choices. Screen assists and "share of 3PA by bigs" were considered and left out (limited history or messy position data). Shot-clock splits and potential assists were collected later and kept as support (see above).
