# Findings

**Have NBA offenses become more alike?** Yes, moderately, and as part of a longer trend. Teams moved about 11-20% closer from 2015-18 to 2021-24 in every specification tested, and shot-selection diversity has been falling since about 2008, well before the Warriors era. 2015-2020 was not an unusually diverse period. The whole distribution of team-to-team distances shifted down, not just the outliers. 2023-24 was the least diverse season since at least 2000-01; 2024-26 rebounded to roughly the 2015-23 level, still below every pre-2015 era. Teams agree more on tempo, ball movement and shot location than they did; they still differ most in how they create shots in the half court.

Sections 1-5 are the original analysis (2015-16 to 2025-26, three layers) and are kept as the baseline. Section 6 extends it (history to 2000-01, tracking era from 2013-14, revised framework, sensitivity tests) and says which earlier findings changed. Section 7 is the research synthesis.

Regular seasons only. Style only: no efficiency stat enters any measure. Method: `research_design.md`. Numbers: the notebooks named in each section.

## 1. The three-point shift is a league shift, not convergence

`notebooks/00_three_point_context.ipynb`, 2000-01 to 2025-26.

| Era | League 3PA / FGA | SD across teams | IQR | CV | Rank persistence | Catch-up slope |
|---|---|---|---|---|---|---|
| 2000-09 | 20% | 4.3 pp | 5.3 pp | 0.22 | 0.64 | 0.64 |
| 2009-15 | 24% | 4.3 pp | 5.6 pp | 0.18 | 0.61 | 0.68 |
| 2015-26 | 37% | 4.2 pp | 5.2 pp | 0.12 | 0.57 | 0.62 |

- The league three-point rate rose from 17% (2000-01) to 42% (2024-25). The gap between teams stayed about 4 pp throughout. It only shrank relative to the level (the CV roughly halves).
- Teams keep their relative three-point rank about as strongly as before the Warriors era. Low-volume teams did not catch up faster.
- **Corner threes did converge:** the SD of corner share fell from about 6 pp (2000s) to about 3 pp (after 2018).

## 2. Feature by feature: mixed

`notebooks/01_feature_spread.ipynb`. Spread across teams in 2015-18 compared with 2023-26 (2021-24 for tracking features). "Narrower" or "wider" means SD, IQR and SD without the most extreme team all moved more than 10% in the same direction.

| Layer | Narrower | Wider | No clear change |
|---|---|---|---|
| Where | 3PA rate, midrange | Paint (non-RA) | Restricted area |
| How | P&R ball handler, roll man, off-screen | Spot-up | Catch-and-shoot share, drives, paint touches, isolation, post-up, handoff, cut, transition |
| Who | Passes, seconds per touch, 3PA HHI, possession-time HHI | FGA HHI | |

**Totals:** 9 narrower, 3 wider, 9 no clear change. Several narrowing play types are ones the whole league uses less: post-up frequency fell from 8.5% to 3.9%, and off-screen from 6.2% to 4.2%.

## 3. League diversity: about 10-15% lower, then a rebound

`notebooks/02_similarity.ipynb`. League diversity = the mean scaled distance over all 435 team pairs.

| Season | 15-16 | 16-17 | 17-18 | 18-19 | 19-20 | 20-21 | 21-22 | 22-23 | 23-24 | 24-25 | 25-26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Composite, main | 1.41 | 1.41 | 1.36 | 1.40 | 1.29 | 1.30 | 1.23 | 1.24 | 1.13 | - | - |
| Composite, break-free | 1.35 | 1.37 | 1.33 | 1.40 | 1.24 | 1.27 | 1.22 | 1.23 | 1.12 | 1.21 | 1.31 |

Dropping one team at a time moves a season by about ±0.05-0.12 (1 jackknife SE).

**Change from 2015-18 to the last three comparable seasons:**

| | Main | Overall-SD scale | Main without HOU | Break-free | Break-free without HOU |
|---|---|---|---|---|---|
| Where | -15% | -13% | -11% | -16% | -11% |
| How | -12% | -12% | -10% | -10% | -8% |
| Who | -16% | -15% | -13% | -4% | -6% |
| **Composite** | **-14%** | **-13%** | **-11%** | **-10%** | **-8%** |

