"""Publication chart drafts.

python -m src.figures            export chart data, then draw every chart
python -m src.figures --draw     redraw from the exported CSVs only (no recomputation)

Chart data:   figures/data/<chart>.csv  (everything each chart plots; redesign from these)
Main charts:  figures/<chart>.png
Appendix:     figures/appendix/<chart>.png

Two measurement families are kept apart and labelled on every chart:
- HISTORICAL (2000-01 on): shot location, corner share (+ pace). No tracking or play types exist.
- TRACKING ERA (2013-14 on): the revised five-layer framework (src/specs.py), break-free version
  unless stated. Performance stats are joined only after distances are computed.
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.analysis import PROCESSED, spread
from src.features.extended import history, panel
from src.framework import as_index, diversity, pair_table
from src.load import load
from src.specs import ORIGINAL, ORIGINAL_NO_BREAK, REVISED, REVISED_NO_BREAK, SHOT

ROOT = Path(__file__).resolve().parents[1]
FIG, DATA, APPENDIX = ROOT / "figures", ROOT / "figures" / "data", ROOT / "figures" / "appendix"

HIST = [f"{y}-{str(y + 1)[-2:]}" for y in range(2000, 2026)]
TRACK = HIST[13:]                      # 2013-14 to 2025-26
HIST_BASE, TRACK_BASE = HIST[:15], TRACK[2:5]  # 2000-15 and 2015-18 index bases
H1 = {"Shot selection": [*SHOT, "corner_three_share"]}
H2 = {**H1, "Tempo": ["pace"]}

HISTORICAL_NOTE = "Historical measure: shot location and corner share only (no tracking or play-type data before 2013-14)"
TRACKING_NOTE = "Tracking-era measure: revised five-layer framework, 2013-14 to 2025-26"
SOURCE = "Source: NBA.com Stats (regular seasons). Style only: no efficiency stat enters any distance."

# Validated default categorical palette (dataviz reference instance), light mode.
BLUE, ORANGE, AQUA, GRAY, LIGHT, TEXT, MUTED = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#d9d9d9", "#191919", "#666666"

MIN_SPAN = {"Offensive rating": 14, "eFG%": 6, "Turnover %": 3, "Offensive rebound %": 6, "FTA per FGA": 0.06}

LABELS = {
    "three_point_rate": "3PA rate", "restricted_area_rate": "Restricted-area rate", "midrange_rate": "Midrange rate",
    "corner_three_share": "Corner share of 3PA", "catch_shoot_three_share": "Catch-and-shoot share of 3PA",
    "drives_per_100": "Drives per 100", "hc_isolation": "Isolation", "hc_pnr_ball_handler": "P&R ball handler",
    "hc_off_screen": "Off-screen", "hc_cut": "Cut", "hc_spot_up": "Spot-up", "passes_per_100": "Passes per 100",
    "avg_sec_per_touch": "Seconds per touch", "pace": "Pace", "transition_frequency": "Transition",
    "fga_hhi_per_minutes": "FGA concentration vs minutes", "three_pa_hhi_per_minutes": "3PA concentration vs minutes",
}


# ---------------------------------------------------------------- chart data

def _distances(df, spec):
    pairs = pair_table(df, spec)
    both = pd.concat([pairs.rename(columns={"team_a": "team", "team_b": "other"}),
                      pairs.rename(columns={"team_b": "team", "team_a": "other"})])
    return pairs, both


def _team_table(p, both, layers):
    perf = pd.concat([pd.read_parquet(PROCESSED / f"team_performance_{s}.parquet") for s in TRACK])
    t = (both.groupby(["season", "team"])[layers + ["composite"]].mean()
         .join(both.sort_values("composite").groupby(["season", "team"]).head(3)
               .groupby(["season", "team"]).composite.mean().rename("uniqueness"))
         .reset_index().rename(columns={"composite": "distinctiveness"})
         .merge(p[["season", "team_abbreviation", "team_id"]].rename(columns={"team_abbreviation": "team"}), on=["season", "team"])
         .merge(perf[["season", "team_id", "off_rating", "w_pct", "efg_pct"]], on=["season", "team_id"]))
    t["rel_ortg"] = t.off_rating - t.groupby("season").off_rating.transform("mean")
    return t


def export() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    h = pd.concat([history(s) for s in HIST], ignore_index=True)
    p = panel(TRACK).reset_index(drop=True)

    # 1. League three-point rate vs the gap between teams.
    sp = spread(h, ["three_point_rate"]).set_index("season")
    pd.DataFrame({"league_3pa_rate": sp["mean"], "team_sd_pp": sp.sd * 100, "team_iqr_pp": sp.iqr * 100,
                  "n_teams": h.groupby("season").size()}).reset_index().to_csv(DATA / "fig1_three_point_shift.csv", index=False)

    # 2-3. Historical diversity (H1, H2) and the distribution of H1 pair distances.
    rows, h1_pairs = [], None
    for name, spec in [("H1 shot location + corner share", H1), ("H2 + pace", H2)]:
        pairs = pair_table(h, spec)
        h1_pairs = pairs if h1_pairs is None else h1_pairs
        idx = as_index(diversity(pairs).composite, HIST_BASE)
        rows.append(pd.DataFrame({"season": idx.index, "spec": name, "index": idx.values,
                                  "rolling3": idx.rolling(3, center=True).mean().values}))
    pd.concat(rows).to_csv(DATA / "fig2_historical_diversity.csv", index=False)
    eras = {"2000-05": HIST[0:5], "2005-10": HIST[5:10], "2010-15": HIST[10:15], "2015-20": HIST[15:20],
            "2020-23": HIST[20:23], "2023-24": ["2023-24"], "2024-26": HIST[24:26]}
    era = h1_pairs.season.map({s: e for e, ss in eras.items() for s in ss})
    q = h1_pairs.composite.groupby(era).quantile([0.1, 0.25, 0.5, 0.75, 0.9]).unstack()
    q.columns = ["p10", "p25", "median", "p75", "p90"]
    q.reindex(list(eras)).rename_axis("era").reset_index().to_csv(DATA / "fig3_pair_distances.csv", index=False)

    # 4. Tracking-era diversity by dimension (S5 break-free; ball movement from S4, to 2023-24 only).
    s5 = as_index(diversity(pair_table(p, REVISED_NO_BREAK)), TRACK_BASE)
    pre = p[p.season < "2024-25"]
    s4 = as_index(diversity(pair_table(pre, REVISED)), TRACK_BASE)
    layers = s5.drop(columns="composite").assign(**{"Ball movement": s4["Ball movement"]})
    (layers.assign(Composite=s5.composite).rename_axis("season").reset_index()
     .melt(id_vars="season", var_name="dimension", value_name="index")
     .to_csv(DATA / "fig4_convergence_by_dimension.csv", index=False))

    # A1. Robustness: every specification on its own 2015-18 index, plus leave-one-franchise-out.
    def window(div):
        i = as_index(div, TRACK_BASE)
        return i[TRACK[8:11]].mean()
    specs = {
        "S1 original, all features (2015-24)": (ORIGINAL, TRACK[2:11]),
        "S2 original break-free (2015-24)": (ORIGINAL_NO_BREAK, TRACK[2:11]),
        "S3 original break-free (2015-26)": (ORIGINAL_NO_BREAK, TRACK[2:]),
        "S4 revised (2013-24)": (REVISED, TRACK[:11]),
        "S5 revised break-free (2013-26)": (REVISED_NO_BREAK, TRACK),
    }
    out = []
    for name, (spec, seasons) in specs.items():
        pairs = pair_table(p[p.season.isin(seasons)], spec)
        loo = [window(diversity(pairs[(pairs.team_a != t) & (pairs.team_b != t)]).composite) for t in p.team_abbreviation.unique()]
        out.append({"specification": name, "group": "main", "index_2021_24": window(diversity(pairs).composite),
                    "loo_min": min(loo), "loo_max": max(loo)})
    hc = [f"{t}_frequency" for t in ["isolation", "pnr_ball_handler", "pnr_roll_man", "post_up", "handoff", "off_screen", "cut", "spot_up"]]
    log = lambda c: (c, "log", [c])
    variants = {
        "Equal weight per feature": {"all": [c for items in REVISED.values() for it in items for c in ([it] if isinstance(it, str) else it[2])]},
        "Play mix as Hellinger distance": {**REVISED, "Shot creation": ["catch_shoot_three_share", "drives_per_100", ("mix", "hellinger", hc)]},
        "Shot mix as Hellinger distance": {**REVISED, "Shot selection": [("mix", "hellinger", SHOT), "corner_three_share"]},
        "Relative gaps (Aitchison + logs)": {
            "Shot selection": [("mix", "aitchison", SHOT), log("corner_three_share")],
            "Shot creation": [log("catch_shoot_three_share"), log("drives_per_100"), ("mix", "aitchison", hc)],
            "Ball movement": [log("passes_per_100"), log("avg_sec_per_touch")],
            "Tempo": [log("pace"), log("transition_frequency")],
            "Responsibility": [log(c) for c in REVISED["Responsibility"]]},
        "Raw concentration (not vs minutes)": {**REVISED, "Responsibility": ["fga_hhi", "three_pa_hhi", "possession_time_hhi"]},
        "+ FT rate and OREB%": {**REVISED, "Other": ["ft_rate", "oreb_pct"]},
    }
    for name, spec in variants.items():
        out.append({"specification": name, "group": "S4 variant", "index_2021_24": window(diversity(pair_table(pre, spec)).composite)})
    for name, ref in [("Scales from 2013-16", TRACK[:3]), ("Scales from 2021-24", TRACK[8:11])]:
        out.append({"specification": name, "group": "S4 variant", "index_2021_24": window(diversity(pair_table(pre, REVISED, ref)).composite)})
    pd.DataFrame(out).to_csv(DATA / "figA1_robustness.csv", index=False)

    # 6-8. Team level (S5).
    _, both = _distances(p, REVISED_NO_BREAK)
    t = _team_table(p, both, list(REVISED_NO_BREAK))
    key = p.season + " " + p.team_abbreviation
    z = (p[list(LABELS)] - p.groupby("season")[list(LABELS)].transform("mean")) / p.groupby("season")[list(LABELS)].transform("std")
    prof = []
    for case in ["2018-19 HOU", "2015-16 GSW"]:
        row = key == case
        prof.append(pd.DataFrame({"team_season": case, "feature": list(LABELS), "label": list(LABELS.values()),
                                  "z": z[row].iloc[0].values, "value": p.loc[row, list(LABELS)].iloc[0].values,
                                  "league_mean": p[p.season == case[:7]][list(LABELS)].mean().values}))
    pd.concat(prof).to_csv(DATA / "fig5_outlier_profiles.csv", index=False)

    t[["season", "team", "uniqueness", "distinctiveness", "rel_ortg", "w_pct"]].to_csv(DATA / "fig6_uniqueness_vs_ortg.csv", index=False)
    rng = np.random.default_rng(0)
    franchises = t.team.unique()
    draws = [np.concatenate([np.flatnonzero(t.team.values == f) for f in rng.choice(franchises, len(franchises))]) for _ in range(2000)]
    rows = []
    for subset, d in [("all", t), ("without GSW and HOU", t[~t.team.isin(["GSW", "HOU"])])]:
        r = spearmanr(d.uniqueness, d.rel_ortg).statistic
        lo, hi = (np.percentile([spearmanr(t.uniqueness.values[i], t.rel_ortg.values[i]).statistic for i in draws], [2.5, 97.5])
                  if subset == "all" else (np.nan, np.nan))
        rows.append({"subset": subset, "n": len(d), "spearman": r, "ci_low": lo, "ci_high": hi})
    pd.DataFrame(rows).to_csv(DATA / "fig6_stats.csv", index=False)

    season, case = "2023-24", "IND"
    nb = both[(both.season == season) & (both.team == case)].nsmallest(2, "composite")
    layers = list(REVISED_NO_BREAK)
    median = both[both.season == season].groupby("season")[layers + ["composite"]].median().iloc[0]
    style = pd.concat([nb.set_index("other")[layers + ["composite"]], median.rename("median pair").to_frame().T])
    style.rename_axis("comparison").reset_index().melt(id_vars="comparison", var_name="dimension", value_name="distance") \
        .to_csv(DATA / "fig7a_style_distance.csv", index=False)
    adv = load(season, "team_advanced").set_index("team_id")
    teams = [case, *nb.other]
    res = t[t.season == season].set_index("team").loc[teams]
    pd.DataFrame({"team": teams, "Offensive rating": res.off_rating.values, "eFG%": res.efg_pct.values * 100,
                  "Turnover %": adv.loc[res.team_id, "tm_tov_pct"].values * 100, "Offensive rebound %": adv.loc[res.team_id, "oreb_pct"].values * 100,
                  "FTA per FGA": p[(p.season == season)].set_index("team_abbreviation").loc[teams, "ft_rate"].values}) \
        .melt(id_vars="team", var_name="metric").to_csv(DATA / "fig7b_results.csv", index=False)


# ---------------------------------------------------------------- drawing

def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRAY)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(axis="y", color="#eeeeee", lw=0.8)
    ax.set_axisbelow(True)


def _frame(fig, title, subtitle, note):
    fig.text(0.01, 0.985, title, ha="left", va="top", fontsize=13, weight="bold", color=TEXT)
    fig.text(0.01, 0.935, subtitle, ha="left", va="top", fontsize=9.5, color=MUTED)
    fig.text(0.01, 0.012, f"{note}\n{SOURCE}", ha="left", va="bottom", fontsize=7, color=MUTED)


def _save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


def _season_ticks(ax, seasons, step=5):
    ax.set_xticks(range(0, len(seasons), step), seasons[::step])


def draw() -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans"})

    # 1
    d = pd.read_csv(DATA / "fig1_three_point_shift.csv")
    x = range(len(d))
    fig, (a, b) = plt.subplots(2, 1, figsize=(8, 6), sharex=True, gridspec_kw={"hspace": 0.35})
    fig.subplots_adjust(top=0.84, bottom=0.13, left=0.08, right=0.97)
    a.plot(x, d.league_3pa_rate * 100, color=BLUE, lw=2)
    a.set_title("League average: share of shots from three (%)", loc="left", fontsize=9, color=TEXT)
    a.set_ylim(0, 50)
    b.plot(x, d.team_sd_pp, color=ORANGE, lw=2)
    b.set_title("Gap between teams: SD of team 3PA rates (percentage points)", loc="left", fontsize=9, color=TEXT)
    b.set_ylim(0, 6)
    for ax in (a, b):
        _style(ax)
        ax.axvline(HIST.index("2015-16"), color=GRAY, lw=1, ls="--")
    a.annotate(f"{d.league_3pa_rate.iloc[0]:.0%}", (0, d.league_3pa_rate.iloc[0] * 100), xytext=(0, 8), textcoords="offset points", fontsize=8, color=TEXT)
    a.annotate(f"{d.league_3pa_rate.max():.0%}", (d.league_3pa_rate.idxmax(), d.league_3pa_rate.max() * 100), xytext=(-10, 8), textcoords="offset points", fontsize=8, color=TEXT)
    b.text(HIST.index("2015-16") + 0.3, 0.5, "2015-16", fontsize=7.5, color=MUTED)
    _season_ticks(b, list(d.season))
    _frame(fig, "Everyone shoots more threes; the gap between teams barely moved",
           "League three-point rate more than doubled since 2000-01, while the spread across teams stayed around 4 points",
           "Historical measure (shot location). 29 teams in 2000-01 to 2003-04, 30 after.")
    _save(fig, FIG / "fig1_three_point_shift.png")

    # 2
    d = pd.read_csv(DATA / "fig2_historical_diversity.csv")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.08, right=0.8)
    for (name, g), c in zip(d.groupby("spec", sort=False), [BLUE, AQUA]):
        x = range(len(g))
        ax.plot(x, g["index"], color=c, lw=1, alpha=0.45)
        ax.plot(x, g.rolling3, color=c, lw=2.5)
        last = g.rolling3.last_valid_index()
        ax.text(len(g) - 1.6, g.rolling3[last], name, color=TEXT, fontsize=8, va="center")
    ax.axhline(100, color=GRAY, lw=1)
    ax.axvline(HIST.index("2015-16"), color=GRAY, lw=1, ls="--")
    ax.text(HIST.index("2015-16") + 0.3, 122, "2015-16", fontsize=7.5, color=MUTED)
    low = d[(d.season == "2023-24") & (d.spec.str.startswith("H1"))]["index"].iloc[0]
    ax.annotate("2023-24: least diverse\nseason since 2000-01", (HIST.index("2023-24"), low), xytext=(-110, -5),
                textcoords="offset points", fontsize=7.5, color=TEXT, arrowprops={"arrowstyle": "-", "color": GRAY})
    ax.set(ylim=(55, 130), xlim=(-0.5, len(HIST) - 0.5))
    ax.set_ylabel("Diversity index (2000-15 average = 100)", fontsize=8, color=MUTED)
    _style(ax)
    _season_ticks(ax, HIST)
    _frame(fig, "Teams' shot profiles have converged since the late 2000s",
           "Mean distance between teams' shot profiles; thin lines = single seasons, thick = 3-season averages",
           HISTORICAL_NOTE + ". Fixed scales across all seasons.")
    _save(fig, FIG / "fig2_historical_diversity.png")

    # 3
    d = pd.read_csv(DATA / "fig3_pair_distances.csv")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.08, right=0.97)
    for i, r in d.iterrows():
        ax.plot([i, i], [r.p10, r.p90], color=LIGHT, lw=6, solid_capstyle="round")
        ax.plot([i, i], [r.p25, r.p75], color=BLUE, lw=6, solid_capstyle="round")
        ax.plot(i, r["median"], "o", ms=8, color="white", mec=TEXT, mew=1.5)
    ax.set_xticks(range(len(d)), d.era)
    ax.set_ylabel("Distance between two teams (fixed scale)", fontsize=8, color=MUTED)
    ax.set_ylim(0, None)
    _style(ax)
    ax.text(len(d) - 0.5, d.p90.max(), "light bar: 10th-90th percentile\nblue bar: 25th-75th\ndot: median pair",
            fontsize=7.5, color=MUTED, ha="right", va="top")
    _frame(fig, "The typical pair of teams moved closer, not only the extremes",
           "Distribution of shot-profile distances between all pairs of teams in the same season, by era",
           HISTORICAL_NOTE + ". 406-435 pairs per season.")
    _save(fig, FIG / "fig3_pair_distances.png")

    # 4
    d = pd.read_csv(DATA / "fig4_convergence_by_dimension.csv")
    dims = ["Shot selection", "Shot creation", "Ball movement", "Tempo", "Responsibility", "Composite"]
    fig, axes = plt.subplots(2, 3, figsize=(9, 5.6), sharey=True, sharex=True)
    fig.subplots_adjust(top=0.82, bottom=0.19, left=0.07, right=0.98, hspace=0.35, wspace=0.12)
    brk = TRACK.index("2024-25") - 0.5
    for ax, dim in zip(axes.flat, dims):
        g = d[d.dimension == dim].set_index("season").reindex(TRACK)
        ax.axvspan(brk, len(TRACK) - 0.5, color="#f4f4f4", lw=0)
        ax.axhline(100, color=GRAY, lw=1)
        ax.plot(range(len(TRACK)), g["index"], color=TEXT if dim == "Composite" else BLUE, lw=2, marker="o", ms=3)
        title = {"Ball movement": "Ball movement (to 2023-24)", "Composite": "Composite (4 break-free dimensions)"}.get(dim, dim)
        ax.set_title(title, loc="left", fontsize=9, color=TEXT)
        _style(ax)
        ax.set_ylim(60, 125)
        ax.set_xticks([0, 4, 8, 12], [TRACK[i] for i in (0, 4, 8, 12)])
    axes[0, 0].set_ylabel("Index (2015-18 = 100)", fontsize=8, color=MUTED)
    axes[1, 0].set_ylabel("Index (2015-18 = 100)", fontsize=8, color=MUTED)
    axes[0, 2].text(brk + 0.2, 121, "tracking\nbreak", fontsize=7, color=MUTED, va="top")
    _frame(fig, "Tempo and ball movement converged most; half-court shot creation least",
           "Mean distance between teams on each dimension, indexed to 2015-18",
           TRACKING_NOTE + ", break-free features. Shaded: after the 2024-25 tracking change.\n"
           "Ball movement uses tracking features hit by that change, so it is shown to 2023-24 only and is not in the composite.")
    _save(fig, FIG / "fig4_convergence_by_dimension.png")

    # 5
    d = pd.read_csv(DATA / "fig5_outlier_profiles.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 5.6), sharey=True)
    fig.subplots_adjust(top=0.84, bottom=0.16, left=0.26, right=0.98, wspace=0.08)
    order = list(LABELS.values())[::-1]
    for ax, (case, g) in zip(axes, d.groupby("team_season", sort=False)):
        g = g.set_index("label").loc[order]
        ax.barh(range(len(g)), g.z, color=[BLUE if v > 0 else ORANGE for v in g.z], height=0.65)
        ax.axvline(0, color=TEXT, lw=0.8)
        for v in (-1.5, 1.5):
            ax.axvline(v, color=GRAY, lw=0.8, ls=":")
        ax.set_title(case.replace("HOU", "Houston").replace("GSW", "Golden State"), loc="left", fontsize=10, color=TEXT)
        ax.set_xlim(-5, 5)
        _style(ax)
        ax.grid(axis="x", color="#eeeeee")
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("SD from that season's league average", fontsize=8, color=MUTED)
    axes[0].set_yticks(range(len(order)), order, fontsize=8)
    _frame(fig, "Two outliers, two different identities",
           "Each team compared with its own season; dotted lines mark ±1.5 SD",
           TRACKING_NOTE + ". Play types are shares of half-court possessions.")
    _save(fig, FIG / "fig5_outlier_profiles.png")

    # 6
    d = pd.read_csv(DATA / "fig6_uniqueness_vs_ortg.csv")
    st = pd.read_csv(DATA / "fig6_stats.csv").set_index("subset")
    fig, ax = plt.subplots(figsize=(8, 5.2))
    fig.subplots_adjust(top=0.8, bottom=0.16, left=0.09, right=0.97)
    other = d[~d.team.isin(["GSW", "HOU"])]
    ax.scatter(other.uniqueness, other.rel_ortg, s=14, color=GRAY, alpha=0.6, lw=0, label="Other teams")
    for team, c, name in [("GSW", BLUE, "Golden State"), ("HOU", ORANGE, "Houston")]:
        g = d[d.team == team]
        ax.scatter(g.uniqueness, g.rel_ortg, s=30, color=c, edgecolor="white", lw=1, label=name)
    ax.axhline(0, color=GRAY, lw=1)
    a, w = st.loc["all"], st.loc["without GSW and HOU"]
    ax.text(0.98, 0.04, f"Spearman ρ = {a.spearman:.2f} (95% interval {a.ci_low:.2f} to {a.ci_high:.2f}, franchises resampled)\n"
            f"without Golden State and Houston: ρ = {w.spearman:.2f}", transform=ax.transAxes, ha="right", fontsize=7.5, color=TEXT)
    ax.set_xlabel("Uniqueness: mean distance to the 3 most similar teams that season", fontsize=8, color=MUTED)
    ax.set_ylabel("Offensive rating vs league average", fontsize=8, color=MUTED)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    _style(ax)
    _frame(fig, "Unique offenses are only loosely tied to better results",
           "390 team-seasons: stylistic uniqueness vs offensive rating relative to the league",
           TRACKING_NOTE + " (break-free). Offensive rating is never part of the style measure.")
    _save(fig, FIG / "fig6_uniqueness_vs_ortg.png")

    # 7
    s = pd.read_csv(DATA / "fig7a_style_distance.csv")
    r = pd.read_csv(DATA / "fig7b_results.csv")
    metrics = list(dict.fromkeys(r.metric))
    teams = list(dict.fromkeys(r.team))
    colors = dict(zip(teams, [BLUE, ORANGE, AQUA]))
    fig = plt.figure(figsize=(9, 5.4))
    fig.subplots_adjust(top=0.82, bottom=0.21, left=0.15, right=0.98)
    gs = fig.add_gridspec(len(metrics), 2, width_ratios=[1.1, 1], wspace=0.45, hspace=0.9)
    ax = fig.add_subplot(gs[:, 0])
    dims = list(dict.fromkeys(s.dimension))
    comps = list(dict.fromkeys(s.comparison))
    for j, comp in enumerate(comps):
        g = s[s.comparison == comp].set_index("dimension").loc[dims]
        ax.barh(np.arange(len(dims)) + (j - 1) * 0.26, g.distance, height=0.24,
                color=colors.get(comp, LIGHT), label=f"Indiana vs {comp}" if comp in colors else "Median pair, 2023-24")
    ax.set_yticks(range(len(dims)), [d.capitalize() for d in dims], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Style distance (fixed scale)", fontsize=8, color=MUTED)
    ax.set_title("Style: closer than a typical pair on every dimension but responsibility", loc="left", fontsize=8.5, color=TEXT)
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.1), ncol=3)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#eeeeee")
    for i, m in enumerate(metrics):
        a = fig.add_subplot(gs[i, 1])
        g = r[r.metric == m].set_index("team").loc[teams]
        mid, span = g.value.mean(), MIN_SPAN[m]
        half = max(span, g.value.max() - g.value.min()) / 2 * 1.3
        a.hlines(0, mid - half, mid + half, color=LIGHT, lw=1)
        fmt = "{:.2f}" if m == "FTA per FGA" else "{:.1f}"
        same = g.value.max() - g.value.min() < span * 0.1
        for k, team in enumerate(g.sort_values("value").index):
            a.plot(g.value[team], 0, "o", ms=9, color=colors[team], mec="white", mew=1.2)
            if not same:
                a.annotate(fmt.format(g.value[team]), (g.value[team], 0), xytext=(0, 7 if k % 2 == 0 else -14),
                           textcoords="offset points", ha="center", fontsize=7, color=TEXT)
        if same:
            a.annotate("all three " + fmt.format(g.value.mean()), (mid, 0), xytext=(0, 7), textcoords="offset points",
                       ha="center", fontsize=7, color=TEXT)
        a.set_xlim(mid - half, mid + half)
        a.set_ylim(-1, 1)
        a.set_xticks([])
        a.set_yticks([])
        a.set_title(m, loc="left", fontsize=8, color=TEXT, pad=2)
        for sp in a.spines.values():
            sp.set_visible(False)
    fig.text(0.575, 0.86, "Results: blue Indiana, orange WAS, aqua SAS", fontsize=8.5, color=TEXT)
    _frame(fig, "Same style, different results: 2023-24 Indiana and its closest matches",
           "Indiana's two most similar offenses that season scored 10-11 fewer points per 100 possessions",
           TRACKING_NOTE + " (break-free). Results shown only after style distances are computed.")
    _save(fig, FIG / "fig7_same_style_different_results.png")

    # A1
    d = pd.read_csv(DATA / "figA1_robustness.csv")
    fig, ax = plt.subplots(figsize=(8, 5.4))
    fig.subplots_adjust(top=0.8, bottom=0.16, left=0.4, right=0.97)
    y = np.arange(len(d))[::-1]
    for yi, (_, row) in zip(y, d.iterrows()):
        if pd.notna(row.get("loo_min")):
            ax.plot([row.loo_min, row.loo_max], [yi, yi], color=LIGHT, lw=6, solid_capstyle="round")
        ax.plot(row.index_2021_24, yi, "o", ms=7, color=BLUE if row.group == "main" else AQUA, mec="white")
        ax.text(row.index_2021_24 + 0.6, yi, f"{row.index_2021_24:.0f}", va="center", fontsize=7, color=TEXT)
    ax.axvline(100, color=GRAY, lw=1)
    ax.set_yticks(y, d.specification, fontsize=8)
    ax.set_xlim(70, 105)
    ax.set_xlabel("Diversity in 2021-24 (each specification's 2015-18 average = 100)", fontsize=8, color=MUTED)
    _style(ax)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#eeeeee")
    _frame(fig, "Appendix: the decline holds in every specification",
           "Blue: main specifications, grey bar = range when any one franchise is dropped from every season.\nAqua: variants of S4 (weights, distances, scaling, extra features).",
           "Tracking-era measures, 2013-14 to 2025-26. Each specification compared only with itself.")
    _save(fig, APPENDIX / "figA1_robustness.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draw", action="store_true", help="redraw from figures/data without recomputing")
    if not parser.parse_args().draw:
        export()
    draw()
