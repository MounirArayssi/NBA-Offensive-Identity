# Research design

## Question

Have NBA teams become more **similar in how they play**: where they shoot, how they create shots, and who controls the offense?

Offense only: defensive identity is out of scope.

The question is about similarity of *style*, never quality. Two teams can play alike and get very different results, so efficiency (FG%, ratings, points per possession, wins) is stored separately and never enters a similarity measure.

## Scope

- **Main analysis:** 2015-16 to 2025-26 regular seasons, 30 teams each (330 team-seasons). It starts with the 73-win Warriors and Curry's unanimous MVP season, the baseline for "did the league copy them?"
- **Tracking-era extension:** 2013-14 and 2014-15 (first seasons with both tracking and Synergy team data), used in notebooks 06-08.
- **Historical context:** shot location, corner share and pace from 2000-01 (notebooks 00 and 05).

## Unit of comparison

The team. Similarity is always measured between teams within a season: how far each team sits from the others. League averages are only a reference line for the league shift; they never answer the convergence question on their own.

## Key distinction

A **league shift** (every team takes more threes) is not **convergence** (teams get closer to each other). All similarity measures use one fixed scale shared by every season and are never standardized within a season, so an across-the-board shift leaves them unchanged.

## Analysis plan (fixed before collecting the remaining seasons)

1. **Per-feature spread across teams by season.** For each core feature (see `data_dictionary.md`): SD and IQR of the 30 team values, and the SD with the most extreme team left out. These are reported first because they are transparent.
2. **Three-point context**, 2000-01 onward:
   - *Spread:* does the SD / IQR of 3PA rate across teams shrink?
   - *Catch-up:* is a team's 3PA rate negatively related to its change the following season (low-volume teams catching up)?
   - *Identity persistence:* the year-to-year rank correlation of team 3PA rates.
3. **Layer similarity** (`src/similarity.py`, `notebooks/02_similarity.ipynb`).
   - *Scale:* each core feature is divided by one constant for the whole period, its pooled within-season SD. Alternative: SD over all team-seasons.
   - *Distance:* root-mean-square of the scaled differences between two teams within a layer, so layers with more features are not weighted more. Scale-free check: Hellinger distance on the shot mix and the play-type mix.
   - *League diversity* per season = mean distance over all 435 team pairs. Uncertainty: jackknife over teams (drop one team at a time, scales fixed).
   - *Main* version: all core features, 2015-16 to 2023-24. *Break-free* version: drops the 5 tracking features affected by the 2024-25 change and runs to 2025-26.
4. **Composite score** = the average of the three layer distances, used as a summary only. It has to agree with steps 1 and 3 to be reported.
5. **Team-level results** (`notebooks/03_team_results.ipynb`, break-free feature set): distinctiveness (a team's mean distance to the other teams of its season), closest pairs, franchise change (distance to the team's own previous season), and radar profiles with each axis as a percentile among all team-seasons.

6. **Follow-up questions** (`notebooks/04_follow_ups.ipynb`, break-free set, fixed scales):
   - *Rebound decomposition:* the mean squared pair distance of a layer equals 2 × the sum of its scaled feature variances ÷ the number of features, so the change splits exactly by feature. Team contributions: change in distinctiveness, and the drop in diversity when a team is removed.
   - *Outlier test:* diversity recomputed after removing each season's 1, 3 and 5 most distinctive teams (scales unchanged), plus the quartiles, 90th percentile and maximum of pair distances.
   - *Uniqueness:* mean distance to a team's k nearest teams of the same season (k = 3; checked with 1, 5 and 10).
   - *Performance:* offensive rating relative to the season mean and win %, kept as separate outcomes and used only after distances are computed. Spearman correlations for level and absolute deviation, and a Levene test across uniqueness quartiles. Team-seasons are not independent (franchises repeat), so p-values are descriptive.
   - *Movement toward past teams:* distance from each season's league-average profile to a fixed past team, compared with the same change for every team of that season. This can show stylistic movement, never imitation.
   - *Similar style, different results:* the closest 5% of pairs ranked by their gap in relative offensive rating.

7. **Extended analysis** (notebooks 05-08), added after the baseline results; the original specification is kept as the benchmark.
   - *Historical baseline* (05): shot mix + corner share (H1), + pace (H2), + FT rate, OREB %, assisted share (H3, sensitivity only), 2000-01 to 2025-26. One feature set per specification, fixed scales over all 26 seasons, index 100 = 2000-15 mean, 3-season rolling means. Shot mix also as one Hellinger item and as an Aitchison (relative) item.
   - *Feature validation* (06): player-level test of the 2024-25 break (same player, same team, consecutive seasons, ≥ 1,000 minutes each); split-half reliability from pre/post All-Star splits in 2016-17, 2021-22, 2023-24 and 2025-26; year-to-year persistence; overlap with existing features; minutes concentration inside the HHIs; absolute vs log spread of play types.
   - *Framework sensitivity* (07): original (S1-S3) and revised five-layer (S4-S5, `src/specs.py`) specifications, each indexed to its own 2015-18 mean and compared over identical windows (2013-15, 2021-24, 2023-24, 2024-26). Variants: equal feature weights, play mix as separate features / Hellinger, shot mix Hellinger, relative (Aitchison + logs), raw HHIs, no corner share, + FT rate and OREB %, scaling constants from 2013-16 or 2021-24. Leave one franchise out of every season.
   - *Teams* (08): distinctiveness and uniqueness on S5; cross-era profiles absolute and centred on each season's league average, excluding the same franchise; franchise change absolute and relative to league movement; style-performance Spearman correlations with 95% intervals from resampling whole franchises (2,000 draws), all tested pairings reported; five case studies chosen from the results (the two most distinctive offenses, the most similar pair with different results, the main driver of the rebound, a distinctive weak offense).
   - Play-by-play was judged unnecessary: possession duration and early offense are approximated by pace, transition and shot-clock shares, and play-by-play cannot recover screens or off-ball movement.

## Decision rules

- **Convergence** = a sustained decline in spread or diversity over at least 3 seasons that survives the robustness checks. **Divergence** is the mirror image, and anything else is **no clear change**. All three outcomes are reported the same way.
- **Robustness checks:** leave one team out (jackknife), leave Houston out, leave one feature out, the alternative scaling, the break-free feature set, and the Hellinger distance.
- **Placebo:** add the same constant to every team's 3PA rate. Spread and diversity must not change.
- Single-season movements are treated as noise. With 30 teams, one outlier (e.g. 2016-19 Houston) can move an SD.

## Known measurement risks

- **Tracking provider:** SportVU was replaced by Second Spectrum, likely in 2017-18. League averages for 2013-14 to 2019-20 show no step change, though paint touches fall faster in 2017-18 than in neighbouring years (see `data_availability.md`).
- **Tracked games:** tracking misses 1–2 games for some teams (4–11 teams per season). Per-100 rates use possessions from tracked games only.
- **Synergy:** play types tag only the final action of a possession and use their own possession count.
- **Tracking definition break in 2024-25:** verified at player level as a measurement change; cause undocumented (Hawk-Eye replaced Second Spectrum from 2023-24, one season earlier). Affected features are compared within 2013-14 to 2023-24 only (see `data_availability.md`).
- **Shortened seasons:** 2019-20 and 2020-21 (COVID). All features are rates, but game samples are smaller.