- **The decline holds up under the robustness checks:**
  - leaving out any single feature gives -12% to -16%;
  - a scale-free Hellinger distance gives -18% for the shot mix and -7% for the play-type mix;
  - the placebo check passes: adding 10 pp of threes to every team leaves diversity unchanged.
- **Against the pre-set decision rules this is a partial result:**
  - diversity declined across several seasons through 2023-24;
  - 2024-25 and 2025-26 climb back toward early levels, so the decline is not sustained to the end of the period.
- **The Who layer is the weakest result.** Most of its decline comes from tracking features (passes, seconds per touch, possession time) that cannot be followed past 2023-24. Without them it falls only 4%.

## 4. Teams: the outliers shrank the most

`notebooks/03_team_results.ipynb` (break-free feature set; team rankings agree with the main set at r = 0.92).

| | Most distinctive team | Its distance | Most typical team's distance |
|---|---|---|---|
| 2015-20 | GSW, GSW, HOU, HOU, HOU | 1.98-2.47 | 1.01-1.12 |
| 2021-26 | CHI, GSW, GSW, BOS, HOU | 1.53-1.68 | 0.92-1.04 |

- **The most distinctive offenses shrank the most, but they are not the main source of the decline** (see section 5.2): removing them leaves most of it in place.
- **2018-19 Houston is the most distinctive offense of the period (2.47):**
  - the highest 3PA rate (99th percentile of all 330 team-seasons) and the lowest midrange rate (1st);
  - the most isolation (100th) and the fewest catch-and-shoot threes (0th);
  - shots concentrated in one player (98th).
- **2015-16 Golden State:** cuts and off-screen actions at the 99th percentile, P&R ball handling at the 1st, and threes concentrated in two shooters (100th).
  - **By 2025-26 the Warriors' profile changed:** 3PA rate at the 98th percentile, almost no rim or midrange shots (7th and 8th), and shots spread across the roster (4th). Cuts remain their signature (96th).
- **Franchises also change less from year to year:** the average distance to their own previous season fell from 0.95 (2017-20) to 0.83 (2021-24), and is 0.88 in 2024-26.
- **The largest one-season changes match real roster breaks:**
  - Houston 2020-21 (Harden traded);
  - Golden State 2019-20 (Curry and Thompson injured);
  - Brooklyn 2016-17 (new coach and roster).
- **Closest pairs are recent:** 4 of the 5 closest team pairs of the period come from 2021-24 (for example ATL-NYK 2023-24).

## 5. Follow-up questions

`notebooks/04_follow_ups.ipynb`. Break-free feature set, fixed scales. Offensive rating and win % are used only after style distances are computed, never inside them.

### 5.1 The 2023-24 to 2025-26 rebound

Composite diversity: 1.12 (2023-24), 1.21 (2024-25), 1.31 (2025-26).

- **Against 2023-24,** most of the rise is the shot mix returning to normal. 2023-24 is unusually compressed on all four shot-location rates at once; the official 3PA rate shows it too, so it is not a shot-zone artifact.
- **Against the 2021-23 average,** the genuine increase comes from:
  - spot-up frequency (the largest single contributor);
  - restricted-area rate;
  - shot concentration (FGA and 3PA HHI);
  - transition frequency and catch-and-shoot share.
- **Teams:** Houston, Chicago, Memphis and Miami add the most diversity in 2025-26. Houston's distinctiveness rose the most (+0.69 from 2023-24).
- **Not a reversal yet:** two seasons, with a 2023-24 starting point that is itself an outlier.

### 5.2 Convergence is not mainly an outlier story

Mean pair distance after removing each season's most distinctive teams (fixed scales):

| Change from 2015-18 | All teams | Without top 1 | Without top 3 | Without top 5 |
|---|---|---|---|---|
| to 2021-24 | -12% | -10% | -10% | -10% |
| to 2023-26 | -10% | -9% | -8% | -8% |

