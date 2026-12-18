"""Layer 2 - how do teams create shots? One row per team-season.

Notes:
- Catch-and-shoot + pull-up covers ~96-99% of official 3PA, so the two shares
  use their sum (tracked 3PA) as the denominator. The two shares add to 1.
- Some teams are missing 1-2 tracked games. Per-100 tracking rates scale
  possessions to the tracked games: poss * tracked_gp / gp.
- Play-type mix = possessions of each of the 9 core types / their total.
  Putbacks (outcome-driven) and Misc (catch-all) are left out of the mix and
  kept as support columns, as shares of all 11 types. Synergy counts ~11% more
  possessions than NBA.com POSS, so it is a different base.
- Assisted shares count made shots only: support columns, not core style.

Called by src.build.
"""

import pandas as pd

PLAY_TYPES = {  # play_type label as returned by the API (request param is "PRRollman")
    "Isolation": "isolation", "PRBallHandler": "pnr_ball_handler", "PRRollMan": "pnr_roll_man",
    "Postup": "post_up", "Handoff": "handoff", "OffScreen": "off_screen", "Cut": "cut",
    "Transition": "transition", "Spotup": "spot_up", "OffRebound": "putback", "Misc": "misc",
}
SUPPORT_PLAY_TYPES = ["putback", "misc"]


def per_100(count, tracked_gp, df):
    """Count per 100 possessions, using possessions from the tracked games only."""
    return count / (df.poss * tracked_gp / df.gp) * 100


def shot_creation(catch_shoot, pull_up, drives, possessions, advanced, scoring, synergy) -> pd.DataFrame:
    df = (
        advanced[["team_id", "gp", "poss", "pace"]]
        .merge(catch_shoot[["team_id", "catch_shoot_fga", "catch_shoot_fg3a"]], on="team_id", validate="1:1")
        .merge(pull_up[["team_id", "pull_up_fga", "pull_up_fg3a"]], on="team_id", validate="1:1")
        .merge(drives[["team_id", "gp", "drives"]].rename(columns={"gp": "drives_gp"}), on="team_id", validate="1:1")
        .merge(possessions[["team_id", "gp", "paint_touches", "post_touches"]].rename(columns={"gp": "touches_gp"}),
               on="team_id", validate="1:1")
        .merge(scoring[["team_id", "pct_ast_3pm", "pct_ast_fgm"]], on="team_id", validate="1:1")
    )
    tracked_3pa = df.catch_shoot_fg3a + df.pull_up_fg3a
    df["catch_shoot_three_share"] = df.catch_shoot_fg3a / tracked_3pa
    df["pull_up_three_share"] = df.pull_up_fg3a / tracked_3pa
    df["drives_per_100"] = per_100(df.drives, df.drives_gp, df)
    df["paint_touches_per_100"] = per_100(df.paint_touches, df.touches_gp, df)
    df["post_touches_per_100"] = per_100(df.post_touches, df.touches_gp, df)
    df = df.rename(columns={"pct_ast_3pm": "assisted_3pm_share", "pct_ast_fgm": "assisted_fgm_share"})

    poss = synergy.pivot(index="team_id", columns="play_type", values="poss").rename(columns=PLAY_TYPES)
    core = poss.drop(columns=SUPPORT_PLAY_TYPES)
    mix = pd.concat([
        core.div(core.sum(axis=1), axis=0),
        poss[SUPPORT_PLAY_TYPES].div(poss.sum(axis=1), axis=0),
    ], axis=1).add_suffix("_frequency")
    mix["synergy_poss"] = poss.sum(axis=1)
    return df.merge(mix.reset_index(), on="team_id", validate="1:1").drop(columns=["gp", "poss"])
