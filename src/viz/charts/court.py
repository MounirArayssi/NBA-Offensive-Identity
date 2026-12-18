"""04b: chart 04 on an NBA half-court (alternative to 04, same data and finding).

Court in feet, basket at (0, 0), baseline at y = -5.25, NBA dimensions: 50 ft wide, lane 16 x 19 ft,
restricted area 4 ft, three-point line 22 ft in the corners and 23.75 ft on the arc, corners below
the break (14 ft from the baseline). Zone fills show the change in the league's share of shots;
the panel shows whether the gaps between teams narrowed, in points and relative to the average.

Drawn by `python -m src.viz`.
"""
import numpy as np
from matplotlib.patches import Arc, Circle, Polygon, Rectangle

from src.viz.style import (axes, BG, BLUE, BURGUNDY, compact, CONTEXT, header, INK, INK2, INK3, LABEL_PT, legend,
                           NBA, NOTE_PT, read, SMALL_PT, text, TEXT, TEXT_SEMI, ticks, W)

BASE, ARC_R, CORNER_X = -5.25, 23.75, 22.0
BREAK = np.sqrt(ARC_R ** 2 - CORNER_X ** 2)          # 8.95 ft above the basket, 14.2 ft from the baseline
TOP = 47 + BASE                                      # half-court line
EARLY, LATE = "2000–15", "2020–26"

# zone, label, position of the label (ft)
ZONES = [("restricted_area_rate", "Rim", (0, -9.4)), ("paint_non_ra_rate", "Paint", (0, 8.6)),
         ("midrange_rate", "Midrange", (-15, 5.5)), ("corner_fga_rate", "Corner 3s", (-25, -9.4)),
         ("above_break_fga_rate", "Above-the-break 3s", (0, 30.5))]
ROWS = [("restricted_area_rate", "Rim"), ("paint_non_ra_rate", "Paint (non-rim)"), ("midrange_rate", "Midrange"),
        ("three_point_rate", "Three-point rate"), ("corner_three_share", "Corner share of 3PA")]


def tint(color, t):
    """color blended into the background: t = 0 is the background, 1 the full accent."""
    a, b = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in (color, BG))
    return "#" + "".join(f"{int(round(v)):02x}" for v in b + (a - b) * t)


def verdict(abs_change, rel_change):
    """Converged = gaps fell in points and relative to the average (both by 15%+);
    shrank only = gaps fell in points but grew relative to a shrinking average; absolute gap held =
    gaps fell only relative to a growing average; otherwise held."""
    if abs_change <= -0.15 and rel_change <= -0.15:
        return "Converged"
    if abs_change < 0 < rel_change:
        return "Shrank only"
    if rel_change <= -0.15:
        return "Absolute gap held"
    return "Gaps held"


def court(ax, fills):
    arc = [(CORNER_X * np.sign(np.cos(a)) if abs(ARC_R * np.cos(a)) > CORNER_X else ARC_R * np.cos(a), ARC_R * np.sin(a))
           for a in np.linspace(np.arctan2(BREAK, CORNER_X), np.pi - np.arctan2(BREAK, CORNER_X), 120)]
    inside = [(CORNER_X, BASE), *arc, (-CORNER_X, BASE)]
    ax.add_patch(Rectangle((-25, BASE), 50, 47, fc=fills["above_break_fga_rate"], lw=0))
    for x0 in (-25, CORNER_X):
        ax.add_patch(Rectangle((x0, BASE), 3, BREAK - BASE, fc=fills["corner_fga_rate"], lw=0))
    ax.add_patch(Polygon(inside, fc=fills["midrange_rate"], lw=0))
    ax.add_patch(Rectangle((-8, BASE), 16, 19, fc=fills["paint_non_ra_rate"], lw=0))
    ax.add_patch(Circle((0, 0), 4, fc=fills["restricted_area_rate"], lw=0))

    k = dict(color=INK3, lw=0.9, zorder=3)
    ax.add_patch(Rectangle((-25, BASE), 50, 47, fill=False, ec=INK3, lw=1.1, zorder=3))
    ax.add_patch(Polygon(inside, closed=False, fill=False, ec=INK3, lw=1.1, zorder=3))
    ax.add_patch(Rectangle((-8, BASE), 16, 19, fill=False, ec=INK3, lw=0.9, zorder=3))
    ax.add_patch(Arc((0, 13.75), 12, 12, theta1=0, theta2=180, ec=INK3, lw=0.9, zorder=3))
    ax.add_patch(Arc((0, 0), 8, 8, theta1=0, theta2=180, ec=INK3, lw=0.9, zorder=3))
    ax.plot([-4, -4], [0, -1.25], **k)
    ax.plot([4, 4], [0, -1.25], **k)
    ax.plot([-3, 3], [-1.25, -1.25], color=INK2, lw=1.4, zorder=3)
    ax.add_patch(Circle((0, 0), 0.75, fill=False, ec=INK2, lw=1.1, zorder=3))
    for s in (-1, 1):                                # corner / above-break boundary (zone line, not a court line)
        ax.plot([s * 25, s * CORNER_X], [BREAK, BREAK], color=INK3, lw=0.8, ls=(0, (1.5, 2)), zorder=3)
    ax.add_patch(Arc((0, TOP), 12, 12, theta1=180, theta2=360, ec=INK3, lw=0.9, zorder=3))
    ax.add_patch(Arc((0, TOP), 4, 4, theta1=180, theta2=360, ec=INK3, lw=0.9, zorder=3))


