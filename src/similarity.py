"""Distances between teams within a season, by layer.

- Each core feature is divided by ONE fixed scale shared by every season: its
  pooled within-season SD (the typical gap between teams over the whole
  period). Seasons are never standardised on their own, so a narrowing or
  widening of the gaps between teams shows up in the distances.
- Layer distance between two teams = root-mean-square of their scaled
  differences, so layers with more features are not weighted more heavily.
- League diversity in a season = mean distance over all team pairs (435).
  Composite = mean of the three layer distances.

Usage: diversity(load_features()) gives league diversity by season and layer; distinctiveness()
and uniqueness() give each team's distance to all teams and to its 3 nearest.
"""

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform

from src.analysis import BROKEN, CORE

LAYERS = list(CORE)
# Break-free version: drops the tracking features affected by the 2024-25 change.
CORE_NO_BREAK = {layer: [f for f in cols if f not in BROKEN] for layer, cols in CORE.items()}


def scales(df: pd.DataFrame, features: list[str], how: str = "within") -> pd.Series:
    """One scale per feature for the whole period: pooled within-season SD
    ('within', the default) or SD over all team-seasons ('overall')."""
    if how == "within":
        return np.sqrt(df.groupby("season")[features].var().mean())
    return df[features].std()


def _scaled(df: pd.DataFrame, layers: dict, how: str) -> pd.DataFrame:
    features = [f for cols in layers.values() for f in cols]
    return df[features] / scales(df, features, how)


def diversity(df: pd.DataFrame, layers: dict = CORE, how: str = "within") -> pd.DataFrame:
    """Mean pairwise distance per season and layer, plus the composite."""
    z = _scaled(df, layers, how)
    rows = {}
    for season, idx in df.groupby("season").groups.items():
        rows[season] = {layer: (pdist(z.loc[idx, cols]) / np.sqrt(len(cols))).mean() for layer, cols in layers.items()}
    out = pd.DataFrame(rows).T.rename_axis("season")
    out["composite"] = out[list(layers)].mean(axis=1)
    return out


def pair_distances(df: pd.DataFrame, layers: dict = CORE, how: str = "within") -> pd.DataFrame:
    """Every within-season team pair with its layer and composite distances."""
    z = _scaled(df, layers, how)
    frames = []
    for season, idx in df.groupby("season").groups.items():
        a, b = zip(*combinations(idx, 2))  # same order as pdist
        frames.append(pd.DataFrame({
            "season": season,
            "team_a": df.team_abbreviation[list(a)].values,
            "team_b": df.team_abbreviation[list(b)].values,
            **{layer: pdist(z.loc[idx, cols]) / np.sqrt(len(cols)) for layer, cols in layers.items()},
        }))
    out = pd.concat(frames, ignore_index=True)
    out["composite"] = out[list(layers)].mean(axis=1)
    return out


def distinctiveness(df: pd.DataFrame, layers: dict = CORE, how: str = "within") -> pd.DataFrame:
    """Each team's mean distance to the other teams of its season."""
    pairs = pair_distances(df, layers, how)
    both = pd.concat([pairs.rename(columns={"team_a": "team"}), pairs.rename(columns={"team_b": "team"})])
    return both.groupby(["season", "team"])[[*layers, "composite"]].mean().reset_index()


def hellinger_diversity(df: pd.DataFrame, columns: list[str]) -> pd.Series:
    """Mean pairwise Hellinger distance of a composition (e.g. the play-type mix),
    renormalised to sum to 1. A scale-free check on the RMS distances."""
    p = df[columns].div(df[columns].sum(axis=1), axis=0)
    root = np.sqrt(p)
    return root.groupby(df.season).apply(lambda r: (pdist(r) / np.sqrt(2)).mean())


def jackknife_se(df: pd.DataFrame, layers: dict = CORE, how: str = "within") -> pd.DataFrame:
    """Standard error of each season's diversity, dropping one team at a time
    (feature scales held fixed). Shows how much one team can move the result."""
    z = _scaled(df, layers, how)
    rows = {}
    for season, idx in df.groupby("season").groups.items():
        mats = {layer: squareform(pdist(z.loc[idx, cols]) / np.sqrt(len(cols))) for layer, cols in layers.items()}
        mats["composite"] = sum(mats[layer] for layer in layers) / len(layers)
        n = len(idx)
        se = {}
        for name, m in mats.items():
            without = (m.sum() - 2 * m.sum(axis=1)) / ((n - 1) * (n - 2))  # mean pair distance without team i
            se[name] = np.sqrt((n - 1) / n * ((without - without.mean()) ** 2).sum())
        rows[season] = se
    return pd.DataFrame(rows).T.rename_axis("season")


def franchise_change(df: pd.DataFrame, layers: dict = CORE, how: str = "within") -> pd.DataFrame:
    """Distance between each team and its own previous season (same fixed scales):
    how much a franchise's style changed from one year to the next."""
    z = _scaled(df, layers, how).assign(team_id=df.team_id, season=df.season, team=df.team_abbreviation)
    z = z.sort_values(["team_id", "season"])
    prev = z.groupby("team_id").shift(1)
    out = z[["season", "team"]].copy()
    for layer, cols in layers.items():
        out[layer] = np.sqrt(((z[cols] - prev[cols]) ** 2).mean(axis=1, skipna=False))
    out["composite"] = out[list(layers)].mean(axis=1, skipna=False)
    return out.dropna(subset=["composite"]).reset_index(drop=True)


def uniqueness(df: pd.DataFrame, layers: dict = CORE, k: int = 3, how: str = "within") -> pd.DataFrame:
    """Each team's mean distance to its k nearest teams of the same season.
    Unlike distinctiveness (distance to all teams), a team with one close twin
    scores low here even if it is far from the rest of the league."""
    pairs = pair_distances(df, layers, how)
    both = pd.concat([pairs.rename(columns={"team_a": "team"}), pairs.rename(columns={"team_b": "team"})])
    nearest = both.sort_values("composite").groupby(["season", "team"]).head(k)
    return nearest.groupby(["season", "team"])[[*layers, "composite"]].mean().reset_index()