| Pair distance, 2015-18 to 2021-24 | Lower quartile | Median | Upper quartile | 90th percentile | Maximum |
|---|---|---|---|---|---|
| Change | -10% | -12% | -10% | -15% | -20% |

- **Ordinary pairs of teams got closer too.** Removing the five most distinctive teams each season leaves about four-fifths of the decline.
- **The upper tail shrank most.** This replaces the earlier reading that the decline was mostly the extremes returning to the pack.

### 5.3 Uniqueness

Uniqueness = a team's mean distance to its 3 nearest teams of the same season.

- **Close to distinctiveness but not the same** (Spearman 0.87).
- **Same trend:** it fell 14% from 2015-18 to 2021-24 and is 13% lower in 2023-26, with almost identical results for 1, 5 or 10 neighbours.
- **Most unique:** the 2016-20 Rockets and 2015-19 Warriors, the 2018-19 Spurs (midrange-heavy), and the 2015-16 Bucks.
  - The Bucks rank 9th on uniqueness but only 21st on distinctiveness: no team resembled them, yet they were not far from the league overall.
- **Distinctive but not unique:** teams with a close twin, such as 2016-17 Denver and Philadelphia.

### 5.4 Uniqueness and results

| | Spearman rho with relative ORtg | with win % |
|---|---|---|
| Uniqueness | 0.15 (p = 0.008) | 0.08 (p = 0.14) |
| Uniqueness, without GSW and HOU | 0.09 (p = 0.11) | 0.03 (p = 0.58) |
| Distinctiveness | 0.06 (p = 0.28) | -0.01 (p = 0.82) |

- **Weak link, mostly two franchises:** the most unique quarter of team-seasons averages +0.8 relative ORtg, against -0.2 to -0.3 for the other quarters. That gap comes mostly from Golden State and Houston, whose unique offenses were also built around elite players.
- **No greater variation:** unique offenses do not show more variable results (Levene p = 0.26 for ORtg, 0.16 for win %).
- **Most unique and successful:** 2015-16 and 2016-17 Warriors (+7.9, +6.6), 2017-18 Rockets (+6.3).
- **Most unique and unsuccessful:** 2021-22 Thunder (-7.6), 2020-21 Magic (-7.1), 2015-16 Lakers (-4.9), 2020-21 Rockets (-4.7).
- **Caveat:** p-values are descriptive, because franchises repeat across seasons.

### 5.5 Did the league move toward the Warriors and Rockets?

Distance from the league-average profile to a fixed past team:

| | Target season | 2023-26 |
|---|---|---|
| 2015-16 Warriors | 1.94 | 2.72 |
| 2018-19 Rockets | 2.26 (2.57 in 2015-16) | 2.23 |

- **Warriors:** the league passed them on three-point rate and approached them on transition and catch-and-shoot share. It moved away on cuts, off-screen actions and concentrated shooting, so overall it is further from the 2015-16 Warriors than it was then.
- **Rockets:** the league moved toward their profile before 2018-19. Since then the distance is flat: gaps closed on three-point and midrange rates, but opened on spot-up and transition, and Houston's isolation volume was never approached.
- **Not evidence of imitation:**
  - Across all 30 teams of each target season, the league moved relatively toward whichever teams shot more threes (Spearman -0.56).
  - Movement toward a team's profile is consistent with the general three-point trend.
  - These data cannot show deliberate copying.

### 5.6 Similar style, different results

- **Clearest cases:** among the closest 5% of team pairs (distance at most 0.75), 2023-24 Indiana (a top-two offense) matched Portland, Charlotte, San Antonio and Washington, 10-13 points apart in offensive rating. 2016-17 Denver and Philadelphia were 9.5 apart.
- **Weak overall link:** across all 4,785 pairs, more similar style goes with only slightly more similar results (Spearman 0.17 for ORtg, 0.16 for win %). The median ORtg gap is 2.7 for the closest fifth of pairs and 4.3 for the farthest.
- **Supports keeping style and effectiveness separate:** the same style produces very different results.

## 6. Extended analysis

### 6.1 Historical baseline, 2000-01 to 2025-26

