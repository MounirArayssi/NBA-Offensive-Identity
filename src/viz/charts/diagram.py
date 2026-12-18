"""17: methodology diagram, "Measuring Offensive Identity".

Content follows src/analysis.CORE (original three layers), src/specs.REVISED / REVISED_NO_BREAK
(five dimensions) and notebooks 06-07 (feature validation). No data is plotted.

Layer colours (checked with the dataviz palette validator on #F5F2E9, all pairs: CVD dE >= 13.3,
normal-vision dE >= 20.9, contrast >= 3:1). Each original layer and its revised dimensions share a hue.

Drawn by `python -m src.viz`.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from src.viz.charts.court import tint
from src.viz.style import (BG, compact, FAINT, GRID, HEAD, header, INK, INK2, INK3, LABEL_PT, line, NOTE_PT,
                           SMALL_PT, text, TEXT, TEXT_ITAL, TEXT_SEMI, W)

WHERE, HOW, WHO = "#B8741A", "#3A6FB0", "#8E2F5C"
LAYERS = [("Where", "do teams shoot?", WHERE), ("How", "do teams create shots?", HOW), ("Who", "controls the offense?", WHO)]
# dimension, parent colour, metrics: (label, continues after the 2024-25 tracking change)
DIMS = [("Shot selection", WHERE, [("Three-point rate", True), ("Rim, paint, midrange", True), ("Corner share of 3s", True)]),
        ("Shot creation", HOW, [("Catch-and-shoot 3s", True), ("Half-court play mix", True), ("Drives", False)]),
        ("Tempo", HOW, [("Pace", True), ("Transition", True)]),
        ("Ball movement", WHO, [("Passes", False), ("Seconds per touch", False)]),
        ("Responsibility", WHO, [("Who shoots", True), ("Who shoots 3s", True), ("Who holds the ball", False)])]
CHECKS = ["Within-season reliability", "Overlap between features", "Rotation-depth check", "2024–25 tracking check"]
CHANGES = {0: "+ corner share", 2: "+ transition, pace", 3: "split in two"}


def box(fig, x, y, w, h, fc, ec="none", ls="-", lw=0.9, r=0.05):
    """Rounded box with its top-left corner at (x, y), in inches."""
    fig.add_artist(FancyBboxPatch((x, y - h), w, h, boxstyle=f"round,pad=0,rounding_size={r}", transform=fig.dpi_scale_trans,
                                  fc=fc, ec=ec, ls=ls, lw=lw))


def arrow(fig, a, b, color=INK3, lw=1.1, ls="-"):
    fig.add_artist(FancyArrowPatch(a, b, transform=fig.dpi_scale_trans, arrowstyle="-|>,head_width=2.2,head_length=4",
                                   color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0))


def stage(fig, y, label, x=None):
    text(fig, fig.margin if x is None else x, y, label.upper(), 7.5, TEXT_SEMI, INK3, va="top")
    return y - 0.24


def metric(fig, x, y, label, kept, color):
    fig.add_artist(plt.Line2D([x + 0.04], [y], transform=fig.dpi_scale_trans, marker="o", ms=4, ls="",
                              mfc=color if kept else BG, mec=color, mew=1.1))
    text(fig, x + 0.12, y, label, SMALL_PT - 0.5, TEXT, INK if kept else INK2, va="center")


def card(fig, x, y, w, name, color, metrics, h):
    box(fig, x, y, w, h, tint(color, 0.1))
    line(fig, [x + 0.05, x + w - 0.05], [y - 0.02, y - 0.02], color, 3.2, solid_capstyle="butt")
    text(fig, x + 0.1, y - 0.12, name, LABEL_PT, TEXT_SEMI, INK, va="top")
    for k, (lab, kept) in enumerate(metrics):
        metric(fig, x + 0.08, y - 0.43 - k * 0.19, lab, kept, color)


def c17(w=W):
    narrow = w < 5

    def draw(fig):
        m, cw_all = fig.margin, fig.W - 2 * fig.margin
        y = header(fig, "Measuring Offensive Identity",
                   "Three questions became five dimensions; teams are then compared on style alone.")
        y -= 0.18

        # 1 original framework
        y = stage(fig, y, "Original framework")
        gap = 0.12
        if narrow:
            spans = [(m + i * (cw_all + gap) / 3, (cw_all - 2 * gap) / 3) for i in range(3)]
        else:
            cw = (cw_all - 4 * gap) / 5
            col = [m + i * (cw + gap) for i in range(5)]
            spans = [(col[0], cw), (col[1], 2 * cw + gap), (col[3], 2 * cw + gap)]
        bh = 0.62
        for (x, wd), (name, q, c) in zip(spans, LAYERS):
            box(fig, x, y, wd, bh, tint(c, 0.22))
            text(fig, x + wd / 2, y - 0.1, name, 17 if not narrow else 15, HEAD, INK, va="top", ha="center")
            text(fig, x + wd / 2, y - bh + 0.1, q, NOTE_PT + 0.5, TEXT, INK2, va="bottom", ha="center")
        mids = [x + wd / 2 for x, wd in spans]
        y -= bh

        # 2 feature validation band
        y -= 0.22
        top_band = y
        bandh = 0.78 if not narrow else 1.02
        box(fig, m, y, cw_all, bandh, FAINT)
        text(fig, m + 0.12, y - 0.1, "FEATURE VALIDATION", 7.5, TEXT_SEMI, INK3, va="top")
        chips_per_row = 4 if not narrow else 2
        chw = (cw_all - 0.24 - (chips_per_row - 1) * 0.1) / chips_per_row
        for k, c in enumerate(CHECKS):
            r, q = divmod(k, chips_per_row)
            cx, cy = m + 0.12 + q * (chw + 0.1), y - 0.34 - r * 0.33
            box(fig, cx, cy, chw, 0.27, BG, ec=GRID, r=0.12)
            text(fig, cx + chw / 2, cy - 0.135, c, NOTE_PT + 0.3, TEXT, INK, va="center", ha="center")
        for xm, (_, _, c) in zip(mids, LAYERS):
            line(fig, [xm, xm], [top_band + 0.22, top_band], c, 1.6)
        y -= bandh

        # 3 revised framework
        y -= 0.42
        ch = 1.02
        if not narrow:
            for i, (name, c, mets) in enumerate(DIMS):
                card(fig, col[i], y, cw, name, c, mets, ch)
            # parent -> children connectors through the band
            for parent, kids in ((0, [0]), (1, [1, 2]), (2, [3, 4])):
                xm, c = mids[parent], LAYERS[parent][2]
                xs = [col[k] + cw / 2 for k in kids]
                line(fig, [xm, xm], [y + 0.42, y + 0.27], c, 1.6)
                if len(xs) > 1:
                    line(fig, [xs[0], xs[-1]], [y + 0.27, y + 0.27], c, 1.6)
                for xk in xs:
                    arrow(fig, (xk, y + 0.27), (xk, y + 0.01), c, 1.6)
            for i, note in CHANGES.items():
                text(fig, col[i] + cw / 2 + 0.06, y + 0.14, note, NOTE_PT, TEXT_ITAL, INK3, va="center")
            y -= ch
        else:
            half = (cw_all - gap) / 2
            rows = [[0], [1, 2], [3, 4]]
            for r, kids in enumerate(rows):
                c = LAYERS[r][2]
                arrow(fig, (mids[r], y + 0.42), (mids[r], y + 0.01), c, 1.6) if r == 0 else None
                for j, k in enumerate(kids):
                    name, cc, mets = DIMS[k]
                    wd = cw_all if len(kids) == 1 else half
                    card(fig, m + j * (half + gap), y, wd, name, cc, mets, ch)
                y -= ch + 0.12
            y += 0.12
        y -= 0.16
        text(fig, m, y, "REVISED FRAMEWORK", 7.5, TEXT_SEMI, INK3, va="center")
        x1 = m + (1.35 if not narrow else 0)
        if narrow:
            y -= 0.22
        fig.add_artist(plt.Line2D([x1 + 0.04], [y], transform=fig.dpi_scale_trans, marker="o", ms=4, ls="", mfc=INK3, mec=INK3))
        text(fig, x1 + 0.12, y, "retained for 2013–26", NOTE_PT, TEXT, INK2, va="center")
        x2 = x1 + 1.3
        if narrow:
            x2, y = x1, y - 0.2
        fig.add_artist(plt.Line2D([x2 + 0.04], [y], transform=fig.dpi_scale_trans, marker="o", ms=4, ls="", mfc=BG, mec=INK3,
                                  mew=1.1))
        text(fig, x2 + 0.12, y, "excluded from comparisons spanning the 2024–25 tracking change", NOTE_PT, TEXT, INK2, va="center")
        y -= 0.2

        # 4 similarity
        arrow(fig, (fig.W / 2, y), (fig.W / 2, y - 0.25), INK3, 1.2)
        y -= 0.35
        y = stage(fig, y, "Style similarity")
        steps = [("Fixed scales", "one ruler for all seasons"), ("Distance", "on each dimension"),
                 ("Offensive style\ndistance", "Lower = more similar")]
        sh, aw = 0.7, 0.22
        if not narrow:
            sep = 1.4
            sw = (cw_all - sep - 0.75 - 2 * aw) / 3
        else:
            sep = cw_all
            sw = (cw_all - 2 * aw) / 3
        for k, (a, b) in enumerate(steps):
            x = m + k * (sw + aw)
            box(fig, x, y, sw, sh, tint(INK3, 0.12) if k < 2 else tint(INK, 0.85), r=0.05)
            dark = k == 2
            text(fig, x + sw / 2, y - 0.12, a, SMALL_PT + 0.5, TEXT_SEMI, BG if dark else INK, va="top", ha="center", linespacing=1.1)
            text(fig, x + sw / 2, y - sh + 0.1, b, NOTE_PT, TEXT, BG if dark else INK2, va="bottom", ha="center")
            if k < 2:
                arrow(fig, (x + sw + 0.03, y - sh / 2), (x + sw + aw - 0.03, y - sh / 2), INK3, 1.2)
        end = m + 3 * sw + 2 * aw
        if not narrow:
            sx, sy = fig.W - m - sep, y
        else:
            sx, sy = m, y - sh - 0.35
        box(fig, sx, sy, sep, sh, BG, ec=INK3, ls=(0, (3, 2)), lw=0.9)
        text(fig, sx + sep / 2, sy - 0.12, "Judged separately", SMALL_PT + 0.5, TEXT_SEMI, INK, va="top", ha="center")
        text(fig, sx + sep / 2, sy - sh + 0.1, "offensive rating · win %", NOTE_PT, TEXT, INK2, va="bottom", ha="center")
        if not narrow:
            arrow(fig, (end + 0.05, y - sh / 2), (sx - 0.05, y - sh / 2), INK3, 1.0, ls=(0, (2, 2)))
            text(fig, (end + sx) / 2, y - sh / 2 - 0.1, "afterwards", NOTE_PT, TEXT_ITAL, INK3, va="top", ha="center")
            return y - sh - 0.15
        arrow(fig, (m + 2.5 * sw + 2 * aw, y - sh - 0.02), (m + 2.5 * sw + 2 * aw, sy + 0.02), INK3, 1.0, ls=(0, (2, 2)))
        text(fig, m + 2.5 * sw + 2 * aw + 0.08, y - sh - 0.17, "afterwards", NOTE_PT, TEXT_ITAL, INK3, va="center")
        return sy - sh - 0.15

    return compact(draw, "", "", w, gap=0.1)
