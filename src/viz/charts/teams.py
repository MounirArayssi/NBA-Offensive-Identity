"""09-12: distinctive and unique offenses (tracking-era framework, break-free version).

Drawn by `python -m src.viz`.
"""
import numpy as np

from src.viz.style import (axes, BG, BLUE, BURGUNDY, compact, CONTEXT, FAINT, header, INK, INK2, INK3, legend, line,
                           NAME, NBA_SYNERGY, NOTE_PT, OCHRE, read, season, season_ticks, SMALL_PT, text, TEXT,
                           TEXT_MED, TEXT_SEMI, ticks, W, year)

FRAMEWORK = "Tracking-era measure on fixed scales, without the tracking stats affected in 2024–25."


def _label(team, s):
    return f"{NAME.get(team, team)} {season(s)}"


def c09(w=W):
    d = read("09_team_seasons")
    d["x"] = d.season.map(year)
    rng = np.random.default_rng(2)
    hi = {("2018-19", "HOU"): BURGUNDY, ("2015-16", "GSW"): BLUE, ("2016-17", "GSW"): BLUE, ("2025-26", "MIA"): OCHRE}

    def draw(fig):
        m = fig.margin
        y = header(fig, "No Recent Offense Stands Apart Like Houston or Golden State",
                   "Each team-season's average style distance from the rest of the league that season.")
        y -= 0.12
        legend(fig, m, y - 0.08, [("dot", CONTEXT, "Team-season"), ("line", INK2, "Most distinctive team"),
                                  ("dash", INK3, "Median team")])
        y -= 0.45
        ph = 3.3
        ax = axes(fig, m + 0.35, y - ph, fig.W - 2 * m - 0.35 - 0.2, ph)
        ax.axvspan(2023.5, 2025.5, color=FAINT, lw=0, zorder=0)
        jit = rng.uniform(-0.2, 0.2, len(d))
        ax.scatter(d.x + jit, d.distinctiveness, s=14, color=CONTEXT, alpha=0.7, lw=0, zorder=2)
        g = d.groupby("x").distinctiveness
        ax.plot(g.max().index, g.max().values, color=INK2, lw=1.2, zorder=3)
        ax.plot(g.median().index, g.median().values, color=INK3, lw=1.2, ls=(0, (3, 2)), zorder=3)
        for (s, t), c in hi.items():
            r = d[(d.season == s) & (d.team == t)].iloc[0]
            ax.plot(r.x, r.distinctiveness, "o", ms=7.5, color=c, mec=BG, mew=1, zorder=5)
        for (s, t), dx, dy, ha in [(("2018-19", "HOU"), 10, 4, "left"), (("2015-16", "GSW"), -10, 6, "right"),
                                   (("2025-26", "MIA"), -10, 6, "right")]:
            r = d[(d.season == s) & (d.team == t)].iloc[0]
            ax.annotate(f"{_label(t, s)}  {r.distinctiveness:.2f}", (r.x, r.distinctiveness), xytext=(dx, dy),
                        textcoords="offset points", ha=ha, size=SMALL_PT, color=INK, fontproperties=TEXT_SEMI)
        r = d[(d.season == "2016-17") & (d.team == "GSW")].iloc[0]
        ax.annotate(f"GSW 2016–17  {r.distinctiveness:.2f}", (r.x, r.distinctiveness), xytext=(0, 9),
                    textcoords="offset points", ha="center", size=NOTE_PT, color=INK2, fontproperties=TEXT_MED)
        ax.set(xlim=(2012.4, 2025.6), ylim=(0.6, 2.45))
        ax.set_yticks([0.8, 1.2, 1.6, 2.0, 2.4])
        season_ticks(ax, [2013, 2015, 2017, 2019, 2021, 2023, 2025], short=True)
        ticks(ax)
        ax.text(2024.5, 0.63, "after tracking\nchange", ha="center", va="bottom", size=6.5, color=INK3,
                fontproperties=TEXT, linespacing=1.1)
        return y - ph - 0.3

    note = FRAMEWORK + " Shaded: seasons after that change."
    return compact(draw, note, NBA_SYNERGY, w)


