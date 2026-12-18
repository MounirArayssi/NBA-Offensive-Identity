# Are NBA Teams Becoming More Alike?

**Investigating the evolution of offensive identity in the modern NBA.**

> **Status: analysis complete, chart drafts in `figures/`, article not written.** All layers are built for 2013-14 to 2025-26 (390 team-seasons; 2015-26 is the baseline), with shot-selection history from 2000-01.
> Every build is validated (`docs/data_quality.md`). Analysis plan: `docs/research_design.md`.
> **Results: `docs/findings.md`.**

---

## Background

After the Golden State Warriors' 2014–15 and 2015–16 seasons, the NBA shifted
sharply toward three-point shooting. People often say teams are losing their
offensive identities and all playing the same way.

But a change in **league-wide tendencies** does not by itself mean less
**diversity between teams**. If every team raised its three-point attempt rate
by 10 percentage points, the league would look different, but the gaps between
teams would be exactly the same. This project measures that difference.

## Central research question

> Have NBA teams become more similar in **where they shoot**, **how they create
> shots**, and **who controls their offenses**?

Primary questions:

1. How have NBA offensive tendencies evolved since 2015–16?
2. Has between-team offensive variation increased, decreased or stayed stable?
3. Are teams converging in shot selection?
4. Are teams converging in how they create shots?
5. Are offensive responsibilities becoming more similarly distributed?
6. Has the three-point revolution contributed to broader offensive
   homogenization?

The analysis is exploratory. It does **not** assume convergence has happened.

## Scope

| Item | Value |
|---|---|
| Seasons | 2015–16 to 2025–26 (11 seasons) |
| Competition | NBA regular season only |
| Primary unit | Team-season (30 teams × 11 seasons = 330) |
| Secondary unit | Player-team-season |
| Tracking-era extension | 2013–14 and 2014–15 |
| Historical context | Shot location, corner share and pace from 2000–01 |

Out of scope for now: playoffs, defense, predictive modeling, causal inference.

## The three-layer offensive identity framework

The framework describes **style** (how a team creates and shares out scoring
chances), not **effectiveness**. Shooting percentages, offensive/net rating,
points per possession and win percentage are stored separately and never feed
the similarity measure.

| Layer | Question | Example candidate features |
|---|---|---|
| 1. Shot selection | Where do teams shoot? | Shot mix: 3PA/FGA, restricted-area, non-RA paint and midrange rates |
| 2. Shot creation | How do teams create shots? | Catch-and-shoot share of 3PA, drives and paint touches per 100, play-type mix |
| 3. Offensive organization | Who controls the offense? | Passes per 100, seconds per touch, concentration (HHI) of player FGA, 3PA and possession time |

All features are **candidates** until they pass validation and exploratory
analysis. Definitions and core/support roles are in `docs/data_dictionary.md`.

## Data sources

