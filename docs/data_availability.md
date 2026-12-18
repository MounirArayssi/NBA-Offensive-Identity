# Data availability

Status values: **verified** (requested and inspected), **verified with limitations**, **untested**.

## By season

| Season | Team totals + shot zones | Team tracking | Synergy | Players | Status |
|---|---|---|---|---|---|
| 2000-01 to 2012-13 | verified (29 teams until 2003-04), incl. Scoring (assisted shares) | none (tracking starts 2013-14) | team data from 2012-13 (none in 2004-05 to 2011-12) | not used | **historical context** (shot mix, corner share, pace, FT rate, OREB %) |
| 2013-14, 2014-15 | verified | verified with limitations (6-8 teams short tracked games) | verified | verified | **built** (tracking-era extension, notebooks 06-08) |
| 2015-16 to 2023-24 | verified | verified with limitations (0–17 teams short 1–3 tracked games) | verified | verified | **built** |
| 2024-25, 2025-26 | verified | **definition break**: not comparable with earlier seasons (see below) | verified | verified | **built** |

2019-20 (75 games) and 2020-21 (72 games) are COVID-shortened. Every built season passes all validation checks with 0 failures (`docs/data_quality.md`).

## 2016-17 endpoint checks (regular season, Totals)

| Data | Endpoint / parameters | Result |
|---|---|---|
| Team totals, advanced | `LeagueDashTeamStats` Base / Advanced | 30 teams, all 82 GP |
| Shot zones | `LeagueDashTeamShotLocations` By Zone | 30 teams. Zones sum to ≤ official FGA (gap up to 31) |
| Catch-and-shoot, pull-up | `LeagueDashPtStats` `CatchShoot`, `PullUpShot` | 30 teams, 82 GP |
| Drives, passing, touches/possession time | `LeagueDashPtStats` `Drives`, `Passing`, `Possessions` | 30 teams. **7 teams have 80–81 tracked games** (BKN, DAL, DEN, IND, PHX, SAS, TOR) |
| Elbow / post / paint touches | `LeagueDashPtStats` `ElbowTouch`, `PostTouch`, `PaintTouch` | 30 teams (same coverage as above) |
| Shot dashboard splits | `LeagueDashTeamPtShot` `general_range_nullable` = `Catch and Shoot`, `Pullups`, `Less Than 10 ft`; `dribble_range_nullable` | Works. `Pull Ups` and `Other` are not valid values |
| Play types (11) | `SynergyPlayTypes` T, offensive, all 11 play types | 30 teams each, 82 GP |
| Player box totals | `LeagueDashPlayerStats` with `team_id_nullable` | Per-team split works |
| Player touches / possession time | `LeagueDashPtStats` Player `Possessions` with `team_id_nullable` | Per-team split works |

## Findings that affect feature definitions

- **Catch-and-shoot + pull-up covers 96.3–99.3% of official 3PA** (median 98.4%). The rest fit neither category, so shares should use C&S + PU (tracked 3PA) as the denominator, or report the remainder.
- **The two tracking endpoints agree.** `LeagueDashPtStats` and `LeagueDashTeamPtShot` differ by at most 3 catch-and-shoot 3PA and 0 pull-up 3PA.
- **Tracking games vs. official games.** Drives, passes and touches are missing 1–2 games for 7 teams. Per-100 rates need possessions from matching games, or a documented adjustment.
- **Synergy frequency (`poss_pct`)** is play-type possessions ÷ the team's Synergy possessions. The 11 offensive types sum to 1.000 (±0.002). Synergy possessions are about 11% (8.5–14.5%) above NBA.com `POSS` (putbacks and other plays count separately), so play-type frequencies are not on the same base as `POSS`.
- **Traded players.** The league-wide `LeagueDashPlayerStats` returns one combined row labelled with the player's *last* team. With `team_id_nullable` the stats are split correctly, but the response's `team_id` column still shows the last team. Assign the team from the request parameter.
- **Player → team reconciliation (NOP, SAC):** player FGA and 3PA sum exactly to team totals, touches sum exactly, and time of possession sums within 0.3 min.
- `time_of_poss` in Totals mode is in minutes.

## Tracking-provider check (SportVU → Second Spectrum, likely 2017-18)

League averages from team tracking, per 100 tracked possessions:

