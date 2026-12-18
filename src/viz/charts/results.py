"""13-15: style and results, and the 2024-26 rebound (tracking-era framework, break-free version).

Drawn by `python -m src.viz`.
"""
from src.viz.style import (axes, BG, BLUE, BURGUNDY, compact, CONTEXT, FAINT, GREEN, GRID, header, INK, INK2, INK3, line,
                           legend, NAME, NBA_SYNERGY, NOTE_PT, OCHRE, read, season, SMALL_PT, text, TEXT, TEXT_MED,
                           TEXT_SEMI, ticks, W, wrap)
from src.viz.charts.teams import _label


def c13(w=W):
    d = read("09_team_seasons")
    st = read("13_uniqueness_stats").set_index("outcome")
    good = d[d.rel_ortg > 3].nlargest(3, "uniqueness")
    bad = d[d.rel_ortg < -3].nlargest(2, "uniqueness")

    def draw(fig):
        m = fig.margin
        y = header(fig, "Unique Offenses Are Only Loosely Linked to Better Scoring",
                   "Uniqueness vs offensive rating relative to the league, 2013–14 to 2025–26.")
        y -= 0.12
        legend(fig, m, y - 0.08, [("dot", BLUE, "Golden State"), ("dot", BURGUNDY, "Houston"), ("dot", CONTEXT, "Other teams")])
        y -= 0.45
        ph = 3.5
        ax = axes(fig, m + 0.42, y - ph, fig.W - 2 * m - 0.42 - 0.1, ph)
        ax.axhline(0, color=INK3, lw=0.9, zorder=1)
        o = d[~d.team.isin(["GSW", "HOU"])]
        ax.scatter(o.uniqueness, o.rel_ortg, s=16, color=CONTEXT, alpha=0.7, lw=0, zorder=2)
        for team, c in [("GSW", BLUE), ("HOU", BURGUNDY)]:
            g = d[d.team == team]
            ax.scatter(g.uniqueness, g.rel_ortg, s=30, color=c, lw=0.8, edgecolor=BG, zorder=4)
        for (_, r), xy in zip(list(good.iterrows()) + list(bad.iterrows()), [(0, 12), (8, -2), (0, -13), (8, -4), (8, 4)]):
            ax.annotate(_label(r.team, r.season), (r.uniqueness, r.rel_ortg), xytext=xy, textcoords="offset points",
                        ha="center" if xy[0] == 0 else "left", va="center", size=NOTE_PT + 0.5, color=INK,
                        fontproperties=TEXT_MED)
        ax.set(xlim=(0.4, 1.8), ylim=(-13, 13))
        ax.set_yticks([-10, -5, 0, 5, 10], ["−10", "−5", "0", "+5", "+10"])
        ax.set_xticks([0.4, 0.8, 1.2, 1.6])
        ticks(ax, grid="both")
        text(fig, m, y + 0.05, "Offensive rating vs league average (points per 100 possessions)", NOTE_PT, TEXT, INK3, va="bottom")
        text(fig, fig.W - m, y - ph - 0.3, "Uniqueness: style distance to the 3 most similar teams that season", NOTE_PT,
             TEXT, INK3, va="top", ha="right")
        y -= ph + 0.65
        a, wp = st.loc["rel_ortg"], st.loc["w_pct"]
        for s in [f"Rank correlation with offensive rating: {a.spearman:.2f} (95% interval {a.ci_low:.2f} to {a.ci_high:.2f}); "
                  f"{a.spearman_without_gsw_hou:.2f} without Golden State and Houston",
                  f"With win percentage: {wp.spearman:.2f} ({wp.ci_low:.2f} to {wp.ci_high:.2f}); "
                  f"{wp.spearman_without_gsw_hou:.2f} without them"]:
            text(fig, m, y, s.replace("-0", "−0"), SMALL_PT, TEXT, INK2, va="top")
            y -= 0.22
        return y - 0.05

    note = ("Ratings are joined after style is measured. Intervals resample whole franchises. An association, "
            "not a cause.")
    return compact(draw, note, NBA_SYNERGY, w)


