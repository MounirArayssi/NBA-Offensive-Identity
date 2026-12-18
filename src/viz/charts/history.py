"""01-04: the historical shot-location measure, 2000-01 to 2025-26."""
import numpy as np

from src.viz.style import (ACCENT, axes, BG, BLUE, BURGUNDY, compact, CONTEXT, FAINT, GRID, header, INK, INK2, INK3,
                           LABEL_PT, legend, line, NBA, NOTE_PT, read, ref, season, season_ticks, SMALL_PT, text,
                           TEXT, TEXT_MED, TEXT_SEMI, ticks, W, year)

TICK_YEARS = [2000, 2005, 2010, 2015, 2020, 2025]


def c01(w=W):
    d = read("01_three_point_vs_convergence")
    x = d.season.map(year)
    narrow = w < 5

    def draw(fig):
        m = fig.margin
        y = header(fig, "More Threes, Same Gaps",
                   "League three-point attempt rate and the spread between teams, 2000–01 to 2025–26.")
        left, right, ph = m + 0.42, 0.5 if not narrow else 0.35, 1.85 if not narrow else 1.6
        for i, (col, lim, step, color, title, fmt) in enumerate([
            ("league_3pa_rate_pct", 50, 10, ACCENT["primary"], "League average, share of shots from three", "{:.0f}%"),
            ("team_sd_pp", 6, 2, ACCENT["secondary"], "Spread between teams, SD in percentage points", "{:.1f}")]):
            y -= 0.16
            text(fig, m, y, title, LABEL_PT, TEXT_SEMI, INK, va="top")
            y -= 0.28
            ax = axes(fig, left, y - ph, fig.W - left - right, ph)
            ax.axvspan(2014.5, 2018.5, color=FAINT, lw=0, zorder=0)
            ax.plot(x, d[col], color=color, lw=2.2, zorder=3, solid_capstyle="round")
            ax.set(xlim=(1998.8, 2025.5), ylim=(0, lim))
            ax.set_yticks(range(0, lim + 1, step), [fmt.format(v) if i == 0 else f"{v}" for v in range(0, lim + 1, step)])
            season_ticks(ax, TICK_YEARS, short=narrow)
            ticks(ax)
            for k in sorted({0, int(d[col].idxmin()) if i else 0, len(d) - 1}):
                v = d[col].iloc[k]
                ax.plot(x.iloc[k], v, "o", ms=5, color=color, mec=BG, mew=1, zorder=4, clip_on=False)
                bold = k == len(d) - 1
                ax.annotate(fmt.format(v), (x.iloc[k], v), xytext=(-3 if k == 0 else 0, 7 if i == 0 or k != int(d[col].idxmin()) else -13),
                            textcoords="offset points", ha="right" if k == 0 and i == 1 else "center", size=SMALL_PT, color=INK if bold else INK2,
                            fontproperties=TEXT_SEMI if bold else TEXT_MED)
            if i == 0:
                ax.text(2016.5, lim * 0.97, "Warriors\nera", ha="center", va="top", size=NOTE_PT, color=INK3,
                        fontproperties=TEXT, linespacing=1.15)
            else:
                lo = d.team_sd_pp.idxmin()
                ax.annotate(f"{season(d.season[lo])} low", (x[lo], d.team_sd_pp[lo]), xytext=(-8, -13),
                            textcoords="offset points", ha="right", size=NOTE_PT, color=INK3, fontproperties=TEXT)
            y -= ph + 0.24
        return y

    note = ("Attempts only (3PA / FGA), averaged across the 29–30 teams. Spread = standard deviation of team rates. "
            "Shaded: 2014–15 to 2018–19.")
    return compact(draw, note, NBA, w)