`notebooks/05_historical_diversity.ipynb`. Only features with consistent definitions since 2000-01: shot mix (four zone rates), corner share of 3PA (H1), plus pace (H2), plus free-throw rate, offensive rebound % and assisted share (H3, sensitivity only). Fixed scales over all 26 seasons; index 100 = 2000-01 to 2014-15 mean.

| Era | H1 shot selection | H2 + pace | H3 + box | H1 Hellinger | H1 relative |
|---|---|---|---|---|---|
| 2000-05 | 102 | 97 | 98 | 103 | 105 |
| 2005-10 | 102 | 108 | 106 | 105 | 103 |
| 2010-15 | 96 | 95 | 96 | 92 | 92 |
| 2015-20 | 91 | 91 | 92 | 86 | 93 |
| 2020-23 | 86 | 81 | 82 | 75 | 81 |
| 2023-24 | 63 | 70 | 74 | 59 | 65 |
| 2024-26 | 84 | 86 | 90 | 74 | 81 |

- **The decline predates the Warriors.** Diversity peaked in 2005-10 and has fallen in each five-year window since.
- **2015-2020 was not unusually diverse:** it sits below every earlier window, and its seasons rank 7th to 23rd of 26.
- **2023-24 is the least diverse season of the 26** in every specification. The whole distribution of pair distances compressed (median pair 0.85 vs about 1.1-1.4 in other eras).
- **2024-26 is a partial return:** back to roughly the 2015-23 level, still below every pre-2015 window.
- **Not only compression toward zero:** the relative specification (Aitchison distance on the shot mix, log corner share) follows the same path.
- **What drove it:** corner share (SD across teams 6.1 → 3.1 pp) and midrange (4.6 → 2.6 pp) narrowed most. The 3PA-rate gap stayed about 4-4.7 pp through 2020-23, dipped to 2.9 pp in 2023-24 and returned to 3.9 pp in 2024-26. Relative midrange differences *grew*.
- **Modern extremes are milder:** the most distinctive team-seasons since 2000 (shot mix + pace) are the 2006-10 Warriors, 2007-08 Nuggets, 2008-09 Pistons and 2005-06 Suns. 2016-17 Houston ranks 9th, and no team since 2020-21 exceeds 1.97.
- 29 teams before 2004-05 (406 pairs) and the shortened 2011-12, 2019-20 and 2020-21 seasons change sample sizes, not units; none of them stands out.

### 6.2 Tracking era from 2013-14, and the 2024-25 break

`notebooks/06_feature_validation.ipynb`.

- **2013-14 and 2014-15 are usable.** Synergy team play types start in 2012-13 and tracking in 2013-14. Both seasons pass every build check, and the tracking series continue smoothly into 2015-16.
- **The 2024-25 break is a measurement change.** For the same players on the same team in consecutive seasons, ball time per minute fell 21% (88% of players lower), post touches per minute rose 3.8× and paint touches 43% in 2024-25. No other season pair moves more than about 25% on any of these. League play cannot move almost every player the same way at once.
- **Its cause is not documented.** Public reporting says Sony's Hawk-Eye replaced Second Spectrum as league tracking provider from 2023-24 ([ESPN](https://www.espn.com/nba/story/_/id/35818363/nba-use-hawk-eye-tracking-system-follow-players-ball), [SVG](https://www.sportsvideo.org/2023/03/09/nba-taps-sonys-hawk-eye-for-data-tracking-beginning-with-2023-24-season)), one season before the break appears on NBA.com. 2023-24 shows no break in these series. The break is treated as an undocumented definition change; comparability of the "unaffected" tracking features (catch-and-shoot share) is an assumption, not a proof.
- Catch-and-shoot share of *all* FGA, zero-dribble share and potential assists also step up in 2024-25 (+2 to +6%) and are treated as affected.

### 6.3 Feature review

`notebooks/06_feature_validation.ipynb`. Split-half reliability = correlation between pre- and post-All-Star values (about 55 and 26 games) in four seasons.

