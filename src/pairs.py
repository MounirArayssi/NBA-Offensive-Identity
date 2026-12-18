"""Closest pairs of team-seasons across 2013-14 to 2025-26 (any two seasons, different franchises).

Main specification: the revised break-free framework (S5) on fixed scales. "absolute" compares
raw tendencies; "relative" compares each team's gap from its own season's league average.

Usage: closest(panel(TRACK)) lists the closest pairs; robustness() re-ranks chosen pairs under
other specifications; profile() lines two team-seasons up feature by feature. Used for chart 16.
"""
import numpy as np
import pandas as pd

from src.framework import cross_pairs
from src.specs import HC, ORIGINAL, ORIGINAL_NO_BREAK, REVISED, REVISED_NO_BREAK as S5, TRACK_BASE

KEY = ["season_a", "team_a", "season_b", "team_b"]


def closest(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Top n pairs overall and top n from different seasons, on both scales."""
    out = []
    for scale in ("absolute", "relative"):
        a = cross_pairs(df, S5, relative=scale == "relative")
        a["rank"] = a.composite.rank().astype(int)
        a["median_pair"] = a.composite.median()
        for kind, sub in (("overall", a), ("different seasons", a[a.season_a != a.season_b])):
            out.append(sub.nsmallest(n, "composite").assign(scale=scale, list=kind))
    return pd.concat(out, ignore_index=True)


def distance_to_league(df: pd.DataFrame, scale_from: pd.DataFrame | None = None) -> pd.Series:
    """Each team-season's S5 distance to its own season's league average (how typical it is)."""
    lg = df.groupby("season", as_index=False).mean(numeric_only=True).assign(team_abbreviation="LG", team_id=0)
    a = cross_pairs(pd.concat([df, lg], ignore_index=True), S5, ref_seasons=None)
    a = a[(a.team_b == "LG") & (a.season_a == a.season_b)]
    return a.set_index(["season_a", "team_a"]).composite


def robustness(df: pd.DataFrame, pairs: list[tuple]) -> pd.DataFrame:
    """Rank of each pair among all cross-franchise pairs under alternative specifications."""
    flat = [c for items in S5.values() for it in items for c in ([it] if isinstance(it, str) else it[2])]
    pre = df[df.season < "2024-25"].reset_index(drop=True)
    specs = {"S5 main": (S5, None, df),
             "S5, Hellinger play mix": ({**S5, "Shot creation": ["catch_shoot_three_share", ("mix", "hellinger", HC)]}, None, df),
             "S5, equal feature weights": ({"All": flat}, None, df),
             "S5, scaled on 2015-18": (S5, TRACK_BASE, df),
             "Original break-free (S3)": (ORIGINAL_NO_BREAK, None, df),
             "Original full (S1), to 2023-24": (ORIGINAL, None, pre),
             "Revised full (S4), to 2023-24": (REVISED, None, pre)}
    rows = []
    for scale in ("absolute", "relative"):
        for name, (spec, ref, data) in specs.items():
            a = cross_pairs(data, spec, relative=scale == "relative", ref_seasons=ref)
            a["rank"] = a.composite.rank()
            k = a.set_index(KEY)
            for pr in pairs:
                hit = pr in k.index
                rows.append({"scale": scale, "spec": name, "pair": " / ".join(f"{t} {s}" for s, t in (pr[:2], pr[2:])),
                             "rank": int(k.loc[pr, "rank"]) if hit else np.nan, "of": len(a),
                             "distance": k.loc[pr, "composite"] if hit else np.nan})
    return pd.DataFrame(rows)


def profile(df: pd.DataFrame, a: tuple, b: tuple) -> pd.DataFrame:
    """Both teams' S5 features, their seasons' league averages, and gaps in pooled within-season SDs
    measured from the 2013-26 average (one fixed scale for every season)."""
    feats = {"Shot selection": S5["Shot selection"], "Shot creation": ["catch_shoot_three_share", *HC],
             "Tempo": S5["Tempo"], "Responsibility": S5["Responsibility"]}
    rows = []
    for dim, cols in feats.items():
        for f in cols:
            sd = np.sqrt(df.groupby("season")[f].var().mean())
            mean = df[f].mean()
            r = {"dimension": dim, "feature": f, "pooled_sd": sd, "mean_2013_26": mean}
            for tag, (s, t) in (("a", a), ("b", b)):
                v = df[(df.season == s) & (df.team_abbreviation == t)][f].iloc[0]
                lg = df[df.season == s][f].mean()
                r |= {f"{tag}_value": v, f"{tag}_league": lg, f"{tag}_z": (v - mean) / sd, f"{tag}_league_z": (lg - mean) / sd}
            rows.append(r)
    return pd.DataFrame(rows)
