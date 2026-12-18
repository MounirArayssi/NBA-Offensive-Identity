"""05-08: the tracking-era five-dimension framework (2013-14 on) and the robustness appendix."""
import numpy as np
from scipy.stats import gaussian_kde

from src.viz.style import (ACCENT, axes, BG, BURGUNDY, compact, CONTEXT, FAINT, GRID, header, INK, INK2, INK3,
                           legend, line, NBA_SYNERGY, NOTE_PT, RAMP, read, season_ticks, SMALL_PT, text, TEXT,
                           TEXT_SEMI, ticks, TINT, TRACKING, W, year)

DIMS = ["Shot selection", "Shot creation", "Ball movement", "Tempo", "Responsibility"]
WHAT = {"Shot selection": "Where: rim, paint, midrange, three, corner share",
        "Shot creation": "How: catch-and-shoot share, drives, half-court play mix",
        "Ball movement": "Passes per 100, seconds per touch",
        "Tempo": "Pace, transition frequency",
        "Responsibility": "Who: shot and ball concentration vs minutes",
        "composite": "Average of the five dimensions"}
BREAK_NOTE = ("Tracking-based ball-movement stats change abruptly in 2024–25 (provider and definitions changed; cause "
              "undocumented), so ball movement stops at 2023–24 and the later composite uses the four dimensions unaffected by it.")


def c05(w=W):
    d = read("05_decline_by_dimension").set_index("dimension")
    order = d.drop("composite").sort_values("change_pct").index.tolist() + ["composite"]
    narrow = w < 5

    def draw(fig):
        m = fig.margin
        y = header(fig, "Shot Creation Converged Least",
                   "Change in average distance between teams on each dimension, 2021–24 vs 2015–18.")
        lab = 2.55 if not narrow else 1.6
        val = 0.55
        row = 0.44
        h = row * len(order) + 0.25
        y -= 0.42
        ax = axes(fig, m + lab, y - h, fig.W - 2 * m - lab - val, h)
        ax.set(xlim=(-30, 0), ylim=(len(order) - 0.4, -0.6))
        ax.set_xticks([-30, -20, -10, 0], ["−30%", "−20%", "−10%", "0"])
        ax.set_yticks([])
        ax.xaxis.set_ticks_position("top")
        ticks(ax, grid="x")
        for i, dim in enumerate(order):
            v = d.change_pct[dim]
            yi = i + (0.25 if dim == "composite" else 0)
            color = ACCENT["primary"] if dim == "Shot creation" else (INK if dim == "composite" else RAMP[2])
            ax.barh(yi, v, height=0.5, color=color, lw=0, zorder=2)
            yy = y - h + h * (len(order) - 0.4 - yi) / (len(order) + 0.2)
            name = "All five combined" if dim == "composite" else dim
            if not narrow:
                text(fig, m, yy + 0.07, name, SMALL_PT + 0.5, TEXT_SEMI, INK, va="center")
                text(fig, m, yy - 0.1, WHAT[dim], NOTE_PT, TEXT, INK3, va="center")
            else:
                text(fig, m, yy, name, SMALL_PT, TEXT_SEMI, INK, va="center")
            text(fig, fig.W - m, yy, f"{v:+.0f}%".replace("-", "−"), SMALL_PT, TEXT_SEMI, INK, va="center", ha="right")
        line(fig, [m, fig.W - m], [y - h + h * 1.15 / (len(order) + 0.2)] * 2, GRID, 0.7)
        return y - h - 0.1

    note = ("Tracking-era measure; each dimension's features on fixed scales. Windows end in 2023–24, before "
            "tracking definitions changed.")
    return compact(draw, note, NBA_SYNERGY, w)