- **Core features are reliable within a season:** split-half r 0.69-0.84 for every one tested (0.81-0.91 for a full season, Spearman-Brown). Low year-to-year persistence therefore mostly reflects real change, not noise.
- **Corner share** (previously support because of low persistence) has split-half r 0.69 and almost no overlap with other features (max |r| 0.24). It now enters the revised framework.
- **Concentration is mostly rotation depth.** Minutes concentration explains 75% of the variance of FGA HHI, 46% of 3PA HHI and 43% of ball-time HHI. Dividing by minutes HHI removes that (R² 0.01-0.05) and makes the measures more persistent. Possessions-used HHI is identical to FGA HHI (r 0.99).
- **Tempo** (pace, transition) overlaps the shot-clock shares (r 0.80-0.90); the shot-clock data also has rule and recording discontinuities (offensive-rebound reset to 14 from 2018-19, a 2015-16 late-clock spike), so it stays supporting.
- **Declining play types:** post-up and off-screen spreads fell in absolute terms only because the league abandoned them; in relative terms post-up differences grew 14%. Transition is a genuine relative convergence (usage +28%, relative spread −36%).
- Touches per 100 duplicates passes per 100 (r 1.00); potential assists and zero-dribble share duplicate each other (0.88).
- **Play-by-play data was not collected.** Possession duration and early offense are covered by pace, transition and shot-clock shares within the limits above, and play-by-play cannot recover screens, spacing or off-ball movement either.

### 6.4 Revised framework and sensitivity

`notebooks/07_framework_sensitivity.ipynb`, `src/specs.py`. Revised five layers: shot selection (4 zone rates + corner share), shot creation (catch-and-shoot 3PA share, drives, half-court play mix as one item), ball movement (passes, seconds per touch), tempo (pace, transition), responsibility (FGA, 3PA and ball-time concentration relative to minutes). Each specification is indexed to its own 2015-18 mean.

| Specification | 2013-15 | 2021-24 | 2023-24 | 2024-26 |
|---|---|---|---|---|
| S1 original, all core features | 102 | 86 | 81 | |
| S2 original break-free, 2015-24 | | 89 | 84 | |
| S3 original break-free, 2015-26 | | 88 | 83 | 93 |
| S4 revised, 2013-24 | 101 | 82 | 80 | |
| S5 revised break-free, 2013-26 | 100 | 83 | 80 | 90 |
| S4 variants (11): weights, distances, relative, scaling, FT/OREB | 99-102 | 80-85 | 78-84 | |

- **The decline survives every specification:** 2021-24 is 80-89% of 2015-18. Dropping any one franchise from every season leaves −11% to −16% (S1) and −15% to −19% (S5).
- **The size depends on the framework:** about −11% to −14% for the original, −15% to −20% for the revised. The revised framework gives tempo and ball movement their own layers, and those converged most.
- **By dimension (S4, 2015-18 to 2021-24):** ball movement −25%, tempo −23%, shot selection −19% (−12% without 2023-24), responsibility −18%, half-court shot creation −7%.
- **2024-26:** shot selection, tempo and shot creation rebound (2025-26 creation index 110, above 2015-18); responsibility keeps converging (75-76).

### 6.5 Teams and case studies

`notebooks/08_final_case_studies.ipynb` (revised break-free framework, 2013-26).

