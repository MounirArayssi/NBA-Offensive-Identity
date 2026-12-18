"""Chart data: the exact numbers every chart plots, saved to figures/data/<stem>.csv.

Usage: called by `python -m src.viz` (not needed with `--draw`, which reads the saved CSVs).

Only reshapes the validated outputs of src.framework, src.similarity and src.features; it adds no
new analysis. Charts 01-04b use the historical shot-location measure (2000-01 on); the rest use the
tracking-era framework (2013-14 on). Efficiency stats are joined only after distances are computed.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.analysis import PROCESSED, load_features, spread
from src.features.extended import history, panel
from src.framework import as_index, diversity, pair_table
from src.load import load
from src.similarity import CORE_NO_BREAK, scales
from src.specs import (H1, HIST, HIST_BASE, ORIGINAL, ORIGINAL_NO_BREAK, REVISED, REVISED_NO_BREAK, SHOT, TRACK,
                       TRACK_BASE)
from src.viz.style import csv

ZONES = [*SHOT, "corner_three_share"]
H_SPECS = {"H1 shot location + corner share": H1,
           "H2 + pace": {**H1, "Tempo": ["pace"]},
           "H3 + FT rate, OREB%, assisted share": {**H1, "Tempo": ["pace"], "Box": ["ft_rate", "oreb_pct", "assisted_fgm_share"]}}
PERIODS = {"2013–15": TRACK[0:2], "2015–18": TRACK[2:5], "2018–21": TRACK[5:8], "2021–24": TRACK[8:11], "2024–26": TRACK[11:13]}
HC = [f"{t}_frequency" for t in ["isolation", "pnr_ball_handler", "pnr_roll_man", "post_up", "handoff", "off_screen", "cut", "spot_up"]]

# features shown in chart 10 (Golden State 2015-16 vs Houston 2018-19)
LABELS = {
    "three_point_rate": "3PA rate", "restricted_area_rate": "Restricted-area rate", "midrange_rate": "Midrange rate",
    "corner_three_share": "Corner share of 3PA", "catch_shoot_three_share": "Catch-and-shoot share of 3PA",
    "drives_per_100": "Drives per 100", "hc_isolation": "Isolation", "hc_pnr_ball_handler": "P&R ball handler",
    "hc_off_screen": "Off-screen", "hc_cut": "Cut", "hc_spot_up": "Spot-up", "passes_per_100": "Passes per 100",
    "avg_sec_per_touch": "Seconds per touch", "pace": "Pace", "transition_frequency": "Transition",
    "fga_hhi_per_minutes": "FGA concentration vs minutes", "three_pa_hhi_per_minutes": "3PA concentration vs minutes",
}


def _window(div, seasons=TRACK[8:11], base=TRACK_BASE):
    """Mean 2021-24 diversity on a 2015-18 = 100 index."""
    return as_index(div, base)[seasons].mean()


def _distances(df, spec):
    """Pair distances once per pair, and twice (each team's view) for team-level averages."""
    pairs = pair_table(df, spec)
    both = pd.concat([pairs.rename(columns={"team_a": "team", "team_b": "other"}),
                      pairs.rename(columns={"team_b": "team", "team_a": "other"})])
    return pairs, both


def _team_table(p, both, layers):
    """Distinctiveness (mean distance), uniqueness (3 nearest), then results joined afterwards."""
    perf = pd.concat([pd.read_parquet(PROCESSED / f"team_performance_{s}.parquet") for s in TRACK])
    t = (both.groupby(["season", "team"])[layers + ["composite"]].mean()
         .join(both.sort_values("composite").groupby(["season", "team"]).head(3)
               .groupby(["season", "team"]).composite.mean().rename("uniqueness"))
         .reset_index().rename(columns={"composite": "distinctiveness"})
         .merge(p[["season", "team_abbreviation", "team_id"]].rename(columns={"team_abbreviation": "team"}), on=["season", "team"])
         .merge(perf[["season", "team_id", "off_rating", "w_pct", "efg_pct"]], on=["season", "team_id"]))
    t["rel_ortg"] = t.off_rating - t.groupby("season").off_rating.transform("mean")
    return t


def _robustness(p, h):
    """08: 2021-24 diversity for every specification and variant, with leave-one-franchise-out ranges."""
    pre = p[p.season < "2024-25"]
    rows = []
    specs = {
        "S1 original, all features (2015-24)": (ORIGINAL, TRACK[2:11]),
        "S2 original break-free (2015-24)": (ORIGINAL_NO_BREAK, TRACK[2:11]),
        "S3 original break-free (2015-26)": (ORIGINAL_NO_BREAK, TRACK[2:]),
        "S4 revised (2013-24)": (REVISED, TRACK[:11]),
        "S5 revised break-free (2013-26)": (REVISED_NO_BREAK, TRACK),
    }
    for name, (spec, seasons) in specs.items():
        pairs = pair_table(p[p.season.isin(seasons)], spec)
        loo = [_window(diversity(pairs[(pairs.team_a != t) & (pairs.team_b != t)]).composite) for t in p.team_abbreviation.unique()]
        rows.append({"specification": name, "group": "main", "index_2021_24": _window(diversity(pairs).composite),
                     "loo_min": min(loo), "loo_max": max(loo)})
    log = lambda c: (c, "log", [c])
    variants = {
        "Equal weight per feature": {"all": [c for items in REVISED.values() for it in items for c in ([it] if isinstance(it, str) else it[2])]},
        "Play mix as Hellinger distance": {**REVISED, "Shot creation": ["catch_shoot_three_share", "drives_per_100", ("mix", "hellinger", HC)]},
        "Shot mix as Hellinger distance": {**REVISED, "Shot selection": [("mix", "hellinger", SHOT), "corner_three_share"]},
        "Relative gaps (Aitchison + logs)": {
            "Shot selection": [("mix", "aitchison", SHOT), log("corner_three_share")],
            "Shot creation": [log("catch_shoot_three_share"), log("drives_per_100"), ("mix", "aitchison", HC)],
            "Ball movement": [log("passes_per_100"), log("avg_sec_per_touch")],
            "Tempo": [log("pace"), log("transition_frequency")],
            "Responsibility": [log(c) for c in REVISED["Responsibility"]]},
        "Raw concentration (not vs minutes)": {**REVISED, "Responsibility": ["fga_hhi", "three_pa_hhi", "possession_time_hhi"]},
        "+ FT rate and OREB%": {**REVISED, "Other": ["ft_rate", "oreb_pct"]},
    }
    for name, spec in variants.items():
        rows.append({"specification": name, "group": "S4 variant", "index_2021_24": _window(diversity(pair_table(pre, spec)).composite)})
    for name, ref in [("Scales from 2013-16", TRACK[:3]), ("Scales from 2021-24", TRACK[8:11])]:
        rows.append({"specification": name, "group": "S4 variant",
                     "index_2021_24": _window(diversity(pair_table(pre, REVISED, ref)).composite)})
    franchise = h.set_index(["season", "team_abbreviation"]).team_id      # abbreviations change over time (SEA/OKC...)
    for name, spec in H_SPECS.items():
        pr = pair_table(h, spec)
        a = franchise.reindex(pd.MultiIndex.from_arrays([pr.season, pr.team_a])).values
        b = franchise.reindex(pd.MultiIndex.from_arrays([pr.season, pr.team_b])).values
        loo = [_window(diversity(pr[(a != t) & (b != t)]).composite) for t in h.team_id.unique()]
        rows.append({"specification": name, "group": "historical", "index_2021_24": _window(diversity(pr).composite),
                     "loo_min": min(loo), "loo_max": max(loo)})
    return pd.DataFrame(rows)


def _outlier_profiles(p):
    """10: Houston 2018-19 and Golden State 2015-16, in SDs from their own season's average."""
    key = p.season + " " + p.team_abbreviation
    f = list(LABELS)
    z = (p[f] - p.groupby("season")[f].transform("mean")) / p.groupby("season")[f].transform("std")
    return pd.concat([pd.DataFrame({"team_season": case, "feature": f, "label": list(LABELS.values()),
                                    "z": z[key == case].iloc[0].values, "value": p.loc[key == case, f].iloc[0].values,
                                    "league_mean": p[p.season == case[:7]][f].mean().values})
                      for case in ["2018-19 HOU", "2015-16 GSW"]])


def _similar_style(p, both, t, season="2023-24", case="IND"):
    """14: a team and its two closest offenses: style distance by dimension, then results."""
    nb = both[(both.season == season) & (both.team == case)].nsmallest(2, "composite")
    layers = list(REVISED_NO_BREAK)
    median = both[both.season == season][layers + ["composite"]].median()
    style = pd.concat([nb.set_index("other")[layers + ["composite"]], median.rename("median pair").to_frame().T])
    style = style.rename_axis("comparison").reset_index().melt(id_vars="comparison", var_name="dimension", value_name="distance")
    adv = load(season, "team_advanced").set_index("team_id")
    teams = [case, *nb.other]
    res = t[t.season == season].set_index("team").loc[teams]
    results = pd.DataFrame({"team": teams, "Offensive rating": res.off_rating.values, "eFG%": res.efg_pct.values * 100,
                            "Turnover %": adv.loc[res.team_id, "tm_tov_pct"].values * 100,
                            "Offensive rebound %": adv.loc[res.team_id, "oreb_pct"].values * 100,
                            "FTA per FGA": p[p.season == season].set_index("team_abbreviation").loc[teams, "ft_rate"].values})
    return style, results.melt(id_vars="team", var_name="metric")


def export():
    h = pd.concat([history(s) for s in HIST], ignore_index=True)
    p = panel(TRACK).reset_index(drop=True)

    # 01 league rate vs gap between teams
    sp = spread(h, ["three_point_rate"]).set_index("season")
    csv(pd.DataFrame({"league_3pa_rate_pct": sp["mean"] * 100, "team_sd_pp": sp.sd * 100,
                      "n_teams": h.groupby("season").size()}).reset_index(), "01_three_point_vs_convergence")

    # 02 every team's 3PA rate
    t2 = h[["season", "team_abbreviation", "three_point_rate"]].rename(columns={"team_abbreviation": "team"})
    t2["three_point_rate_pct"] = t2.pop("three_point_rate") * 100
    t2["league_mean_pct"] = t2.groupby("season").three_point_rate_pct.transform("mean")
    csv(t2, "02_every_team_three_point_rate")

    # 03 historical shot-selection diversity (H1)
    idx = as_index(diversity(pair_table(h, H1)).composite, HIST_BASE)
    csv(pd.DataFrame({"season": idx.index, "index": idx.values, "rolling3": idx.rolling(3, center=True).mean().values}),
        "03_historical_shot_diversity")

    # 04 between-team spread by shot feature and period: absolute (pp) and relative to the league mean
    eras = {"2000–15": HIST[:15], "2015–20": HIST[15:20], "2020–26": HIST[20:]}
    s4 = spread(h, ZONES)
    s4["period"] = s4.season.map({s: e for e, ss in eras.items() for s in ss})
    g = s4.groupby(["period", "feature"])[["sd", "mean"]].mean().reset_index()
    g["sd_pp"], g["mean_pct"], g["relative_sd_pct"] = g.sd * 100, g["mean"] * 100, g.sd / g["mean"] * 100
    csv(g[["feature", "period", "mean_pct", "sd_pp", "relative_sd_pct"]], "04_shot_selection_spread")

    # 04b court version: league share of all FGA by zone (corner / above-break as shares of FGA), same averaging
    z = h.assign(corner_fga_rate=h.corner_three_fga / h.fga, above_break_fga_rate=h.above_break_three_fga / h.fga)
    zones = [*SHOT[1:], "corner_fga_rate", "above_break_fga_rate"]
    z["period"] = z.season.map({s: e for e, ss in eras.items() for s in ss})
    zc = (z.groupby(["period", "season"])[zones].mean().groupby("period").mean() * 100).loc[["2000–15", "2020–26"]]
    csv(zc.T.rename_axis("zone").reset_index(), "04b_shot_zones_court")

    # 05-06 tracking-era dimensions (S4 to 2023-24; S5 break-free to 2025-26)
    s4 = diversity(pair_table(p[p.season < "2024-25"], REVISED))
    s5 = diversity(pair_table(p, REVISED_NO_BREAK))
    csv(pd.DataFrame({"dimension": list(s4.columns), "index_2021_24": [_window(s4[c]) for c in s4.columns]})
        .assign(change_pct=lambda d: d.index_2021_24 - 100), "05_decline_by_dimension")
    i5, i4 = as_index(s5, TRACK_BASE), as_index(s4, TRACK_BASE)
    six = i5.drop(columns="composite").assign(**{"Ball movement": i4["Ball movement"], "Composite": i5.composite})
    csv(six.rename_axis("season").reset_index().melt(id_vars="season", var_name="dimension", value_name="index")
        .dropna(), "06_five_dimensions_over_time")

    # 07 pair distances (S5 composite) by period
    pairs5, both5 = _distances(p, REVISED_NO_BREAK)
    pairs5["period"] = pairs5.season.map({s: k for k, ss in PERIODS.items() for s in ss})
    csv(pairs5[["season", "period", "team_a", "team_b", "composite"]], "07_pair_distances")
    q = pairs5.groupby("period", sort=False).composite.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).unstack()
    q.columns = ["p10", "p25", "median", "p75", "p90"]
    csv(q.reset_index(), "07_pair_distance_quantiles")

    # 08 robustness across specifications
    csv(_robustness(p, h), "08_methodology_robustness")

    # 09, 12, 13 team-season table (S5): distinctiveness, uniqueness, outcomes (joined afterwards)
    t = _team_table(p, both5, list(REVISED_NO_BREAK))
    csv(t[["season", "team", "distinctiveness", "uniqueness", "rel_ortg", "w_pct"]], "09_team_seasons")
    rng = np.random.default_rng(0)
    fr = t.team.unique()
    draws = [np.concatenate([np.flatnonzero(t.team.values == f) for f in rng.choice(fr, len(fr))]) for _ in range(2000)]
    rows = []
    for outcome in ["rel_ortg", "w_pct"]:
        boot = [spearmanr(t.uniqueness.values[i], t[outcome].values[i]).statistic for i in draws]
        sub = t[~t.team.isin(["GSW", "HOU"])]
        rows.append({"outcome": outcome, "n": len(t), "spearman": spearmanr(t.uniqueness, t[outcome]).statistic,
                     "ci_low": np.percentile(boot, 2.5), "ci_high": np.percentile(boot, 97.5),
                     "spearman_without_gsw_hou": spearmanr(sub.uniqueness, sub[outcome]).statistic})
    csv(pd.DataFrame(rows), "13_uniqueness_stats")

    # 10 Golden State 2015-16 vs Houston 2018-19, relative to their own season
    csv(_outlier_profiles(p), "10_two_outlier_profiles")

    # 11 league-average profile vs the two teams (original break-free features)
    f = load_features()
    feats = [c for cols in CORE_NO_BREAK.values() for c in cols]
    z = (f[feats] / scales(f, feats)).assign(season=f.season, team=f.team_abbreviation)
    league = z.groupby("season")[feats].mean()
    paths, gaps = [], []
    for season, team in [("2015-16", "GSW"), ("2018-19", "HOU")]:
        tz = z[(z.season == season) & (z.team == team)][feats].iloc[0]
        for s in league.index:
            d = np.mean([np.sqrt(((league.loc[s, c] - tz[c]) ** 2).mean()) for c in CORE_NO_BREAK.values()])
            paths.append({"target": f"{season} {team}", "season": s, "distance": d})
        late = league.loc[["2023-24", "2024-25", "2025-26"]].mean()
        gaps.append(pd.DataFrame({"target": f"{season} {team}", "feature": feats,
                                  "gap_then": (tz - league.loc[season]).values, "gap_2023_26": (tz - late).values}))
    csv(pd.DataFrame(paths), "11_league_distance_to_outliers")
    csv(pd.concat(gaps), "11_feature_gaps")

    # 14 Indiana 2023-24 and its two closest matches
    style, results = _similar_style(p, both5, t)
    csv(style, "14_style_distance")
    csv(results, "14_results")

    # 15 rebound: S5 dimensions in 2021-23, 2023-24, 2024-26; teams' effect on 2025-26 diversity
    reb = pd.DataFrame({"2021–23": i5.loc[["2021-22", "2022-23"]].mean(), "2023–24": i5.loc["2023-24"],
                        "2024–26": i5.loc[["2024-25", "2025-26"]].mean()}).rename_axis("dimension").reset_index()
    csv(reb, "15_rebound_by_dimension")
    p26 = pairs5[pairs5.season == "2025-26"]
    eff = pd.Series({tm: p26.composite.mean() - p26[(p26.team_a != tm) & (p26.team_b != tm)].composite.mean()
                     for tm in t[t.season == "2025-26"].team})
    tt = t.set_index(["season", "team"]).distinctiveness.unstack("season")
    csv(pd.DataFrame({"team": eff.index, "diversity_added_2025_26": eff.values,
                      "distinctiveness_2021_23": tt[["2021-22", "2022-23"]].mean(axis=1).reindex(eff.index).values,
                      "distinctiveness_2025_26": tt["2025-26"].reindex(eff.index).values})
        .sort_values("diversity_added_2025_26", ascending=False), "15_rebound_teams")

    _closest_pairs(p)