LABELS = {"three_point_rate": "Three-point rate", "restricted_area_rate": "Restricted-area rate",
          "paint_non_ra_rate": "Paint (non-RA) rate", "midrange_rate": "Midrange rate",
          "corner_three_share": "Corner share of threes", "catch_shoot_three_share": "Catch-and-shoot share of threes",
          "drives_per_100": "Drives per 100", "hc_isolation": "Isolation", "hc_pnr_ball_handler": "P&R ball handler",
          "hc_off_screen": "Off-screen", "hc_cut": "Cut", "hc_spot_up": "Spot-up", "passes_per_100": "Passes per 100",
          "avg_sec_per_touch": "Seconds per touch", "pace": "Pace", "transition_frequency": "Transition",
          "fga_hhi_per_minutes": "Shot concentration", "three_pa_hhi_per_minutes": "Three-point concentration",
          "isolation_frequency": "Isolation", "pnr_ball_handler_frequency": "P&R ball handler",
          "pnr_roll_man_frequency": "P&R roll man", "post_up_frequency": "Post-up", "handoff_frequency": "Handoff",
          "off_screen_frequency": "Off-screen", "cut_frequency": "Cut", "spot_up_frequency": "Spot-up",
          "fga_hhi": "Shot concentration", "three_pa_hhi": "Three-point concentration"}
GROUPS = [("SHOT SELECTION", ["three_point_rate", "restricted_area_rate", "midrange_rate", "corner_three_share"]),
          ("SHOT CREATION", ["catch_shoot_three_share", "drives_per_100", "hc_isolation", "hc_pnr_ball_handler",
                             "hc_off_screen", "hc_cut", "hc_spot_up"]),
          ("BALL MOVEMENT", ["passes_per_100", "avg_sec_per_touch"]),
          ("TEMPO", ["pace", "transition_frequency"]),
          ("RESPONSIBILITY", ["fga_hhi_per_minutes", "three_pa_hhi_per_minutes"])]


def _fmt(feature, v):
    if feature in ("drives_per_100", "passes_per_100", "pace"):
        return f"{v:.0f}"
    if feature == "avg_sec_per_touch":
        return f"{v:.2f}s"
    if feature.endswith("per_minutes"):
        return f"{v:.2f}"
    return f"{v * 100:.0f}%"