def c14(w=W):
    s = read("14_style_distance")
    r = read("14_results")
    others = [c for c in dict.fromkeys(s.comparison) if c != "median pair"]
    colors = {"IND": GREEN, others[0]: INK2, others[1]: INK2}
    dims = [d for d in dict.fromkeys(s.dimension) if d != "composite"] + ["composite"]
    metrics = list(dict.fromkeys(r.metric))

    def marker(ax, x, yi, team):
        if team == "IND":
            ax.plot(x, yi, "o", ms=9, color=GREEN, mec=BG, mew=1, zorder=5, clip_on=False)
        elif team == others[0]:
            ax.plot(x, yi, "o", ms=6.5, color=INK2, mec=BG, mew=0.8, zorder=4, clip_on=False)
        else:
            ax.plot(x, yi, "o", ms=6.5, mfc=BG, mec=INK2, mew=1.6, zorder=4, clip_on=False)

    def draw(fig):
        m = fig.margin
        y = header(fig, "Similar Style, Different Results",
                   "2023–24 Indiana against its two closest stylistic matches.")
        y -= 0.12
        legend(fig, m, y - 0.08, [("dot", GREEN, "Indiana"), ("dot", INK2, NAME[others[0]]), ("ring", INK2, NAME[others[1]]),
                                  ("dash", INK3, "Typical pair that season")])
        y -= 0.45
        lab, val = 1.85, 1.35
        x0, pw = m + lab, fig.W - 2 * m - lab - val
        row = 0.3
        # style
        text(fig, m, y, "STYLE  ·  DISTANCE FROM INDIANA", 7.5, TEXT_SEMI, INK3, va="top")
        y -= 0.3
        h = row * len(dims)
        ax = axes(fig, x0, y - h, pw, h)
        ax.set(xlim=(0, 2), ylim=(len(dims) - 0.5, -0.5))
        ax.set_yticks([])
        ax.set_xticks([0, 0.5, 1, 1.5, 2])
        ticks(ax, grid="x")
        for i, dim in enumerate(dims):
            g = s[s.dimension == dim].set_index("comparison").distance
            ax.plot([0, 2], [i, i], color=FAINT, lw=4, solid_capstyle="round", zorder=1)
            ax.plot([g["median pair"]] * 2, [i - 0.3, i + 0.3], color=INK3, lw=1.2, ls=(0, (2, 1.5)), zorder=2)
            for t in others:
                marker(ax, g[t], i, t)
            yy = y - row * (i + 0.5)
            text(fig, m + 0.1, yy, "All four combined" if dim == "composite" else dim, SMALL_PT,
                 TEXT_SEMI if dim == "composite" else TEXT, INK, va="center")
            text(fig, fig.W - m, yy, f"{g[others[0]]:.2f} · {g[others[1]]:.2f} · typical {g['median pair']:.2f}", NOTE_PT,
                 TEXT, INK2, va="center", ha="right")
        y -= h + 0.45
        # results
        text(fig, m, y, "RESULTS  ·  EACH ROW ON ITS OWN SCALE", 7.5, TEXT_SEMI, INK3, va="top")
        y -= 0.3
        h = row * len(metrics)
        ax = axes(fig, x0, y - h, pw, h)
        ax.set(xlim=(0, 1), ylim=(len(metrics) - 0.5, -0.5))
        ax.set_yticks([])
        ax.set_xticks([])
        for i, mt in enumerate(metrics):
            g = r[r.metric == mt].set_index("team").value
            span = max({"Offensive rating": 14, "eFG%": 6, "Turnover %": 3, "Offensive rebound %": 6,
                        "FTA per FGA": 0.06}[mt], g.max() - g.min()) * 1.3
            lo = g.mean() - span / 2
            ax.plot([0, 1], [i, i], color=FAINT, lw=4, solid_capstyle="round", zorder=1)
            for t in g.index:
                marker(ax, (g[t] - lo) / span, i, t)
            fmt = "{:.2f}" if mt == "FTA per FGA" else "{:.1f}"
            yy = y - row * (i + 0.5)
            text(fig, m + 0.1, yy, mt, SMALL_PT, TEXT_SEMI if mt == "Offensive rating" else TEXT, INK, va="center")
            text(fig, fig.W - m, yy, " · ".join(fmt.format(g[t]) for t in ["IND", *others]), NOTE_PT, TEXT, INK2,
                 va="center", ha="right")
        text(fig, fig.W - m, y + 0.06, "IND · " + " · ".join(others), NOTE_PT, TEXT_SEMI, INK3, va="bottom", ha="right")
        return y - h - 0.2

    note = ("Lower distance = more alike; typical pair = 2023–24 median. Indiana's edge was shooting and "
            "turnovers; no causal claim.")
    return compact(draw, note, NBA_SYNERGY, w)


