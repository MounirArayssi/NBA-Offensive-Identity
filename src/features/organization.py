"""Layer 3 - who controls the offense? One row per team-season.

Concentration uses season totals per player-team stint (traded players count
for each team separately). HHI = sum of squared player shares: 1 means a single
player has everything, and 1/n means it is spread evenly over n players
(1/HHI = "effective number of players"). No minutes threshold is applied.
Top-1 / top-3 shares are support columns that are easier to read than HHI.

Called by src.build.
"""

import pandas as pd

from src.features.shot_creation import per_100


def concentration(players: pd.DataFrame, stat: str, name: str) -> pd.DataFrame:
    """HHI, top-1 share and top-3 share of `stat` within each team."""
    share = players[stat] / players.groupby("team_id")[stat].transform("sum")
    by_team = share.groupby(players.team_id)
    return pd.DataFrame({
        f"{name}_hhi": (share ** 2).groupby(players.team_id).sum(),
        f"{name}_top1_share": by_team.max(),
        f"{name}_top3_share": by_team.apply(lambda s: s.nlargest(3).sum()),
    })


def organization(passing, possessions, advanced, player_box, player_tracking) -> pd.DataFrame:
    df = (
        passing[["team_id", "gp", "passes_made"]].rename(columns={"gp": "passing_gp"})
        .merge(possessions[["team_id", "touches", "time_of_poss", "avg_sec_per_touch", "avg_drib_per_touch"]],
               on="team_id", validate="1:1")
        .merge(advanced[["team_id", "gp", "poss"]], on="team_id", validate="1:1")
    )
    df["passes_per_100"] = per_100(df.passes_made, df.passing_gp, df)

    conc = pd.concat([
        concentration(player_box, "fga", "fga"),
        concentration(player_box, "fg3a", "three_pa"),
        concentration(player_box, "min", "minutes"),
        concentration(player_tracking, "touches", "touches"),
        concentration(player_tracking, "time_of_poss", "possession_time"),
    ], axis=1)
    return df.merge(conc.reset_index(), on="team_id", validate="1:1").drop(columns=["gp", "poss"])