def c10(w=W):
    d = read("10_two_outlier_profiles")
    gsw = d[d.team_season == "2015-16 GSW"].set_index("feature")
    hou = d[d.team_season == "2018-19 HOU"].set_index("feature")

    def draw(fig):
        m = fig.margin
        y = header(fig, "Two Revolutionary Offenses, Two Philosophies",
                   "Distance from each season's league average, in standard deviations.")
        y -= 0.12
        legend(fig, m, y - 0.08, [("dot", BLUE, "Golden State 2015–16"), ("ring", BURGUNDY, "Houston 2018–19")])
        y -= 0.42
        lab, val = 1.95, 1.35
        x0, pw = m + lab, fig.W - 2 * m - lab - val
        text(fig, fig.W - m, y, "GSW · HOU · league", NOTE_PT, TEXT_SEMI, INK3, va="top", ha="right")
        text(fig, x0, y, "Below league average", NOTE_PT, TEXT, INK3, va="top")
        text(fig, x0 + pw, y, "Above", NOTE_PT, TEXT, INK3, va="top", ha="right")
        y -= 0.25
        row = 0.27
        n_rows = sum(len(f) for _, f in GROUPS) + 0.8 * len(GROUPS)
        h = row * n_rows
        ax = axes(fig, x0, y - h, pw, h)
        ax.set(xlim=(-5, 5), ylim=(n_rows, 0))
        ax.set_yticks([])
        ax.set_xticks([-4, -2, 0, 2, 4], ["−4", "−2", "0", "+2", "+4"])
        ticks(ax, grid="x")
        ax.axvline(0, color=INK3, lw=0.9)
        r = 0
        for head, feats in GROUPS:
            r += 0.8
            text(fig, m, y - row * (r - 0.35), head, 7, TEXT_SEMI, INK3, va="center")
            for f in feats:
                yi = r + 0.5
                g, hh = gsw.z[f], hou.z[f]
                ax.plot([-5, 5], [yi, yi], color=FAINT, lw=4, solid_capstyle="round", zorder=1)
                ax.plot([g, hh], [yi, yi], color=INK3, lw=0.8, zorder=2)
                ax.plot(g, yi, "o", ms=6.5, color=BLUE, mec=BG, mew=0.8, zorder=4, clip_on=False)
                ax.plot(hh, yi, "o", ms=6.5, mfc=BG, mec=BURGUNDY, mew=1.8, zorder=3, clip_on=False)
                yy = y - row * yi
                text(fig, m + 0.1, yy, LABELS[f], SMALL_PT, TEXT, INK, va="center")
                text(fig, fig.W - m, yy, f"{_fmt(f, gsw.value[f])} · {_fmt(f, hou.value[f])} · "
                     f"{_fmt(f, gsw.league_mean[f])}/{_fmt(f, hou.league_mean[f])}", NOTE_PT, TEXT, INK2,
                     va="center", ha="right")
                r += 1
        text(fig, x0, y - h - 0.28, "Standard deviations from that season's league average", NOTE_PT, TEXT, INK3, va="top")
        return y - h - 0.45

    note = ("Right column: Golden State, Houston, then league average (2015–16 / 2018–19). Play types are shares "
            "of half-court possessions.")
    return compact(draw, note, NBA_SYNERGY, w)


def c11(w=W):
    paths = read("11_league_distance_to_outliers")
    paths["x"] = paths.season.map(year)
    gaps = read("11_feature_gaps")
    teams = [("2015-16 GSW", "Golden State 2015–16", BLUE), ("2018-19 HOU", "Houston 2018–19", BURGUNDY)]

    def draw(fig):
        m = fig.margin
        y = header(fig, "The League Took Pieces of Both, Not Either Identity",
                   "How far the average offense sat from each team, and how their biggest differences changed by 2023–26.")
        y -= 0.12
        y -= 0.4
        ph = 1.6
        ax = axes(fig, m + 0.35, y - ph, fig.W - 2 * m - 0.35 - 1.5, ph)
        for key, name, c in teams:
            g = paths[paths.target == key]
            ax.plot(g.x, g.distance, color=c, lw=2.2, zorder=3)
            t0 = int(key[:4])
            v0 = g[g.x == t0].distance.iloc[0]
            ax.plot(t0, v0, "o", ms=6, color=c, mec=BG, mew=1, zorder=4)
            ax.text(2025.4, g.distance.iloc[-1], f" {name}\n {g.distance.iloc[-1]:.2f} in 2025–26", va="center",
                    size=NOTE_PT, color=INK2, fontproperties=TEXT_MED, linespacing=1.2)
        ax.set(xlim=(2014.7, 2025.3), ylim=(1.5, 3.0))
        ax.set_yticks([1.5, 2.0, 2.5, 3.0])
        season_ticks(ax, [2015, 2017, 2019, 2021, 2023, 2025], short=True)
        ticks(ax)
        text(fig, m, y + 0.05, "League average's distance from the team", NOTE_PT, TEXT, INK3, va="bottom")
        y -= ph + 0.5
        legend(fig, m, y, [("ring", INK3, "Team minus league, that season"), ("dot", INK, "Team minus league, 2023–26")])
        y -= 0.35
        lab = 2.1
        x0, pw = m + lab, fig.W - 2 * m - lab - 0.1
        for key, name, c in teams:
            g = gaps[gaps.target == key].assign(a=lambda t: t.gap_then.abs()).nlargest(7, "a")
            text(fig, m, y, name.upper(), 7.5, TEXT_SEMI, INK3, va="top")
            y -= 0.22
            row = 0.27
            h = row * len(g)
            ax = axes(fig, x0, y - h, pw, h)
            ax.set(xlim=(-4, 7), ylim=(len(g) - 0.5, -0.5))
            ax.set_yticks([])
            ax.set_xticks([-4, -2, 0, 2, 4, 6], ["−4", "−2", "0", "+2", "+4", "+6"])
            ticks(ax, grid="x")
            ax.axvline(0, color=INK3, lw=0.9)
            for i, (_, r) in enumerate(g.iterrows()):
                ax.annotate("", (r.gap_2023_26, i), (r.gap_then, i),
                            arrowprops={"arrowstyle": "-|>,head_length=0.35,head_width=0.18", "color": c, "lw": 1.4,
                                        "shrinkA": 4, "shrinkB": 4})
                ax.plot(r.gap_then, i, "o", ms=6, mfc=BG, mec=INK3, mew=1.4, zorder=4)
                ax.plot(r.gap_2023_26, i, "o", ms=6, color=INK, mec=BG, mew=0.8, zorder=4)
                text(fig, m + 0.1, y - row * (i + 0.5), LABELS[r.feature], SMALL_PT, TEXT, INK, va="center")
            y -= h + 0.35
        text(fig, x0, y + 0.08, "Team minus league average, in fixed-scale units (0 = same as the league)", NOTE_PT,
             TEXT, INK3, va="top")
        return y - 0.15

    note = ("Original framework without the affected tracking stats, fixed scales. Arrows toward 0: the league moved "
            "closer on that feature. Movement, not imitation.")
    return compact(draw, note, NBA_SYNERGY, w)