| | 13-14 | 14-15 | 15-16 | 16-17 | 17-18 | 18-19 | 19-20 |
|---|---|---|---|---|---|---|---|
| C&S + pull-up / 3PA | .982 | .983 | .985 | .983 | .978 | .983 | .979 |
| C&S share of tracked 3PA | .774 | .771 | .761 | .757 | .738 | .714 | .704 |
| Drives | 35.4 | 37.3 | 38.8 | 39.7 | 42.0 | 43.5 | 45.3 |
| Passes | 309 | 312 | 310 | 304 | 304 | 292 | 285 |
| Paint touches | 27.4 | 27.2 | 26.0 | 25.1 | **23.2** | 23.3 | 21.8 |
| Post touches | 16.3 | 15.5 | 13.9 | 12.8 | 11.0 | 10.5 | 8.2 |
| Seconds / touch | 3.03 | 3.02 | 2.98 | 3.00 | 2.98 | 3.00 | 3.05 |
| Dribbles / touch | 2.31 | 2.27 | 2.24 | 2.24 | 2.19 | 2.24 | 2.28 |

No step change at 2017-18. Every series continues its existing trend. Paint touches drop faster in 2017-18 (−1.9 vs. about −1 in other years), so treat that as a possible definition change and check it again with the full panel.

## Tracking definition break in 2024-25

League per-game team tracking counts:

| | 22-23 | 23-24 | 24-25 | 25-26 |
|---|---|---|---|---|
| Drives | 46.9 | 48.2 | **70.7** | 66.4 |
| Paint touches | 21.7 | 21.3 | **29.0** | 25.0 |
| Post touches | 5.7 | 4.7 | **7.8** | 7.3 |
| Touches | 402 | 399 | **379** | 377 |
| Time of possession (min) | 21.0 | 20.5 | **16.5** | 16.2 |
| Passes | 281 | 279 | 291 | 289 |
| Catch-and-shoot 3PA | 24.3 | 24.8 | 26.1 | 26.5 |

The one-season jumps in drives, paint touches and time of possession are a change in how NBA.com tracking counts these events, not a change in play (verified below). Shot zones, play types and catch-and-shoot 3PA continue smoothly. The tracking-based core features (drives, paint touches, passes, seconds per touch, possession-time HHI) are compared within 2015-16 to 2023-24 only. Between-team spread after the break is reported separately, never pooled with earlier seasons.

### Verification (notebook 06)

- **Player level:** for players on the same team in consecutive seasons (≥ 1,000 minutes each, about 140 per pair), ball time per minute fell 21% (88% of players lower), post touches per minute rose 3.8× and paint touches 43% from 2023-24 to 2024-25. In every other pair from 2013-14 on, the median ratio stays within about 0.75-1.25. This confirms a measurement change.
- **Cause not documented.** Sony's Hawk-Eye replaced Second Spectrum as the league's optical tracking provider from 2023-24 ([ESPN](https://www.espn.com/nba/story/_/id/35818363/nba-use-hawk-eye-tracking-system-follow-players-ball), [SVG](https://www.sportsvideo.org/2023/03/09/nba-taps-sonys-hawk-eye-for-data-tracking-beginning-with-2023-24-season)), but 2022-23 → 2023-24 shows no break. No NBA.com note on a 2024-25 definition change was found.
- Also affected: catch-and-shoot share of all FGA, zero-dribble share, potential assists (+2 to +6% in 2024-25). Catch-and-shoot share of 3PA, shot zones, play types and box stats continue smoothly; their comparability across the break is assumed, not proven.

## Extra datasets (extended analysis)

| Dataset | Endpoint / parameters | Seasons collected |
|---|---|---|
| `ptshot_clock_<range>` (6) | `LeagueDashTeamPtShot` `shot_clock_range_nullable` = 24-22 … 4-0 Very Late | 2013-14 to 2025-26. Known clock covers 98.7-99.8% of FGA |
| `ptshot_dribbles_0` | `LeagueDashTeamPtShot` `dribble_range_nullable` = 0 Dribbles | 2013-14 to 2025-26 |
| `pre_all_star/`, `post_all_star/` | Team box, advanced, zones and tracking with `season_segment_nullable` | 2016-17, 2021-22, 2023-24, 2025-26 (split-half reliability) |
| `team_scoring` | `LeagueDashTeamStats` Scoring | 2000-01 to 2025-26 |

`SynergyPlayTypes` has no date or segment parameter, so play types cannot be split within a season.

## Request budget for a full season

4 team box/zone + 5 team tracking + 11 Synergy + 30 teams × 2 player datasets = 80 requests (about 2–3 minutes).