def c02(w=W):
    d = read("02_every_team_three_point_rate")
    d["x"] = d.season.map(year)
    lg = d.groupby("x").league_mean_pct.first()
    rng = np.random.default_rng(1)

    def draw(fig):
        m = fig.margin
        y = header(fig, "The Whole League Moved Up Together",
                   "Each team's share of shots from three, 2000–01 to 2025–26; the line is the average team.")
        y -= 0.12
        ph = 3.4
        y -= 0.2
        ax = axes(fig, m + 0.42, y - ph, fig.W - m - 0.42 - 1.15, ph)
        ax.scatter(d.x + rng.uniform(-0.18, 0.18, len(d)), d.three_point_rate_pct, s=9, color=CONTEXT, alpha=0.55, lw=0, zorder=2)
        ax.plot(lg.index, lg.values, color=INK, lw=2.2, zorder=4)
        for team, color, start, end, name in [("HOU", BURGUNDY, 2012, 2021, "Houston 2012–21"),
                                              ("GSW", BLUE, 2012, 2025, "Golden State 2012–26")]:
            g = d[(d.team == team) & d.x.between(start, end)].sort_values("x")
            ax.plot(g.x, g.three_point_rate_pct, color=color, lw=1.6, zorder=5)
            ax.scatter(g.x, g.three_point_rate_pct, s=16, color=color, lw=0.8, edgecolor=BG, zorder=6)
        ax.set(xlim=(1998.8, 2025.5), ylim=(0, 60))
        ax.set_yticks(range(0, 61, 10), [f"{v}%" for v in range(0, 61, 10)])
        season_ticks(ax, TICK_YEARS)
        ticks(ax)
        hou = d[(d.team == "HOU") & (d.x == 2018)].three_point_rate_pct.iloc[0]
        ax.annotate(f"Houston 2018–19: {hou:.0f}%", (2018, hou), xytext=(-12, 6), textcoords="offset points", ha="right",
                    size=SMALL_PT, color=INK, fontproperties=TEXT_SEMI)
        for name, v in [("League average", lg.iloc[-1]),
                        ("Golden State", d[(d.team == "GSW") & (d.x == 2025)].three_point_rate_pct.iloc[0])]:
            ax.text(2026.1, v, name, va="center", size=SMALL_PT, color=INK2, fontproperties=TEXT_MED, clip_on=False)
        return y - ph - 0.3

    note = "Attempts only (3PA / FGA). Dots are spread slightly within each season. Houston shown through 2020–21."
    return compact(draw, note, NBA, w)


def c03(w=W):
    d = read("03_historical_shot_diversity")
    x = d.season.map(year)
    narrow = w < 5

    def draw(fig):
        m = fig.margin
        y = header(fig, "Shot Profiles Began Converging Before the Warriors",
                   "Average distance between teams' shot profiles (2000–15 average = 100; lower = more alike).")
        y -= 0.2
        x0 = m + 0.35
        legend(fig, x0, y, [("dot", CONTEXT, "Single season"), ("line", ACCENT["primary"], "Three-season average")])
        ph = 3.3 if not narrow else 2.8
        y -= 0.22
        ax = axes(fig, x0, y - ph, fig.W - x0 - (0.95 if not narrow else 0.3), ph)
        ax.set(xlim=(1998.8, 2025.5), ylim=(55, 115))
        ax.axvspan(2014.5, 2018.5, color=FAINT, lw=0, zorder=0)
        ax.text(2016.5, 114, "Warriors era", ha="center", va="top", size=NOTE_PT, color=INK3, fontproperties=TEXT)
        ref(ax, 100, label=None if narrow else "2000–15\naverage", linespacing=1.15)
        ax.scatter(x, d["index"], s=18, color=CONTEXT, lw=0, zorder=3)
        ax.plot(x, d.rolling3, color=ACCENT["primary"], lw=2.2, zorder=4, solid_capstyle="round")
        ax.set_yticks(range(60, 111, 10))
        season_ticks(ax, TICK_YEARS, short=narrow)
        ticks(ax)
        low = d.season.eq("2023-24")
        lv = d.loc[low, "index"].iloc[0]
        ax.annotate(f"2023–24: {lv:.0f}\nlowest of 26 seasons", (2023, lv), xytext=(-14, 0), textcoords="offset points",
                    ha="right", va="center", size=SMALL_PT, color=INK, fontproperties=TEXT_SEMI, linespacing=1.2)
        last = d["index"].iloc[-2:]
        ax.annotate(f"2024–26:\n{last.iloc[0]:.0f} and {last.iloc[1]:.0f}", (2025, last.iloc[1]), xytext=(4 if narrow else 0, -12),
                    textcoords="offset points", ha="right" if narrow else "center", va="top", size=SMALL_PT, color=INK2, fontproperties=TEXT_MED,
                    linespacing=1.2)
        early = d.rolling3[x.between(2001, 2008)].mean()
        ax.annotate(f"about {early:.0f}\nin the 2000s", (2004, d.rolling3[x == 2004].iloc[0]), xytext=(0, 14),
                    textcoords="offset points", ha="center", size=SMALL_PT, color=INK2, fontproperties=TEXT_MED, linespacing=1.2)
        return y - ph - 0.28

    note = ("Shot location only: rim, paint, midrange and three-point rates plus corner share, on fixed scales. "
            "Not a full offensive profile; tracking data begin in 2013–14.")
    return compact(draw, note, NBA, w)