def c04b(w=W):
    z = read("04b_shot_zones_court").set_index("zone")
    s = read("04_shot_selection_spread").set_index(["feature", "period"])
    change = z[LATE] - z[EARLY]
    fills = {f: tint(BLUE if d > 0 else BURGUNDY, 0.1 + 0.45 * abs(d) / change.abs().max()) for f, d in change.items()}
    narrow = w < 5

    def draw(fig):
        m = fig.margin
        y = header(fig, "Corner Threes Converged; Midrange Only Shrank",
                   "League share of shots by zone, 2000–15 vs 2020–26, and the gaps between teams.")
        y -= 0.14
        legend(fig, m, y - 0.06, [("bar", tint(BURGUNDY, 0.5), "Smaller share of shots"),
                                   ("bar", tint(BLUE, 0.5), "Larger share (deeper = bigger change)")], size=SMALL_PT)
        y -= 0.32
        top_y = y
        text(fig, m, y + 0.02, "Share of all shots", LABEL_PT, TEXT_SEMI, INK, va="top")
        y -= 0.3

        # court: x -25..25 ft, y from the label strip under the baseline to half-court
        cw = fig.W - 2 * m if narrow else 3.55
        ft = cw / 50
        y0 = -12.2
        ch = (TOP - y0) * ft
        ax = axes(fig, m, y - ch, cw, ch)
        ax.set(xlim=(-25, 25), ylim=(y0, TOP), xticks=[], yticks=[])
        ax.set_aspect("equal")
        court(ax, fills)
        for f, name, (x, yy) in ZONES:
            ha = "left" if x <= -25 else "center"
            ax.text(x, yy + 1.2, f"{z.loc[f, LATE]:.0f}%", ha=ha, va="bottom", size=LABEL_PT + 3, color=INK,
                    fontproperties=TEXT_SEMI, zorder=5)
            sub = f"{name} · from {z.loc[f, EARLY]:.0f}%" + ("\nshare of all shots, not of 3PA" if f == "corner_fga_rate" else "")
            ax.text(x, yy + 1.0, sub, linespacing=1.25, ha=ha, va="top", size=NOTE_PT, color=INK2,
                    fontproperties=TEXT, zorder=5)
        bottom = y - ch

        # panel: gaps between teams, in points and relative to the league average
        if narrow:
            px, pw, py = m, fig.W - 2 * m, bottom - 0.15
        else:
            px, pw, py = m + cw + 0.4, fig.W - 2 * m - cw - 0.4, top_y + 0.02
        text(fig, px, py, "Gaps between teams", LABEL_PT, TEXT_SEMI, INK, va="top")
        legend(fig, px, py - 0.3, [("ring", INK3, EARLY), ("dot", INK, LATE)], size=NOTE_PT + 0.5, gap=0.16)
        py -= 0.52
        gap = 0.3
        colw = (pw - gap) / 2
        cols = [("sd_pp", "Percentage points", (0, 6), [0, 2, 4, 6], "{:.0f}"),
                ("relative_sd_pct", "Relative to average", (0, 30), [0, 10, 20, 30], "{:.0f}%")]
        for j, (_, title, *_r) in enumerate(cols):
            text(fig, px + j * (colw + gap), py, title, NOTE_PT + 0.5, TEXT, INK3, va="top")
        py -= 0.2
        row = 0.52
        for i, (f, name) in enumerate(ROWS):
            g = s.loc[f]
            a, r = g.sd_pp[LATE] / g.sd_pp[EARLY] - 1, g.relative_sd_pct[LATE] / g.relative_sd_pct[EARLY] - 1
            v = verdict(a, r)
            top = py - i * row
            text(fig, px, top, name, SMALL_PT + 0.5, TEXT_SEMI, INK, va="top")
            text(fig, px + pw, top, v, NOTE_PT + 0.5, TEXT if "held" in v else TEXT_SEMI, INK3 if "held" in v else INK,
                 va="top", ha="right")
            for j, (col, _, lim, tk, fmt) in enumerate(cols):
                ax = axes(fig, px + j * (colw + gap), top - row + 0.06, colw, 0.24)
                ax.set(xlim=lim, ylim=(-1, 1), yticks=[])
                ax.set_xticks(tk, [fmt.format(t) for t in tk] if i == len(ROWS) - 1 else [])
                ticks(ax, NOTE_PT, grid="x")
                e, l = g[col][EARLY], g[col][LATE]
                if abs(l - e) > 0.08 * lim[1]:
                    ax.annotate("", (l, 0), (e, 0), arrowprops=dict(arrowstyle="-|>,head_width=0.18,head_length=0.35", color=CONTEXT,
                                                                     lw=1.1, shrinkA=4, shrinkB=4), zorder=2)
                ax.plot(e, 0, "o", ms=6, mfc=BG, mec=INK3, mew=1.4, zorder=3)
                ax.plot(l, 0, "o", ms=6, color=INK, mec=BG, mew=0.6, zorder=4)
        panel_bottom = py - len(ROWS) * row - 0.2
        return min(bottom, panel_bottom) - 0.05

    note = "Team rates averaged within each period; corners below the break. Gap = SD across teams; relative = SD ÷ league average."
    return compact(draw, note, NBA, w, gap=0.12)
