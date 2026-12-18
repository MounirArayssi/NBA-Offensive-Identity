# Are NBA Teams Becoming More Alike?

**Investigating the evolution of offensive identity in the modern NBA.**

![Measuring offensive identity](figures/17_measuring_offensive_identity.png)

## Article

📖 **[Read the article](https://mounirarayssi.substack.com/p/are-nba-teams-becoming-more-alike)**

## Background

After the Golden State Warriors' 2014-15 and 2015-16 seasons, the NBA shifted sharply toward
three-point shooting, and it is often said that teams have lost their offensive identities and all
play the same way.

But a change in **league-wide tendencies** is not the same as less **diversity between teams**. If
every team raised its three-point rate by 10 percentage points, the league would look different, but
the gaps between teams would be unchanged. This project measures the second thing: how far apart
NBA offenses are from each other, season by season.

> **Research question:** have NBA teams become more similar in where they shoot, how they create
> shots, and who controls their offenses?

The project measures **style only**. Shooting percentages, offensive rating and win percentage never
enter the similarity measure; they are joined afterwards to ask whether style and results are related.

## Key findings

1. **The three-point shift is a league shift, not convergence.** The league's three-point rate went
   from 17% (2000-01) to 42% (2024-25), but the gap between teams stayed about 4 percentage points.
2. **Teams did get more alike**, by about 11-20% from 2015-18 to 2021-24 in every specification
   tested, and shot selection has been converging since around 2008, before the Warriors era.
3. **2023-24 was the most homogeneous season since at least 2000-01.** 2024-26 partly rebounded,
   but stays below every pre-2015 era.
4. **Convergence is broad:** the typical pair of teams moved closer, not just the outliers.
5. **Tempo and ball movement converged most** (about −22% and −25%); **half-court shot creation
   least** (about −7%). That is where teams still differ most.
6. **Style and results are largely separate.** Unique offenses are not reliably better, and
   near-identical offenses can finish 10+ points apart in offensive rating.
7. **The league took the Warriors' and Rockets' three-point volume, not their identities.**

Full results, tables and evidence ratings: [`docs/findings.md`](docs/findings.md).

![Historical shot-selection diversity](figures/03_historical_shot_diversity.png)

## Measuring offensive identity

The study started with three questions and, after feature validation, measures five dimensions:

| Original layer | Dimension | Features |
|---|---|---|
| Where do teams shoot? | Shot selection | Three-point, rim, paint and midrange rates; corner share of threes |
| How do teams create shots? | Shot creation | Catch-and-shoot share of threes, drives, half-court play-type mix |
| | Tempo | Pace, transition frequency |
| Who controls the offense? | Ball movement | Passes per 100, seconds per touch |
| | Responsibility | Concentration of shots, threes and ball time, relative to minutes |

- **Distance between two teams:** each feature is divided by one fixed scale shared by every season
  (no season is standardised on its own, so narrowing gaps show up); distances are averaged within
  each dimension, then across dimensions.
- **League diversity:** the mean distance over all 435 pairs of teams in a season.
- **Tracking change in 2024-25:** NBA.com's tracking stats change definition that season, so the
  features it affects are compared through 2023-24 only. A break-free version runs to 2025-26.
- **History:** before 2013-14 only shot location, corner share and pace exist, so the 2000-26
  comparison uses shot selection alone.

Method details: [`docs/research_design.md`](docs/research_design.md). Every feature's definition and
source: [`docs/data_dictionary.md`](docs/data_dictionary.md).

## Scope and data

| | |
|---|---|
| Seasons | 2013-14 to 2025-26 for the full framework (390 team-seasons); 2000-01 to 2025-26 for shot selection |
| Games | Regular season only |
| Unit | Team-season; player-team stints for concentration (traded players count for each team) |
| Source | Official NBA Stats data via [`nba_api`](https://github.com/swar/nba_api): team and player stats, shot locations, player tracking and Synergy play types |

What is available by season: [`docs/data_availability.md`](docs/data_availability.md). Validation
results for every build: [`docs/data_quality.md`](docs/data_quality.md).

## Charts

All charts are in [`figures/`](figures/).

| # | Chart | Shows |
|---|---|---|
| 01 | [Three-point rate vs convergence](figures/01_three_point_vs_convergence.png) | League 3PA rate vs the spread between teams, 2000-26 |
| 02 | [Every team's three-point rate](figures/02_every_team_three_point_rate.png) | All teams moved up together |
| 03 | [Historical shot diversity](figures/03_historical_shot_diversity.png) | Shot-selection diversity index, 2000-26 |
| 04 | [Shot-selection spread](figures/04_shot_selection_spread.png) | Gaps between teams by shot zone, absolute and relative |
| 04b | [Shot zones on the court](figures/04b_shot_selection_court.png) | The same finding on a half-court |
| 05 | [Decline by dimension](figures/05_decline_by_dimension.png) | Change in diversity for each of the five dimensions |
| 06 | [Five dimensions over time](figures/06_five_dimensions_over_time.png) | Each dimension's diversity, 2013-26 |
| 07 | [Pair distances](figures/07_pair_distances.png) | The whole distribution of team-pair distances by period |
| 08 | [Methodology robustness](figures/08_appendix_methodology.png) | The result under every specification and variant |
| 09 | [Distinctiveness over time](figures/09_distinctiveness_over_time.png) | The most extreme offenses of each season |
| 10 | [Warriors vs Rockets](figures/10_warriors_vs_rockets.png) | 2015-16 Golden State and 2018-19 Houston vs their leagues |
| 11 | [League vs the outliers](figures/11_league_vs_outliers.png) | Which of their traits the league adopted |
| 11b | [League distance to the outliers](figures/11b_league_distance_to_outliers.png) | The average offense's distance from both teams over time |
| 12 | [Distinctive vs unique](figures/12_distinctive_vs_unique.png) | Distance to all teams vs to the nearest few |
| 13 | [Uniqueness vs results](figures/13_uniqueness_vs_results.png) | Unique style and offensive rating |
| 14 | [Similar style, different results](figures/14_similar_style_different_results.png) | 2023-24 Indiana and its two closest matches |
| 15 | [The rebound](figures/15_rebound.png) | Where diversity returned in 2024-26 |
| 16 | [Closest pair](figures/16_closest_pair.png) | 2013-14 Atlanta and 2016-17 Sacramento |
| 17 | [Measuring offensive identity](figures/17_measuring_offensive_identity.png) | The framework, from three layers to five dimensions |

## Repository layout

```
src/
├── collect.py            # download and cache NBA Stats responses (command line)
├── load.py               # cached responses -> DataFrames
├── build.py              # one row per team-season, plus validation (command line)
├── validate.py           # data checks run on every build
├── features/             # feature calculations: shot selection, shot creation, organization, extended
├── analysis.py           # spread between teams by season
├── similarity.py         # team-to-team distances, league diversity, distinctiveness, uniqueness
├── framework.py          # distances for any feature specification
├── specs.py              # the original and revised frameworks, season windows
├── pairs.py              # closest pairs of team-seasons across seasons
└── viz/                  # charts: data export, house style, one module per chart group
notebooks/                # the analysis, in order (00-08)
tests/                    # unit tests on synthetic data
docs/                     # research design, findings, data dictionary, availability, quality
figures/                  # the charts (PNG)
assets/fonts/             # Barlow fonts used by the charts (SIL Open Font License)
```

| Notebook | Topic |
|---|---|
| 00 | Three-point context, 2000-26 |
| 01 | Spread between teams, feature by feature |
| 02 | League diversity by layer |
| 03 | Team results: distinctive offenses and franchise change |
| 04 | Follow-ups: the rebound, outliers, uniqueness, the Warriors and Rockets |
| 05 | Historical diversity, 2000-26 |
| 06 | Feature validation |
| 07 | Framework sensitivity |
| 08 | Case studies |

## Reproducing the results

Developed on Windows (PowerShell) with Python 3.14; Python 3.11 or later is required.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
python -m pip install -e ".[dev]"
```

For the exact tested versions, run `python -m pip install -r requirements.txt` first, then
`python -m pip install -e . --no-deps`.

**1. Collect the data** (cached in `data/raw/`; reruns reuse the cache):

```powershell
python -m src.collect --season 2013-14 2014-15 2015-16 2016-17 2017-18 2018-19 2019-20 2020-21 2021-22 2022-23 2023-24 2024-25 2025-26
```

```powershell
python -m src.collect --season 2000-01 2001-02 2002-03 2003-04 2004-05 2005-06 2006-07 2007-08 2008-09 2009-10 2010-11 2011-12 2012-13 --dataset team_traditional team_advanced team_scoring shot_locations
```

The revised framework also needs the shot-clock and dribble splits:

```powershell
python -m src.collect --season 2013-14 2014-15 2015-16 2016-17 2017-18 2018-19 2019-20 2020-21 2021-22 2022-23 2023-24 2024-25 2025-26 --dataset ptshot_clock_24_22 ptshot_clock_22_18 ptshot_clock_18_15 ptshot_clock_15_7 ptshot_clock_7_4 ptshot_clock_4_0 ptshot_dribbles_0
```

The feature-validation notebook (06) also uses pre/post All-Star splits for a few seasons.
`python -m src.collect --help` lists every dataset name, and `--refresh` re-requests one.

**2. Build the feature tables** (`data/processed/`; also rewrites `docs/data_quality.md`):

```powershell
python -m src.build --season 2013-14 2014-15 2015-16 2016-17 2017-18 2018-19 2019-20 2020-21 2021-22 2022-23 2023-24 2024-25 2025-26
```

**3. Draw the charts** (`figures/`; `--draw` redraws from saved chart data without recomputing):

```powershell
python -m src.viz
```

**4. Run the tests** (synthetic data, no API calls):

```powershell
python -m pytest
```

Raw data, processed tables, SVGs and chart-data CSVs are not committed; the steps above recreate them.

## Limitations

- **Tracking definitions change in 2024-25**, so affected features (drives, passes, touches, ball time)
  are compared through 2023-24 only.
- **Before 2013-14** only shot location, corner share and pace exist: no tracking or play types.
- **Synergy tags only the final action of a possession**, so a pick-and-roll that ends in a kick-out
  three counts as a spot-up.
- **Small samples:** with 30 teams, single seasons and single teams can move results; multi-season
  trends matter more than any one year.
- **Descriptive only:** the data shows that teams converged, not why.

## Data sources

All data comes from publicly available sources and **does not belong to me**:

- **[NBA.com Stats](https://www.nba.com/stats):** team and player statistics, shot locations, player
  tracking and play types, owned by the NBA and its data partners.
- **Synergy Sports:** play-type data, as published on NBA.com.
- **Player tracking providers:** SportVU (STATS LLC), Second Spectrum and Sony's Hawk-Eye, whose
  tracking statistics are published on NBA.com.
- **[`nba_api`](https://github.com/swar/nba_api):** the open-source Python client used to access
  NBA.com Stats.

The data is used for non-commercial research and educational purposes only. Raw data is not
redistributed in this repository; the commands above download it from the original source. This
project is independent and is not affiliated with or endorsed by the NBA or any data provider.

Fonts: [Barlow](https://github.com/jpt/barlow) by The Barlow Project Authors, under the SIL Open Font License.

## Author

**Mounir Arayssi** · [Substack](https://mounirarayssi.substack.com)