Official NBA Stats data, accessed through
[`nba_api`](https://github.com/swar/nba_api). Candidate endpoints include
`LeagueDashTeamStats`, `LeagueDashTeamShotLocations`, `LeagueDashPtStats`,
`LeagueDashTeamPtShot`, `LeagueDashPlayerStats`, `LeagueDashPlayerPtShot` and
`SynergyPlayTypes`. Whether each one works, and what it returns by season,
is recorded in `docs/data_availability.md`.

## Repository layout

```
src/
├── collect.py          # dataset definitions + cached NBA Stats requests (CLI)
├── load.py             # raw JSON -> DataFrame
├── build.py            # merge the three layers into one row per team (CLI)
├── validate.py         # checks run on every build
├── analysis.py         # spread across teams by season
├── similarity.py       # team-to-team distances by layer, league diversity
├── framework.py        # distances for any feature specification (weights, compositional and relative distances)
├── specs.py            # original and revised five-layer specifications
├── figures.py          # publication chart drafts and their exported data (CLI)
└── features/
    ├── shot_selection.py   # Layer 1: where teams shoot
    ├── shot_creation.py    # Layer 2: how teams create shots
    ├── organization.py     # Layer 3: who controls the offense
    └── extended.py         # historical features, candidate features, revised-framework panel
data/raw/<season>/      # untouched API responses (not in Git)
data/processed/         # feature tables (not in Git)
notebooks/              # 00 three-point context, 01 feature spread, 02 layer similarity, 03 team results, 04 follow-ups,
                        # 05 historical diversity, 06 feature validation, 07 framework sensitivity, 08 case studies
figures/                # chart drafts (PNG), appendix/, and data/ with every chart's values
docs/                   # data availability and notes
```

## Environment setup (Windows PowerShell)

The project uses a local virtual environment in `.venv/`. It was developed
and tested on Python 3.14.3; `pyproject.toml` requires Python 3.11 or later.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project in editable mode with its development tools (pytest,
Jupyter). The version ranges come from `pyproject.toml`:

```powershell
python -m pip install -e ".[dev]"
```

To reproduce the exact tested environment, install the pinned versions first:

```powershell
python -m pip install -r requirements.txt
```

```powershell
python -m pip install -e . --no-deps
```

Key tested versions: nba_api 1.12.0, pandas 3.1.2, numpy 2.5.5, pyarrow 26.0.1,
scipy 1.18.1, scikit-learn 1.10.0, pytest 9.2.0.

> The project folder sits inside OneDrive. If syncing `.venv/` causes slowness
> or file-lock errors, exclude it from OneDrive sync.

## Data collection and processing

Collect raw data (about 80 requests per season; cached files are reused):

```powershell
python -m src.collect --season 2016-17
```

Re-request one dataset, ignoring the cache:

```powershell
python -m src.collect --season 2016-17 --dataset shot_locations --refresh
```

Build the feature table (`data/processed/offensive_features_<season>.parquet` and `.csv`).
Each build also runs the validation checks and rewrites `docs/data_quality.md`:

```powershell
python -m src.build --season 2016-17
```

The extended analysis also uses datasets outside the default set (shot-clock and dribble splits, pre/post All-Star splits, history from 2000-01). Collect them by name, for example:

```powershell
python -m src.collect --season 2013-14 2014-15
python -m src.collect --season 2000-01 --dataset team_traditional team_advanced team_scoring shot_locations
python -m src.collect --season 2021-22 --dataset ptshot_clock_24_22 ptshot_dribbles_0 pre_all_star/team_traditional
python -m src.build --season 2013-14 2014-15
```

`python -m src.collect --help` lists every dataset name.

Each raw file stores the endpoint, parameters and retrieval time alongside the
untouched response. Raw data is not committed; the commands above recreate it.

## Charts

Publication graphics (15 candidates, house style: Barlow fonts in `assets/fonts`; burgundy + muted blue accents, palette and layout in `src/viz/style.py`). Each chart is saved as a 300 dpi PNG, an SVG with outlined text, and a CSV of the plotted numbers; the preview gallery with takeaways is `outputs/figures/README.md`:

```powershell
python -m src.viz
```

`python -m src.viz --draw` redraws from the saved CSVs. The earlier plain drafts (`python -m src.figures`, `figures/`) are kept; `src/viz/data.py` reads three of their CSVs.

## Testing

Unit tests use small synthetic data and make no API calls:

```powershell
python -m pytest
```

## Known limitations

- Tracking misses 1-2 games for some teams; per-100 tracking rates use possessions from tracked games only.
- A few shots per team (under 1.5% of 3PA) have no shot zone; they are kept as `unclassified_fga`.
- Synergy tags only the final action of a possession and counts about 11% more possessions than NBA.com.
- NBA.com tracking changes definitions in 2024-25 (drives, touches, time of possession); affected features are compared through 2023-24 only.
- Before 2013-14 only shot location, corner share, pace and box tendencies exist; no tracking or play types.
- Details per season: `docs/data_quality.md` and `docs/data_availability.md`.
