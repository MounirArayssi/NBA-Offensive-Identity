"""Layer 1 - where do teams shoot? One row per team-season.

Notes:
- Zone FGA sum to slightly less than official FGA (0-33 per team-season).
  The gap is kept as `unclassified_fga`, and zone rates use official FGA.
- Backcourt heaves count as official 3PA but are left out of the
  corner / above-the-break split.
- `poss` is NBA.com's estimated possessions.

Called by src.build.
"""

import pandas as pd

ZONES = {
    "restricted_area": "restricted_area_fga",
    "paint_non_ra": "in_the_paint_non_ra_fga",
    "midrange": "mid_range_fga",
    "left_corner_three": "left_corner_3_fga",
    "right_corner_three": "right_corner_3_fga",
    "above_break_three": "above_the_break_3_fga",
    "backcourt": "backcourt_fga",
}


def shot_selection(traditional, advanced, shot_locations) -> pd.DataFrame:
    zones = shot_locations[["team_id", *ZONES.values()]]
    zones = zones.rename(columns={src: f"{name}_fga" for name, src in ZONES.items()})
    df = (
        traditional[["team_id", "fga", "fg3a"]]
        .merge(advanced[["team_id", "poss"]], on="team_id", validate="1:1")
        .merge(zones, on="team_id", validate="1:1")
    )

    df["corner_three_fga"] = df.left_corner_three_fga + df.right_corner_three_fga
    df["unclassified_fga"] = df.fga - df[[f"{z}_fga" for z in ZONES]].sum(axis=1)

    df["three_point_rate"] = df.fg3a / df.fga
    df["restricted_area_rate"] = df.restricted_area_fga / df.fga
    df["paint_non_ra_rate"] = df.paint_non_ra_fga / df.fga
    df["midrange_rate"] = df.midrange_fga / df.fga
    df["corner_three_share"] = df.corner_three_fga / (df.corner_three_fga + df.above_break_three_fga)
    df["above_break_three_share"] = 1 - df.corner_three_share
    df["three_pa_per_100"] = df.fg3a / df.poss * 100
    return df.drop(columns=["poss"])