FEATURE = {"three_point_rate": "Three-point rate", "restricted_area_rate": "Restricted-area rate",
           "paint_non_ra_rate": "Paint (non-RA) rate", "midrange_rate": "Midrange rate",
           "corner_three_share": "Corner share of threes"}


def c04(w=W):
    d = read("04_shot_selection_spread")
    periods = ["2000–15", "2015–20", "2020–26"]
    order = ["corner_three_share", "three_point_rate", "midrange_rate", "restricted_area_rate", "paint_non_ra_rate"]

    def draw(fig):
        m = fig.margin
        y = header(fig, "Corner Threes Converged; Midrange Only Shrank",
                   "Spread between teams on each shot-location rate, in points (left) and relative to the league average (right).")
        y -= 0.12
        legend(fig, m, y - 0.08, [("ring", INK3, "2000–15"), ("dot", CONTEXT, "2015–20"), ("dot", BURGUNDY, "2020–26")])
        y -= 0.42
        lab = 1.75
        pw = (fig.W - m - lab - m - 0.5) / 2
        row = 0.46
        h = row * len(order)
        cols = [("sd_pp", "Absolute gap (SD, percentage points)", (0, 6), [0, 2, 4, 6], "{:.0f}"),
                ("relative_sd_pct", "Relative gap (SD as % of league average)", (0, 30), [0, 10, 20, 30], "{:.0f}%")]
        for j, (col, title, lim, tk, fmt) in enumerate(cols):
            x0 = m + lab + j * (pw + 0.5)
            text(fig, x0, y, title, SMALL_PT, TEXT_SEMI, INK, va="top")
            ax = axes(fig, x0, y - 0.28 - h, pw, h)
            ax.set(xlim=lim, ylim=(len(order) - 0.5, -0.5))
            ax.set_xticks(tk, [fmt.format(v) for v in tk])
            ax.set_yticks([])
            ticks(ax, grid="x")
            for i, f in enumerate(order):
                g = d[d.feature == f].set_index("period").loc[periods, col]
                ax.plot([g.min(), g.max()], [i, i], color=GRID, lw=3, solid_capstyle="round", zorder=1)
                ax.plot(g.iloc[0], i, "o", ms=7, mfc=BG, mec=INK3, mew=1.5, zorder=3)
                ax.plot(g.iloc[1], i, "o", ms=5, color=CONTEXT, zorder=3)
                ax.plot(g.iloc[2], i, "o", ms=7.5, color=BURGUNDY, mec=BG, mew=0.8, zorder=4)
        for i, f in enumerate(order):
            g = d[d.feature == f].set_index("period")
            yy = y - 0.28 - row * (i + 0.5)
            text(fig, m, yy + 0.07, FEATURE[f], SMALL_PT + 0.5, TEXT_SEMI, INK, va="center")
            text(fig, m, yy - 0.1, f"league {g.mean_pct[periods[0]]:.0f}% to {g.mean_pct[periods[2]]:.0f}%", NOTE_PT, TEXT, INK3,
                 va="center")
        return y - 0.28 - h - 0.3

    note = ("Gap = SD of team rates, averaged within each period. Midrange gaps narrowed in points only because "
            "midrange itself shrank.")
    return compact(draw, note, NBA, w)