- **The same offenses are the extremes in every framework:** 2018-19 Houston, the 2015-19 Warriors (four of the six most distinctive team-seasons) and 2019-20 Houston.
- **Ordinary teams moved closer to their league too:** the median team's distance from its own league average fell from 0.95 (2013-17) to 0.85 (2021-26).
- **Franchises change less year to year,** in absolute terms (0.90-0.99 → 0.78-0.88) and relative to league movement (0.84-0.95 → 0.75-0.85).
- **Uniqueness and results:** Spearman 0.18 with relative ORtg (95% interval resampling whole franchises 0.03 to 0.32), 0.13 with win % (−0.01 to 0.27). Without Golden State and Houston: 0.12 and 0.08. Shot creation is the only layer with a consistent link (0.22). Unique offenses do not have more variable results (Levene p 0.67).
- **Case studies:**
  - *2018-19 Houston:* isolation 4.5 SD above the league, three-point rate +3.3 SD, catch-and-shoot share −3.6 SD, shots far more concentrated than minutes. Nearest neighbours that season were 1.5-1.8 away; nearest relative profile in any season, 2022-23 Dallas.
  - *Golden State 2013-26:* the most distinctive team in 2014-18 and again in 2022-23. Off-screen and cutting volume lasted through 2021-22; by 2025-26 it had softened and the concentrated three-point volume was gone.
  - *2023-24 Indiana:* closest to Washington and San Antonio (distance 0.66-0.71), offenses 10-11 points worse. Indiana's eFG% was 4-5 points higher and it turned the ball over less.
  - *2025-26 Miami:* the offense behind the latest rebound. Almost no pick-and-roll or handoffs, spot-ups +3.6 SD, many drives, high pace. Only close relative in 2013-26: 2024-25 Memphis.
  - *2020-21 Washington:* fast, few threes, many paint and midrange shots, highly concentrated (Westbrook, Beal); a below-average offense.

### 6.6 Closest pairs of team-seasons, 2013-26

`src/pairs.py`, exported by `src/viz/data.py` (`16_*.csv`). All 390 team-seasons compared with each other, across seasons too, excluding pairs from the same franchise: 73,515 pairs. Revised break-free framework (S5), fixed scales. *Absolute* compares raw tendencies; *relative* compares each team's gap from its own season's league average. Results are joined after the distances.

| Scale | Closest pairs (distance) | Typical pair |
|---|---|---|
| Absolute | DET / LAC 2022-23 (0.408); ATL 2013-14 / SAC 2016-17 (0.416); TOR 2020-21 / PHI 2024-25 (0.435); OKC 2019-20 / ATL 2020-21 (0.436); LAL 2020-21 / DET 2021-22 (0.447) | 1.48 |
| Relative | PHX 2018-19 / DET 2023-24 (0.286); PHX 2018-19 / ORL 2025-26 (0.359); BOS 2021-22 / LAL 2024-25 (0.363); DET 2021-22 / NOP 2023-24 (0.364); NYK 2016-17 / PHX 2023-24 (0.372) | 1.21 |