def c15(w=W):
    d = read("15_rebound_by_dimension").set_index("dimension")
    t = read("15_rebound_teams")
    top = t.head(5)
    cols = ["2021–23", "2023–24", "2024–26"]
    names = {"composite": "All four combined"}

    def draw(fig):
        m = fig.margin
        y = header(fig, "Diversity Has Partly Returned",
                   "Average distance between teams by dimension (2015–18 = 100).")
        y -= 0.12
        legend(fig, m, y - 0.08, [("ring", INK3, "2021–23 average"), ("diamond", CONTEXT, "2023–24"),
                                  ("dot", OCHRE, "2024–26 average")])
        y -= 0.45
        lab, val = 1.85, 0.6
        x0, pw = m + lab, fig.W - 2 * m - lab - val
        row = 0.36
        order = ["Shot selection", "Shot creation", "Tempo", "Responsibility", "composite"]
        h = row * len(order)
        ax = axes(fig, x0, y - h, pw, h)
        ax.set(xlim=(60, 110), ylim=(len(order) - 0.5, -0.5))
        ax.set_yticks([])
        ax.set_xticks([60, 70, 80, 90, 100, 110])
        ax.xaxis.set_ticks_position("top")
        ticks(ax, grid="x")
        ax.axvline(100, color=INK3, lw=0.9, ls=(0, (3, 2)))
        for i, dim in enumerate(order):
            a, b, c = d.loc[dim, cols]
            ax.plot([min(a, b, c), max(a, b, c)], [i, i], color=GRID, lw=3, solid_capstyle="round", zorder=1)
            ax.plot(a, i, "o", ms=7, mfc=BG, mec=INK3, mew=1.5, zorder=3)
            ax.plot(b, i, "D", ms=5.5, color=CONTEXT, zorder=3)
            ax.plot(c, i, "o", ms=8, color=OCHRE, mec=BG, mew=0.8, zorder=4)
            yy = y - row * (i + 0.5)
            text(fig, m, yy, names.get(dim, dim), SMALL_PT + 0.5, TEXT_SEMI, INK, va="center")
            diff = c - a
            text(fig, fig.W - m, yy, f"{diff:+.0f}".replace("-", "−"), SMALL_PT, TEXT_SEMI, INK, va="center", ha="right")
        text(fig, fig.W - m, y + 0.3, "vs 2021–23", NOTE_PT, TEXT, INK3, va="bottom", ha="right")
        y -= h + 0.5
        text(fig, m, y, "TEAMS ADDING THE MOST DIVERSITY IN 2025–26", 7.5, TEXT_SEMI, INK3, va="top")
        y -= 0.3
        h2 = 0.3 * len(top)
        ax = axes(fig, x0, y - h2, pw, h2)
        ax.set(xlim=(0.9, 2.0), ylim=(len(top) - 0.5, -0.5))
        ax.set_yticks([])
        ax.set_xticks([1.0, 1.2, 1.4, 1.6, 1.8, 2.0])
        ticks(ax, grid="x")
        for i, (_, r) in enumerate(top.iterrows()):
            c = OCHRE if r.team == "MIA" else INK2
            ax.annotate("", (r.distinctiveness_2025_26, i), (r.distinctiveness_2021_23, i),
                        arrowprops={"arrowstyle": "-|>,head_length=0.35,head_width=0.18", "color": c, "lw": 1.4,
                                    "shrinkA": 4, "shrinkB": 4})
            ax.plot(r.distinctiveness_2021_23, i, "o", ms=6, mfc=BG, mec=INK3, mew=1.4, zorder=4)
            ax.plot(r.distinctiveness_2025_26, i, "o", ms=7, color=c, mec=BG, mew=0.8, zorder=4)
            yy = y - 0.3 * (i + 0.5)
            text(fig, m, yy, NAME.get(r.team, r.team), SMALL_PT, TEXT_SEMI if r.team == "MIA" else TEXT, INK, va="center")
            text(fig, fig.W - m, yy, f"+{r.diversity_added_2025_26:.3f}", NOTE_PT, TEXT, INK2, va="center", ha="right")
        text(fig, x0, y - h2 - 0.25, "Distinctiveness: 2021–23 average to 2025–26", NOTE_PT, TEXT, INK3, va="top")
        return y - h2 - 0.45

    note = ("Ball movement excluded after the 2024–25 tracking change. Right column: diversity lost if the team is "
            "removed. Two seasons are not a trend.")
    return compact(draw, note, NBA_SYNERGY, w)