def c12(w=W):
    d = read("09_team_seasons")
    d["ru"], d["rd"] = d.uniqueness.rank(ascending=False), d.distinctiveness.rank(ascending=False)
    unusual = d[d.ru <= 40].nlargest(1, "rd").iloc[0]           # among the 40 most unique, the least distinctive
    crowded = d[d.rd <= 40].nsmallest(1, "uniqueness").iloc[0]  # among the 40 most distinctive, the least unique
    hou = d[(d.season == "2018-19") & (d.team == "HOU")].iloc[0]
    mia = d[(d.season == "2025-26") & (d.team == "MIA")].iloc[0]

    def draw(fig):
        m = fig.margin
        y = header(fig, "Distinctive Is Not the Same as Unique",
                   "Distance to every other team vs to the three most similar, 390 team-seasons since 2013–14.")
        y -= 0.12
        y -= 0.15
        ph = 3.6
        ax = axes(fig, m + 0.42, y - ph, fig.W - 2 * m - 0.42 - 0.1, ph)
        ax.scatter(d.distinctiveness, d.uniqueness, s=16, color=CONTEXT, alpha=0.7, lw=0, zorder=2)
        for r, c, txt, xy in [(hou, BURGUNDY, "far from everyone\nand no close match", (-12, 12)),
                              (mia, OCHRE, "most distinctive\nsince 2020–21", (12, 0)),
                              (unusual, INK, "few close matches,\nbut near the league overall", (-12, 14)),
                              (crowded, INK, "far from the league,\nbut has close matches", (8, -16))]:
            filled = c in (BURGUNDY, OCHRE)
            ax.plot(r.distinctiveness, r.uniqueness, "o", ms=7.5, color=c if filled else BG, mec=c, mew=1.6, zorder=4)
            ax.annotate(f"{_label(r.team, r.season)}\n{txt}", (r.distinctiveness, r.uniqueness), xytext=xy,
                        textcoords="offset points", ha="right" if xy[0] < 0 else "left", va="bottom" if xy[1] > 0 else "center",
                        size=NOTE_PT + 0.5, color=INK, fontproperties=TEXT_MED, linespacing=1.2)
        ax.set(xlim=(0.7, 2.4), ylim=(0.3, 1.95))
        ax.set_xticks([0.8, 1.2, 1.6, 2.0, 2.4])
        ax.set_yticks([0.4, 0.8, 1.2, 1.6])
        ticks(ax, grid="both")
        text(fig, m, y + 0.05, "Uniqueness: distance to the 3 nearest teams", NOTE_PT, TEXT, INK3, va="bottom")
        text(fig, fig.W - m, y - ph - 0.3, "Distinctiveness: distance to all other teams", NOTE_PT, TEXT, INK3,
             va="top", ha="right")
        return y - ph - 0.5

    note = ("Same-season comparisons only. Open rings chosen by rule: most unique yet near the league, and most "
            "distinctive yet with close matches.")
    return compact(draw, note, NBA_SYNERGY, w)


