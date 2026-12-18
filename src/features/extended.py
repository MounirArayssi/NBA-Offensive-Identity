"""Candidate features beyond the baseline table, computed straight from raw data.

history(season)   2000-01 onward: shot selection plus box-score tendencies.
extended(season)  2013-14 onward (tracking era): shot creation, ball movement,
                  tempo and responsibility candidates.

Made-shot measures (assisted shares) and outcome-influenced ones (free-throw rate,
offensive rebound %) are returned for sensitivity checks only.

Usage: panel(["2023-24", "2024-25"]) returns the full tracking-era feature table.
"""

import pandas as pd
from nba_api.stats.static import teams as static_teams

from src.collect import SHOT_CLOCK
from src.features.organization import concentration
from src.features.shot_creation import per_100
from src.features.shot_selection import shot_selection
from src.load import load

# Current franchise abbreviation for every team_id (e.g. Seattle 2000-08 -> OKC).
ABBREVIATION = {t["id"]: t["abbreviation"] for t in static_teams.get_teams()}
EARLY_CLOCK, LATE_CLOCK = ["24_22", "22_18"], ["7_4", "4_0"]


def history(season: str) -> pd.DataFrame:
    trad, adv = load(season, "team_traditional"), load(season, "team_advanced")
    df = shot_selection(trad, adv, load(season, "shot_locations"))
    df = df.merge(trad[["team_id", "team_name", "fta"]], on="team_id").merge(
        adv[["team_id", "pace", "oreb_pct"]], on="team_id")
    df = df.merge(load(season, "team_scoring")[["team_id", "pct_ast_fgm", "pct_ast_2pm"]], on="team_id", how="left")
    df["ft_rate"] = df.fta / df.fga
    df = df.rename(columns={"pct_ast_fgm": "assisted_fgm_share", "pct_ast_2pm": "assisted_2pm_share"})
    df.insert(0, "team_abbreviation", df.team_id.map(ABBREVIATION))
    df.insert(0, "season", season)
    return df


def extended(season: str) -> pd.DataFrame:
    trad, adv = load(season, "team_traditional"), load(season, "team_advanced")
    cs, pu = load(season, "tracking_catchshoot"), load(season, "tracking_pullupshot")
    passing, poss = load(season, "tracking_passing"), load(season, "tracking_possessions")
    df = (trad[["team_id", "gp", "fga"]].merge(adv[["team_id", "poss"]], on="team_id")
          .merge(cs[["team_id", "catch_shoot_fga", "catch_shoot_fg3a"]], on="team_id")
          .merge(pu[["team_id", "pull_up_fga", "pull_up_fg3a"]], on="team_id")
          .merge(passing[["team_id", "gp", "potential_ast"]].rename(columns={"gp": "passing_gp"}), on="team_id")
          .merge(poss[["team_id", "gp", "touches"]].rename(columns={"gp": "touches_gp"}), on="team_id"))

    tracked_fga = df.catch_shoot_fga + df.pull_up_fga
    df["catch_shoot_fga_share"] = df.catch_shoot_fga / tracked_fga
    df["catch_shoot_2pa_rate"] = (df.catch_shoot_fga - df.catch_shoot_fg3a) / df.fga
    df["pull_up_2pa_rate"] = (df.pull_up_fga - df.pull_up_fg3a) / df.fga
    df["potential_ast_per_100"] = per_100(df.potential_ast, df.passing_gp, df)
    df["touches_per_100"] = per_100(df.touches, df.touches_gp, df)

    # Shot clock: shares of FGA with a known shot clock (the "clock off" remainder is excluded).
    clock = pd.concat({k: load(season, f"ptshot_clock_{k}").set_index("team_id").fga for k in SHOT_CLOCK}, axis=1)
    df["early_clock_share"] = df.team_id.map(clock[EARLY_CLOCK].sum(axis=1) / clock.sum(axis=1))
    df["late_clock_share"] = df.team_id.map(clock[LATE_CLOCK].sum(axis=1) / clock.sum(axis=1))
    df["zero_dribble_share"] = df.team_id.map(load(season, "ptshot_dribbles_0").set_index("team_id").fga) / df.fga

    # Possessions used per player stint: FGA + 0.44 FTA + TOV (season totals, traded players split by team).
    players = load(season, "player_traditional").assign(
        poss_used=lambda p: p.fga + 0.44 * p.fta + p.tov)
    df = df.merge(concentration(players, "poss_used", "poss_used").reset_index(), on="team_id")
    df.insert(0, "season", season)
    return df.drop(columns=["poss"])


HALF_COURT = ["isolation", "pnr_ball_handler", "pnr_roll_man", "post_up", "handoff", "off_screen", "cut", "spot_up"]


def panel(seasons: list[str]) -> pd.DataFrame:
    """Baseline feature table plus the candidate features, one row per team-season.

    Added columns:
    - hc_<type>: half-court play-type mix (the 9 core types without transition,
      renormalised to 1), so transition can sit in a tempo layer without double counting.
    - <stat>_hhi_per_minutes: concentration relative to the concentration of minutes
      (1 = shots or ball time spread exactly like playing time). Separates offensive
      roles from rotation depth, which explains 43-76% of the raw HHIs.
    """
    from src.analysis import load_features  # local import: analysis imports nothing from here

    df = load_features(seasons)
    ext = pd.concat([extended(s) for s in seasons])
    hist = pd.concat([history(s) for s in seasons])
    df = df.merge(ext[["season", "team_id", "catch_shoot_fga_share", "potential_ast_per_100", "touches_per_100",
                       "early_clock_share", "late_clock_share", "zero_dribble_share", "poss_used_hhi"]],
                  on=["season", "team_id"], validate="1:1")
    df = df.merge(hist[["season", "team_id", "ft_rate", "oreb_pct", "assisted_2pm_share"]], on=["season", "team_id"], validate="1:1")
    return derive(df)


def derive(df: pd.DataFrame) -> pd.DataFrame:
    """Add the half-court play mix and minutes-relative concentration (see `panel`)."""
    df = df.copy()
    hc = df[[f"{t}_frequency" for t in HALF_COURT]]
    df[[f"hc_{t}" for t in HALF_COURT]] = hc.div(hc.sum(axis=1), axis=0).values
    for stat in ["fga", "three_pa", "possession_time"]:
        df[f"{stat}_hhi_per_minutes"] = df[f"{stat}_hhi"] / df.minutes_hhi
    return df
