# Research design

## Question

Have NBA teams become more **similar in how they play**: where they shoot, how they create shots, and who controls the offense?

Offense only: defensive identity is out of scope.

The question is about similarity of *style*, never quality. Two teams can play alike and get very different results, so efficiency (FG%, ratings, points per possession, wins) is stored separately and never enters a similarity measure.

## Scope

- **Main analysis:** 2015-16 to 2025-26 regular seasons, 30 teams each (330 team-seasons). It starts with the 73-win Warriors and Curry's unanimous MVP season, the baseline for "did the league copy them?"
- **Three-point context:** 3PA rate and corner share only, roughly 2000-01 onward. Kept brief: did teams align on three-point shooting after the Warriors era (2014-15 onward)?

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

## Decision rules

- **Convergence** = a sustained decline in spread or diversity over at least 3 seasons that survives the robustness checks. **Divergence** is the mirror image, and anything else is **no clear change**. All three outcomes are reported the same way.
- **Robustness checks:** leave one team out (jackknife), leave Houston out, leave one feature out, the alternative scaling, the break-free feature set, and the Hellinger distance.
- **Placebo:** add the same constant to every team's 3PA rate. Spread and diversity must not change.
- Single-season movements are treated as noise. With 30 teams, one outlier (e.g. 2016-19 Houston) can move an SD.

## Known measurement risks

- **Tracking provider:** SportVU was replaced by Second Spectrum, likely in 2017-18. League averages for 2013-14 to 2019-20 show no step change, though paint touches fall faster in 2017-18 than in neighbouring years (see `data_availability.md`).
- **Tracked games:** tracking misses 1–2 games for some teams (4–11 teams per season). Per-100 rates use possessions from tracked games only.
- **Synergy:** play types tag only the final action of a possession and use their own possession count.
- **Tracking definition break in 2024-25:** drives, paint touches and time of possession jump in one season (see `data_availability.md`). Tracking-based features are compared within 2015-16 to 2023-24 only.
- **Shortened seasons:** 2019-20 and 2020-21 (COVID). All features are rates, but game samples are smaller.
