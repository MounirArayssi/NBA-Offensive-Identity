"""Between-team spread by season.

The unit is the team: every number here describes how far apart the 30 teams of
one season are. Values stay on their original scale (no within-season
standardising), so a league-wide shift leaves the spread unchanged.

Usage: f = load_features(); spread(f, ["three_point_rate"]) gives each season's mean, SD and IQR.
"""

from pathlib import Path

import pandas as pd

PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"

PLAY_MIX = [f"{p}_frequency" for p in ["isolation", "pnr_ball_handler", "pnr_roll_man", "post_up", "handoff",
                                        "off_screen", "cut", "transition", "spot_up"]]
CORE = {  # core features by layer (see docs/data_dictionary.md)
    "Where": ["three_point_rate", "restricted_area_rate", "paint_non_ra_rate", "midrange_rate"],
    "How": ["catch_shoot_three_share", "drives_per_100", "paint_touches_per_100", *PLAY_MIX],
    "Who": ["passes_per_100", "avg_sec_per_touch", "fga_hhi", "three_pa_hhi", "possession_time_hhi"],
}


# The baseline study period. Seasons built outside it (e.g. 2013-14, 2014-15) are
# only used where a notebook asks for them, so baseline results never change silently.
BASELINE = [f"{y}-{str(y + 1)[-2:]}" for y in range(2015, 2026)]


def load_features(seasons: list[str] | None = None) -> pd.DataFrame:
    """Built seasons stacked, one row per team-season (default: the baseline period)."""
    seasons = seasons or BASELINE
    return pd.concat([pd.read_parquet(PROCESSED / f"offensive_features_{s}.parquet") for s in seasons], ignore_index=True)


def spread(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Per season and feature: league mean (reference only), SD and IQR across
    teams, and the SD without the team farthest from the median."""
    def stats(x: pd.Series) -> pd.Series:
        trimmed = x.drop((x - x.median()).abs().idxmax())
        return pd.Series({"mean": x.mean(), "sd": x.std(), "iqr": x.quantile(0.75) - x.quantile(0.25),
                          "sd_excl_extreme": trimmed.std()})

    long = df.melt(id_vars="season", value_vars=features, var_name="feature")
    return long.groupby(["feature", "season"]).value.apply(stats).unstack().reset_index()


def rank_persistence(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Spearman correlation of each team's value with its value the next season."""
    seasons = sorted(df.season.unique())
    rows = []
    for a, b in zip(seasons, seasons[1:]):
        pair = df[df.season == a].set_index("team_id")[features].join(
            df[df.season == b].set_index("team_id")[features], rsuffix="_next")
        rows.append({"season": b, **{f: pair[f].corr(pair[f"{f}_next"], method="spearman") for f in features}})
    return pd.DataFrame(rows).set_index("season")


# NBA.com tracking definitions change in 2024-25 (drives +47%, paint touches +36%,
# time of possession -20% in one season; shot zones and Synergy show no break).
# These features are compared within 2015-16 to 2023-24 only.
TRACKING_BREAK = "2024-25"
BROKEN = ["drives_per_100", "paint_touches_per_100", "passes_per_100", "avg_sec_per_touch", "possession_time_hhi"]


def compare(spread_df: pd.DataFrame, early: list[str], late: list[str], late_broken: list[str]) -> pd.DataFrame:
    """% change in each spread measure from the early to the late seasons.
    'narrower' / 'wider' = SD, IQR and SD-without-extreme all move >10% the same way."""
    rows = []
    for feature, g in spread_df.groupby("feature"):
        g = g.set_index("season")
        window = late_broken if feature in BROKEN else late
        change = (g.loc[window, ["mean", "sd", "iqr", "sd_excl_extreme"]].mean()
                  / g.loc[early, ["mean", "sd", "iqr", "sd_excl_extreme"]].mean() - 1) * 100
        measures = change[["sd", "iqr", "sd_excl_extreme"]]
        verdict = "narrower" if (measures < -10).all() else "wider" if (measures > 10).all() else "no clear change"
        rows.append({"feature": feature, **change.round().astype(int).to_dict(), "verdict": verdict})
    return pd.DataFrame(rows).set_index("feature")