def _closest_pairs(p: pd.DataFrame, a=("2013-14", "ATL"), b=("2016-17", "SAC")):
    """16: closest team-season pairs (src.pairs), robustness of the leading pairs, and the chosen pair's profile."""
    from src.pairs import closest, distance_to_league, profile, robustness

    top = closest(p)
    typical = distance_to_league(p)
    for side in ("a", "b"):
        top[f"to_league_{side}"] = [typical[(s, t)] for s, t in zip(top[f"season_{side}"], top[f"team_{side}"])]
    csv(top, "16_closest_pairs")
    leaders = [("2022-23", "DET", "2022-23", "LAC"), (*a, *b), ("2018-19", "PHX", "2023-24", "DET")]
    csv(robustness(p, leaders), "16_pair_robustness")
    perf = pd.concat([pd.read_parquet(PROCESSED / f"team_performance_{s}.parquet") for s in sorted(p.season.unique())])
    perf = perf.merge(p[["season", "team_id", "team_abbreviation", "gp"]], on=["season", "team_id"])
    perf["rel_ortg"] = perf.off_rating - perf.groupby("season").off_rating.transform("mean")
    pick = perf.set_index(["season", "team_abbreviation"]).loc[[a, b, *[x[:2] for x in leaders], *[x[2:] for x in leaders]]]
    csv(pick[~pick.index.duplicated()].reset_index()[["season", "team_abbreviation", "gp", "w_pct", "off_rating", "rel_ortg"]],
        "16_pair_results")
    csv(profile(p, a, b), "16_pair_profile")