def c06(w=W):
    d = read("06_five_dimensions_over_time")
    d["x"] = d.season.map(year)
    panels = DIMS + ["Composite"]

    def draw(fig):
        m = fig.margin
        y = header(fig, "Each Dimension Took Its Own Path",
                   "Average distance between teams by dimension (2015–18 = 100; lower = more alike).")
        y -= 0.12
        cols, gapx, gapy = 3, 0.35, 0.55
        left = m + 0.3
        pw = (fig.W - left - m - gapx * (cols - 1)) / cols
        ph = 1.45
        y -= 0.15
        for k, dim in enumerate(panels):
            r, c = divmod(k, cols)
            x0 = left + c * (pw + gapx)
            top = y - r * (ph + gapy + 0.25)
            title = {"Ball movement": "Ball movement (to 2023–24)", "Composite": "Composite (4 dimensions)"}.get(dim, dim)
            text(fig, x0, top, title, SMALL_PT + 0.5, TEXT_SEMI, INK, va="top")
            ax = axes(fig, x0, top - 0.25 - ph, pw, ph)
            g = d[d.dimension == dim]
            ax.axvspan(2023.5, 2025.5, color=FAINT, lw=0, zorder=0)
            ax.axhline(100, color=INK3, lw=0.9, ls=(0, (3, 2)), zorder=1)
            ax.plot(g.x, g["index"], color=INK if dim == "Composite" else BURGUNDY, lw=2, zorder=3)
            ax.plot(g.x.iloc[-1], g["index"].iloc[-1], "o", ms=4.5, color=INK if dim == "Composite" else BURGUNDY, zorder=4)
            ax.annotate(f"{g['index'].iloc[-1]:.0f}", (g.x.iloc[-1], g["index"].iloc[-1]),
                        xytext=(0, -13 if 95 < g["index"].iloc[-1] < 105 and dim == "Composite" else 6),
                        textcoords="offset points", ha="center", size=NOTE_PT, color=INK, fontproperties=TEXT_SEMI)
            ax.set(xlim=(2012.6, 2025.6), ylim=(55, 125))
            ax.set_yticks([60, 80, 100, 120], [f"{v}" if c == 0 else "" for v in [60, 80, 100, 120]])
            season_ticks(ax, [2013, 2018, 2023], short=True)
            ticks(ax, size=7.5)
            if k == 2:
                ax.text(2024.5, 122, "after\nbreak", ha="center", va="top", size=6.5, color=INK3, fontproperties=TEXT,
                        linespacing=1.1)
        return y - 2 * (ph + gapy + 0.25) + 0.25

    note = ("Shaded: 2024–26, after a change in tracking data; ball movement stops at 2023–24. Composite averages "
            "the other four. Compare directions, not levels.")
    return compact(draw, note, NBA_SYNERGY, w)


def c07(w=W):
    pairs = read("07_pair_distances")
    q = read("07_pair_distance_quantiles").set_index("period")
    periods = list(q.index)
    grid = np.linspace(0, 3.2, 300)

    def draw(fig):
        m = fig.margin
        y = header(fig, "Ordinary Teams Converged Too",
                   "Style distance between every pair of teams in the same season, by period.")
        y -= 0.12
        legend(fig, m, y - 0.08, [("bar", BURGUNDY, "Middle half of pairs"), ("dot", INK, "Median pair"),
                                  ("ring", INK3, "Top 10% boundary")])
        y -= 0.45
        lab, val = 0.85, 1.25
        row, peak = 0.62, 0.95
        h = row * (len(periods) - 1) + peak
        ax = axes(fig, m + lab, y - h, fig.W - 2 * m - lab - val, h)
        ax.set(xlim=(0, 3.2), ylim=(-0.25, row * (len(periods) - 1) + peak))
        ax.set_yticks([])
        ax.set_xticks([0, 1, 2, 3])
        ticks(ax, grid="x")
        dens = {p: gaussian_kde(pairs[pairs.period == p].composite)(grid) for p in periods}
        top = max(v.max() for v in dens.values())
        for i, p in enumerate(periods):
            base = row * (len(periods) - 1 - i)
            dd = dens[p] / top * peak
            hi = p == "2021–24"
            ax.fill_between(grid, base, base + dd, color=FAINT if not hi else TINT, lw=0, zorder=2 + i)
            ax.plot(grid, base + dd, color=CONTEXT if not hi else BURGUNDY, lw=1.1, zorder=2 + i)
            ax.plot([q.p25[p], q.p75[p]], [base, base], color=BURGUNDY, lw=4, solid_capstyle="butt", zorder=10)
            ax.plot(q["median"][p], base, "o", ms=6, color=INK, mec=BG, mew=1, zorder=11)
            ax.plot(q.p90[p], base, "o", ms=5, mfc=BG, mec=INK3, mew=1.3, zorder=11)
            yy = y - h + h * (base + 0.25) / (row * (len(periods) - 1) + peak + 0.25)
            text(fig, m, yy + 0.04, p, SMALL_PT + 0.5, TEXT_SEMI, INK, va="bottom")
            text(fig, fig.W - m, yy + 0.04, f"median {q['median'][p]:.2f}  ·  top 10% {q.p90[p]:.2f}", NOTE_PT,
                 TEXT_SEMI if hi else TEXT, INK if hi else INK2, va="bottom", ha="right")
        text(fig, m + lab, y - h - 0.32, "Style distance between two teams (fixed scale; 0 = identical profiles)",
             NOTE_PT, TEXT, INK3, va="top")
        return y - h - 0.5

    note = ("Tracking-era measure on fixed scales, without the tracking stats affected in 2024–25. 435 pairs per "
            "season; pairs share teams, so they are not independent.")
    return compact(draw, note, NBA_SYNERGY, w)


