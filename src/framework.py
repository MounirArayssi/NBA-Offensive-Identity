"""Team distances for any feature specification, to test feature sets and weightings.

A spec maps each layer to a list of items. An item is either a feature name or a
(label, kind, [columns]) tuple that enters as ONE item:
  "rms"        each column divided by its pooled within-season SD, then Euclidean
  "hellinger"  Hellinger distance between the shares (renormalised to sum to 1)
  "aitchison"  distance between centred log-ratios of the shares: relative
               differences, unchanged when the whole league scales one category
  "log"        log of a single positive feature: relative instead of absolute gaps

Each item's pair distances are divided by one fixed constant so that, over the
reference seasons, its mean squared within-season pair distance is 2 (what one
feature scaled by its pooled within-season SD gives). Items are therefore equally
weighted inside a layer. Layer distance = RMS over its items; composite = mean of
the layers. With plain features this reproduces src.similarity exactly.

Usage: diversity(pair_table(panel_df, REVISED)) gives league diversity by season and dimension;
cross_pairs() compares team-seasons across seasons.
"""

from itertools import combinations

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist


def _items(spec: dict) -> list[tuple[str, str, str, list[str]]]:
    out = []
    for layer, items in spec.items():
        for item in items:
            label, kind, cols = (item, "feature", [item]) if isinstance(item, str) else item
            out.append((layer, label, kind, list(cols)))
    return out


def _transform(df: pd.DataFrame, kind: str, cols: list[str], ref: pd.Series) -> pd.DataFrame:
    x = df[cols].astype(float)
    if kind == "feature":
        return x
    if kind == "rms":
        return x / np.sqrt(x[ref].groupby(df.season[ref]).var().mean())
    shares = x.div(x.sum(axis=1), axis=0)
    if kind == "hellinger":
        return np.sqrt(shares)
    if kind == "aitchison":
        logs = np.log(shares.clip(lower=1e-4))
        return logs.sub(logs.mean(axis=1), axis=0)
    if kind == "log":
        return np.log(x)
    raise ValueError(f"unknown item kind: {kind}")


def pair_table(df: pd.DataFrame, spec: dict, ref_seasons: list[str] | None = None) -> pd.DataFrame:
    """All within-season team pairs with one distance per layer and the composite.
    `ref_seasons` fixes the scaling constants (default: every season in df)."""
    df = df.reset_index(drop=True)
    ref = df.season.isin(ref_seasons) if ref_seasons else pd.Series(True, index=df.index)
    groups = df.groupby("season").groups
    frames = []
    for s, idx in groups.items():
        a, b = zip(*combinations(df.team_abbreviation[idx], 2))  # same order as pdist
        frames.append(pd.DataFrame({"season": s, "team_a": a, "team_b": b}))
    squared = {}  # layer -> list of per-item normalised distances (one array over all pairs)
    for layer, label, kind, cols in _items(spec):
        z = _transform(df, kind, cols, ref)
        per_season = {s: pdist(z.loc[idx]) for s, idx in groups.items()}
        ref_seasons_here = [s for s in per_season if ref.loc[groups[s]].all()]
        constant = np.sqrt(np.mean([np.mean(per_season[s] ** 2) for s in ref_seasons_here]) / 2)
        squared.setdefault(layer, []).append(np.concatenate([per_season[s] for s in groups]) / constant)
    out = pd.concat(frames, ignore_index=True)
    for layer, items in squared.items():
        out[layer] = np.sqrt(np.mean(np.square(items), axis=0))
    out["composite"] = out[list(squared)].mean(axis=1)
    return out


def diversity(pairs: pd.DataFrame) -> pd.DataFrame:
    """Mean pair distance per season for each layer and the composite."""
    return pairs.drop(columns=["team_a", "team_b"]).groupby("season").mean()


def as_index(values: pd.DataFrame | pd.Series, base: list[str]) -> pd.DataFrame | pd.Series:
    """Rescale so the mean over the `base` seasons is 100: lets specifications with
    different features be compared on the same footing."""
    return 100 * values / values.loc[base].mean()


def cross_pairs(df: pd.DataFrame, spec: dict, relative: bool = False, ref_seasons: list[str] | None = None) -> pd.DataFrame:
    """Every pair of team-seasons, across seasons too, excluding pairs from the same franchise.

    Items use the same transforms and fixed constants as `pair_table`, so a within-season pair
    gets the same distance here. relative=True subtracts each season's league mean first:
    teams are then compared by how they differed from their own league, not in absolute terms.
    """
    df = df.reset_index(drop=True)
    ref = df.season.isin(ref_seasons) if ref_seasons else pd.Series(True, index=df.index)
    groups = df.groupby("season").groups
    i, j = np.triu_indices(len(df), 1)
    keep = df.team_id.values[i] != df.team_id.values[j]
    i, j = i[keep], j[keep]
    layers = {}
    for layer, label, kind, cols in _items(spec):
        z = _transform(df, kind, cols, ref)
        constant = np.sqrt(np.mean([np.mean(pdist(z.loc[idx]) ** 2) for s, idx in groups.items() if ref.loc[idx].all()]) / 2)
        if relative:
            z = z - z.groupby(df.season).transform("mean")
        d = np.sqrt(((z.values[i] - z.values[j]) ** 2).sum(axis=1)) / constant
        layers.setdefault(layer, []).append(d)
    out = pd.DataFrame({"season_a": df.season.values[i], "team_a": df.team_abbreviation.values[i],
                        "season_b": df.season.values[j], "team_b": df.team_abbreviation.values[j]})
    for layer, items in layers.items():
        out[layer] = np.sqrt(np.mean(np.square(items), axis=0))
    out["composite"] = out[list(layers)].mean(axis=1)
    return out