- **Closest from different seasons (absolute): 2013-14 Atlanta and 2016-17 Sacramento, 0.416.**
  - Nearly identical raw profiles: three-point rate 31.6% vs 29.1%, midrange 22.2% vs 22.5%, catch-and-shoot share of threes 81% vs 80%, P&R ball handler 18.6% vs 18.0% of half-court possessions, cuts 11.7% vs 11.4%, pace 95.4 vs 95.4, both spreading shots widely. Main difference: Atlanta used the roll man more (11.3% vs 9.1%) and took more corner threes.
  - **Not similar relative to their leagues (#9,144).** Atlanta was 1.3 SD above its league in three-point rate and 1.1 SD below in midrange; Sacramento was below its league in threes and at the league average in midrange. The same offense was ahead of the curve in 2013-14 and behind it in 2016-17.
  - Results: Atlanta 38-44, ORtg −0.8 vs league (first season under Mike Budenholzer; Al Horford missed most of it, and the Hawks made the playoffs as an 8 seed). Sacramento 32-50, −1.6 (first season under Dave Joerger; DeMarcus Cousins traded in February).
- **Closest relative pair: 2018-19 Phoenix and 2023-24 Detroit, 0.286,** clearly ahead of #2 (0.359). Both ran far more ball-handler pick-and-roll than their leagues (+1.4 and +1.9 SD), took fewer threes, fewer isolations and post-ups. Both were among the worst offenses and records of the period: Phoenix 19-63 (ORtg −4.4), Detroit 14-68 (−5.5). Absolute rank #90.
- **Caveat: the closest pairs are mostly typical offenses.** 2018-19 Phoenix is the closest of all 390 team-seasons to its own league average (0.46; median 0.85), and both Detroits and the 2022-23 Clippers are in the closest 5%. Teams near the centre are near many others. The pairs above are still much closer than their distances to the centre imply if their deviations were unrelated (about 0.7 for Phoenix and Detroit), so they share direction, not just blandness. Atlanta 2013-14 is an ordinary distance from its league (57th percentile), so that pair is not a centre effect.
- **Robustness** (rank among all pairs; S1 and S4 only to 2023-24, 52,635 pairs):

| Specification | ATL 13-14 / SAC 16-17, absolute | DET / LAC 2022-23, absolute | PHX 18-19 / DET 23-24, relative |
|---|---|---|---|
| S5 main | 2 | 1 | 1 |
| S5, Hellinger play mix | 1 | 2 | 1 |
| S5, equal feature weights | 6 | 7 | 1 |
| S5, scaled on 2015-18 | 1 | 2 | 1 |
| Original break-free (S3) | 844 (top 1.1%) | 13 | 167 (top 0.2%) |
| Original full (S1) | 79 | 74 | 44 |
| Revised full (S4) | 7 | 362 | 1,670 (top 3%) |

  Within the revised framework the leaders are stable. The original framework weights concentration and catch-and-shoot differently and demotes Atlanta / Sacramento; adding the ball-movement and drive features (S4) demotes Phoenix / Detroit. No pair is "the" closest across every framework.
- **Recommended for the article:** Atlanta 2013-14 / Sacramento 2016-17 (chart 16). It is a genuine match rather than two average teams, robust within the final framework, and it illustrates the article's central distinction: the same offense can be early in one season and late in another, because the league moved around it.

### 6.7 Earlier findings: what held and what changed

| Earlier finding | Status |
|---|---|
| Diversity fell about 10-15% to 2023-24 | **Held**, and larger (15-20%) in the revised framework |
| Ordinary teams converged, not only outliers | **Held** (pair-distance quantiles, median team's distance to league average) |
| Removing top teams keeps most of the decline | **Held**; also holds removing any franchise from all seasons |
| Rebound in 2024-26 from an unusually compressed 2023-24 | **Held**; 2023-24 is the least diverse of 26 seasons. Rebound is partial |
| Uniqueness declined | **Held** |
| Little evidence uniqueness helps | **Refined:** a weak positive association with offensive rating (0.18), mainly through shot creation and partly Golden State and Houston; none with variability |
| League moved away from 2015-16 Warriors, toward parts of Houston's shot profile | Not re-tested; unchanged |
| Similar style, different results | **Held**; the gap is mostly shooting efficiency |
| Tracking break in 2024-25 | **Verified** as a measurement change at player level; cause undocumented and one season later than the provider change |
| (implicit) Convergence is a post-Warriors phenomenon | **Changed:** it started around 2008-10; 2015-20 was not unusually diverse |

## 7. Research synthesis

Evidence classes: **Strong** (robust to every specification tested), **Moderate** (direction consistent, size specification-dependent), **Inconclusive**, **Unsupported**.

| # | Question | Answer | Evidence |
|---|---|---|---|
| 1 | Have offenses become more similar? | Yes: 11-20% less diverse in 2021-24 than 2015-18 | Strong (direction), Moderate (size) |
| 2 | More similar than before the Warriors era? | Shot selection: yes, 2024-26 is below every pre-2015 window. Full framework: 2024-26 at 90-93 vs 100-102 in 2013-15, but only two pre-Warriors seasons and a tracking break | Strong for shot selection; Moderate overall |
| 3 | Strongest convergence? | Ball movement and tempo, then shot location (corner share, midrange) and responsibility | Moderate (ball movement only measurable to 2023-24) |
| 4 | Which differences remain? | Half-court shot creation (play-type mix), relative midrange and post-up use, extreme individual teams (Miami 2025-26) | Moderate |
| 5 | Was 2015-2020 unusually diverse? | No: below every earlier window in shot selection, level with 2013-15 in the full framework | Strong (that it was not) |
| 6 | What explains the rebound? | Shot selection normalising after an unusually compressed 2023-24, plus new shot-creation and tempo outliers (Miami, Memphis). Responsibility kept converging | Moderate for the decomposition; Inconclusive whether it lasts (two seasons) |
| 7 | Did the league adopt Golden State's or Houston's identity? | Selected elements only: three-point volume, not the Warriors' movement or Houston's isolation. Imitation cannot be shown | Moderate (movement); Unsupported (imitation) |
| 8 | Does uniqueness help? | Weak positive association with offensive rating, mostly shot creation and partly two franchises; no effect on spread of results | Inconclusive |
| 9 | Sensitivity to method? | Direction robust to features, weights, distances, scaling and outliers; size −11% to −20% | Strong |
| 10 | What can't the data show? | Screens, spacing, off-ball movement, actions before the final one, defensive context, and why teams changed | — |

**Strongest findings for the article**

1. The league shifted to threes, but the gap between teams in three-point rate stayed about 4 points for two decades (section 1).
2. Teams have been getting more alike since around 2008; the Warriors era sits on an existing trend rather than starting it (6.1).
3. 2023-24 was the most homogeneous offensive season since at least 2000-01, and 2024-26 partly bounced back (6.1, 6.4).
4. Convergence is broad: the typical pair of teams moved closer, not just the outliers disappearing (4, 5.2, 6.5).
5. Teams converged most on tempo and ball movement and least on half-court shot creation (6.4).
6. Style and results are largely separate: unique offenses are not reliably better, and near-identical offenses differ by 10+ points of offensive rating (5.4, 5.6, 6.5).
7. The 2015-19 Warriors and 2018-19 Rockets were outliers few teams resembled afterwards; the league took their three-point volume, not their identities (5.5, 6.5).

**Recommended visualisations**

| # | Chart | Statistics shown |
|---|---|---|
| 1 | League 3PA rate vs team spread, 2000-26 (two stacked panels, one axis each) | League mean 3PA/FGA; SD across teams in pp |
| 2 | Diversity index 2000-26 | H1 and H2 index (2000-15 = 100), 3-season means, 2015-16 marked |
| 3 | Pair-distance distribution by era | p10, p25, median, p75, p90 of H1 pair distances per era |
| 4 | Convergence by dimension | S4/S5 layer indices 2013-26 as small multiples, 2024-25 break marked |
| 5 | Robustness | 2021-24 index for every specification and variant, with leave-one-franchise-out range |
| 6 | Two outlier profiles | 2018-19 Houston and 2015-16 Golden State, feature z-scores vs their season |
| 7 | Uniqueness vs relative ORtg | Scatter of 390 team-seasons, Golden State and Houston highlighted, ρ and interval |
| 8 | Same style, different results | 2023-24 Indiana vs Washington and San Antonio: layer distances and four factors |

This was the initial plan. The final charts are the PNGs in `figures/` (`01`-`17`), listed in the README; the numbers behind each one are rebuilt by `python -m src.viz`.

**Main article vs methodology appendix**

- *Article:* findings 1-7, charts 1-4, 6-8, the case studies, and the limits in item 10.
- *Appendix:* fixed scaling and distance definitions, the original vs revised framework, chart 5 and the sensitivity table, split-half reliability, minutes-relative concentration, the tracking-break evidence, relative vs absolute distances, franchise-resampled intervals.

## Limitations

- **Tracking definitions change in 2024-25** (verified at player level, cause undocumented; 6.2). Affected tracking features are compared within 2013-14 to 2023-24 only, and comparability of the rest is assumed.
- **History before 2013-14 covers shot location, corner share and pace only:** no play types or tracking exist, so "more alike than in the 2000s" refers to where and how fast teams shot.
- **Synergy play types tag only the final action of a possession,** so a pick-and-roll that ends in a kick-out three counts as spot-up.
- **Small samples:** with 30 teams, single seasons (for example the 2023-24 dip) and single teams (Houston) can move the results. Trends over several seasons matter more than any one year.
- **Shortened seasons:** 2019-20 and 2020-21 were shortened by COVID. All features are rates, but samples are smaller.
- **Concentration reflects personnel:** most of raw HHI is rotation depth; the revised framework divides it out, but stars and injuries still drive who takes the shots.
- **Descriptive only:** nothing here says *why* teams converged (copying, rule changes, analytics, player development).