LABEL16 = {"three_point_rate": ("Three-point rate", "%"), "restricted_area_rate": ("Rim rate", "%"),
           "paint_non_ra_rate": ("Paint (non-rim) rate", "%"), "midrange_rate": ("Midrange rate", "%"),
           "corner_three_share": ("Corner share of 3s", "%"), "catch_shoot_three_share": ("Catch-and-shoot share of 3s", "%"),
           "hc_pnr_ball_handler": ("P&R ball handler", "%"), "hc_pnr_roll_man": ("P&R roll man", "%"),
           "hc_handoff": ("Handoffs", "%"), "hc_cut": ("Cuts", "%"), "hc_isolation": ("Isolation", "%"),
           "hc_post_up": ("Post-ups", "%"), "hc_off_screen": ("Off-screen", "%"), "hc_spot_up": ("Spot-ups", "%"),
           "pace": ("Pace", ""), "transition_frequency": ("Transition frequency", "%"),
           "fga_hhi_per_minutes": ("Shot concentration", "x"), "three_pa_hhi_per_minutes": ("Three-point concentration", "x")}


def c16(w=W):
    """Closest pair of team-seasons from different seasons: 2013-14 Atlanta and 2016-17 Sacramento."""
    d = read("16_pair_profile")
    res = read("16_pair_results").set_index(["season", "team_abbreviation"])
    top = read("16_closest_pairs")
    rob = read("16_pair_robustness")
    pair = top[(top.scale == "absolute") & (top.list == "different seasons")].iloc[0]
    rel_rank = rob[(rob.scale == "relative") & (rob.spec == "S5 main") & (rob.pair.str.startswith(pair.team_a))].iloc[0]
    teams = [(pair.season_a, pair.team_a, BURGUNDY, "dot"), (pair.season_b, pair.team_b, BLUE, "ring")]
    # four half-court play types with the largest gaps from the 2013-26 average (rule, not hand-picked)
    hc = d[d.feature.str.startswith("hc_")].assign(g=lambda t: (t.a_z.abs() + t.b_z.abs()) / 2).nlargest(4, "g").feature
    d = d[~d.feature.str.startswith("hc_") | d.feature.isin(hc)]
    narrow = w < 5

    def fmt(f, v):
        unit = LABEL16[f][1]
        return f"{v * 100:.1f}" if unit == "%" else f"{v:.1f}" if unit == "" else f"{v:.2f}"

    def draw(fig):
        m = fig.margin
        y = header(fig, "Three Seasons Apart, Almost the Same Offense",
                   f"{_label(pair.team_a, pair.season_a)} and {_label(pair.team_b, pair.season_b)}: the closest pair "
                   "of team-seasons from different seasons, 2013–14 to 2025–26.")
        y -= 0.12
        stat = (f"Style distance {pair.composite:.2f} (typical pair {pair.median_pair:.2f}), #{int(pair['rank'])} of "
                f"{int(rob['of'].max()):,} pairs. Relative to their own leagues: #{int(rel_rank['rank']):,}.")
        stat = wrap(stat, fig.W - 2 * m, SMALL_PT)
        text(fig, m, y, stat, SMALL_PT, TEXT_SEMI, INK, va="top", linespacing=1.3)
        y -= SMALL_PT * 1.3 * (stat.count("\n") + 1) / 72 + 0.18
        items = []
        for s, t, c, kind in teams:
            items.append((kind, c, _label(t, s)))
        x = legend(fig, m, y, items, size=SMALL_PT)
        if not narrow:
            line(fig, [x, x], [y - 0.07, y + 0.07], INK3, 1.2)
            text(fig, x + 0.06, y, "their season's league average", SMALL_PT, TEXT, INK2, va="center")
            y -= 0.3
        else:
            y -= 0.22
            line(fig, [m + 0.06, m + 0.06], [y - 0.07, y + 0.07], INK3, 1.2)
            text(fig, m + 0.18, y, "each team's league average that season", SMALL_PT, TEXT, INK2, va="center")
            y -= 0.3
        lab = 1.55 if narrow else 1.95
        vals = 0.75 if narrow else 0.95
        x0, pw = m + lab, fig.W - 2 * m - lab - vals
        row = 0.215
        text(fig, x0 + pw / 2, y, "Gap from the 2013–26 average (SD)", NOTE_PT, TEXT, INK3, va="top", ha="center")
        text(fig, fig.W - m, y, f"{pair.team_a} · {pair.team_b}", NOTE_PT, TEXT_SEMI, INK3, va="top", ha="right")
        y -= 0.24
        for dim, g in d.groupby("dimension", sort=False):
            text(fig, m, y, dim.upper(), 7.5, TEXT_SEMI, INK3, va="top")
            y -= 0.2
            h = row * len(g)
            ax = axes(fig, x0, y - h, pw, h)
            ax.set(xlim=(-2.6, 2.6), ylim=(len(g) - 0.5, -0.5), yticks=[])
            ax.set_xticks([-2, -1, 0, 1, 2], [] if dim != "Responsibility" else ["−2", "−1", "0", "+1", "+2"])
            ticks(ax, NOTE_PT, grid="x")
            ax.axvline(0, color=CONTEXT, lw=0.9, zorder=1)
            for i, r in enumerate(g.itertuples()):
                ax.plot([r.a_z, r.b_z], [i, i], color=GRID, lw=3, solid_capstyle="round", zorder=1)
                for tag, (s, t, c, kind) in zip("ab", teams):
                    lz = getattr(r, f"{tag}_league_z")
                    ax.plot([lz, lz], [i - 0.28, i + 0.28], color=c, lw=1.3, alpha=0.75, zorder=2, clip_on=False)
                    z = getattr(r, f"{tag}_z")
                    ax.plot(z, i, "o", ms=7, mfc=c if kind == "dot" else BG, mec=c, mew=1.6, zorder=3 + (tag == "a"),
                            clip_on=False)
                yy = y - row * (i + 0.5)
                text(fig, m, yy, LABEL16[r.feature][0], SMALL_PT, TEXT, INK, va="center")
                text(fig, fig.W - m, yy, f"{fmt(r.feature, r.a_value)} · {fmt(r.feature, r.b_value)}", SMALL_PT, TEXT,
                     INK2, va="center", ha="right")
            y -= h + 0.14
        y -= 0.12
        ra, rb = res.loc[(pair.season_a, pair.team_a)], res.loc[(pair.season_b, pair.team_b)]
        rec = lambda r: f"{round(r.w_pct * r.gp)}–{round(r.gp - r.w_pct * r.gp)}, ORtg {r.rel_ortg:+.1f} vs league"
        res_txt = (f"Results, not part of the distance: {NAME[pair.team_a]} {rec(ra)}; {NAME[pair.team_b]} {rec(rb)}.")
        res_txt = wrap(res_txt.replace("ORtg -", "ORtg −"), fig.W - 2 * m, SMALL_PT)
        text(fig, m, y, res_txt, SMALL_PT, TEXT, INK2, va="top", linespacing=1.3)
        return y - SMALL_PT * 1.3 * (res_txt.count("\n") + 1) / 72 - 0.1

    note = ("Revised break-free framework, fixed scales; same franchise excluded. Play types: shares of half-court possessions, "
            "the four with the largest gaps shown. Concentration: relative to minutes.")
    return compact(draw, note, NBA_SYNERGY, w, gap=0.12)