def c11b(w=W):
    """League-average profile's distance from two fixed reference offenses (same data as the top of 11)."""
    d = read("11_league_distance_to_outliers")
    d["x"] = d.season.map(year)
    narrow = w < 5
    teams = [("2015-16 GSW", "Golden State", "Warriors' season", BLUE, 2015), ("2018-19 HOU", "Houston", "Rockets' season", BURGUNDY, 2018)]

    def draw(fig):
        m = fig.margin
        y = header(fig, "The League Drifted From the Warriors, Not the Rockets",
                   "Distance from the average NBA offense each season to two fixed offenses: "
                   "2015–16 Golden State and 2018–19 Houston.")
        y -= 0.2
        text(fig, m, y, "Style distance (lower = league closer to that team)", NOTE_PT + 0.5, TEXT, INK3, va="top")
        y -= 0.3
        lab = 1.0 if narrow else 1.35
        ph = 2.3 if narrow else 2.6
        left = m + 0.32
        ax = axes(fig, left, y - ph, fig.W - left - m - lab, ph)
        ax.set(xlim=(2014.6, 2025.4), ylim=(1.7, 2.95))
        ax.set_yticks([2.0, 2.4, 2.8], ["2.0", "2.4", "2.8"])
        season_ticks(ax, [2015, 2017, 2019, 2021, 2023, 2025], short=True)
        ticks(ax)
        for key, name, ref_label, c, t0 in teams:
            g = d[d.target == key]
            v0, v1 = g[g.x == t0].distance.iloc[0], g.distance.iloc[-1]
            ax.plot(g.x, g.distance, color=c, lw=2.2, zorder=3, solid_capstyle="round")
            ax.plot(t0, v0, "o", ms=9, mfc=BG, mec=c, mew=2, zorder=4)
            ax.plot(2025, v1, "o", ms=5.5, color=c, mec=BG, mew=1, zorder=4)
            hou = key.endswith("HOU")
            ax.annotate(f"{ref_label}\n(fixed reference)", (t0, v0), xytext=(10, -34) if hou else (-6, 12),
                        textcoords="offset points", ha="left", va="top" if hou else "bottom",
                        size=NOTE_PT, color=INK2, fontproperties=TEXT, linespacing=1.15,
                        arrowprops=dict(arrowstyle="-", color=INK3, lw=0.7, shrinkA=0, shrinkB=6) if hou else None)
            ax.text(2025.55, v1, f"{name} {season(key[:7])}\nfrom {v0:.2f} to {v1:.2f}", va="center", ha="left",
                    size=SMALL_PT if not narrow else NOTE_PT, color=INK, fontproperties=TEXT_SEMI, linespacing=1.25)
        return y - ph - 0.3

    note = ("League average = mean team profile each season, on fixed scales. Original framework without the tracking "
            "stats affected in 2024–25.")
    return compact(draw, note, NBA_SYNERGY, w, gap=0.12)