def c08(w=W):
    d = read("08_methodology_robustness")
    groups = [("main", "TRACKING ERA  ·  MAIN"), ("S4 variant", "TRACKING ERA  ·  VARIANTS"),
              ("historical", "HISTORICAL  ·  SHOT LOCATION")]
    names = {"S1 original, all features (2015-24)": "Original three layers, all features",
             "S2 original break-free (2015-24)": "Original, break-free features",
             "S3 original break-free (2015-26)": "Original, break-free, scaled through 2025–26",
             "S4 revised (2013-24)": "Revised five dimensions (main)",
             "S5 revised break-free (2013-26)": "Revised, break-free",
             "H1 shot location + corner share": "Shot location + corner share",
             "H2 + pace": "+ pace", "H3 + FT rate, OREB%, assisted share": "+ FT rate, OREB%, assisted share"}

    def draw(fig):
        m = fig.margin
        y = header(fig, "Appendix: Every Specification Shows Convergence",
                   "Average distance between teams in 2021–24 (each specification's own 2015–18 = 100).")
        legend(fig, m, y - 0.25, [("dot", BURGUNDY, "Estimate"), ("bar", GRID, "Range when any one franchise is dropped")])
        y -= 0.6
        lab, val = 2.75, 0.45
        x0, pw = m + lab, fig.W - 2 * m - lab - val
        ax = None
        row = 0.3
        for key, head in groups:
            g = d[d.group == key]
            text(fig, m, y, head, 7.5, TEXT_SEMI, INK3, va="top")
            y -= 0.3
            h = row * len(g)
            ax = axes(fig, x0, y - h, pw, h)
            ax.set(xlim=(70, 105), ylim=(len(g) - 0.5, -0.5))
            ax.set_yticks([])
            ax.set_xticks([70, 80, 90, 100])
            ax.tick_params(labelbottom=key == "historical")
            ticks(ax, grid="x")
            ax.axvline(100, color=INK3, lw=0.9, ls=(0, (3, 2)))
            for i, (_, r) in enumerate(g.iterrows()):
                if r.notna().loo_min:
                    ax.plot([r.loo_min, r.loo_max], [i, i], color=GRID, lw=5, solid_capstyle="round", zorder=1)
                ax.plot(r.index_2021_24, i, "o", ms=6.5, color=BURGUNDY, mec=BG, mew=0.8, zorder=3)
                yy = y - row * (i + 0.5)
                text(fig, m + 0.1, yy, names.get(r.specification, r.specification).replace("-", "–"), SMALL_PT, TEXT, INK, va="center")
                text(fig, fig.W - m, yy, f"{r.index_2021_24:.0f}", SMALL_PT, TEXT_SEMI, INK, va="center", ha="right")
            y -= h + 0.3
        text(fig, x0 + pw * 30 / 35, y + 0.02, "2015–18 = 100", NOTE_PT, TEXT, INK3, va="top", ha="center")
        return y - 0.15

    note = ("Each row is compared only with itself. Variants change one choice: weights, distance, log gaps, "
            "concentration measure, extra features or scaling period.")
    return compact(draw, note, NBA_SYNERGY, w)
