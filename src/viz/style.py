"""Visual system for "Are NBA Teams Becoming More Alike?".

Follows the portfolio style guide (NBA-Player-Archetypes/docs/visual_style_guide.md, Part II):
fixed neutrals, Barlow / Barlow Condensed, 7.2 in width, fit-to-content height, 0.42 in margins,
inch-based layout, italic method note, hairline + footer. Only the accents are project-specific.

Accents (burgundy + muted blue, checked with the dataviz palette validator on #F5F2E9):
  BURGUNDY  #8A2C40  the main measure (diversity, historical trends) and Houston
  BLUE      #336FAE  Golden State, and a second measure when one is needed
  OCHRE     #A26A1E  2025-26 Miami and the recent rebound
  GREEN     #136D44  2023-24 Indiana (Similar style, different results)
Burgundy, blue and ochre pass together on every pair (CVD dE >= 15, normal-vision dE >= 17.6).
Green is used only beside neutrals: it is too close to burgundy for red-green colour blindness.
Shapes back up hue (filled dot vs open ring). Convergence and divergence are never coloured as
good or bad.
"""
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "assets" / "fonts"
OUT = ROOT / "outputs" / "figures"
DRAFTS, FINAL, DATA = OUT / "drafts", OUT / "final", OUT / "data"


def _font(name):
    fm.fontManager.addfont(str(FONTS / name))
    return fm.FontProperties(fname=str(FONTS / name))


HEAD = _font("BarlowCondensed-Bold.ttf")
TEXT, TEXT_MED = _font("Barlow-Regular.ttf"), _font("Barlow-Medium.ttf")
TEXT_SEMI, TEXT_ITAL = _font("Barlow-SemiBold.ttf"), _font("Barlow-Italic.ttf")

# fixed neutrals
BG, INK, INK2, INK3 = "#F5F2E9", "#202321", "#4f514c", "#73746e"
GRID, CONTEXT, FAINT = "#D9D5CB", "#a3a199", "#e6e2d8"
RAMP = ["#b9b5ab", "#9a968c", "#6f6c65", "#45433f"]       # ordinal greys, light to dark

# project accents
BURGUNDY, BLUE, OCHRE, GREEN = "#8A2C40", "#336FAE", "#A26A1E", "#136D44"
TINT = "#e8d5d1"                                         # burgundy at ~15% on the background
TEAM = {"GSW": BLUE, "HOU": BURGUNDY, "IND": GREEN, "MIA": OCHRE}

# Candidate accent pairs under review (primary, secondary). All pass the validator on #F5F2E9:
# lightness band, chroma floor, CVD dE >= 14, normal-vision dE >= 19, contrast >= 4:1.
PALETTES = {
    "petrol_brick": ("#0F6A70", "#B5452B"),        # first drafts (petrol chroma just under the floor)
    "aubergine_bronze": ("#6E3A73", "#A26A1E"),
    "forest_slate": ("#136D44", "#4D72B5"),
    "burgundy_blue": ("#8A2C40", "#336FAE"),          # chosen
}
ACCENT = {"primary": BURGUNDY, "secondary": BLUE}   # mutable, so charts pick up use()


def use(palette: str):
    """Switch the primary / secondary accents for charts that read ACCENT."""
    ACCENT["primary"], ACCENT["secondary"] = PALETTES[palette]
NAME = {"GSW": "Golden State", "HOU": "Houston", "IND": "Indiana", "MIA": "Miami", "WAS": "Washington",
        "SAS": "San Antonio", "MEM": "Memphis", "OKC": "Oklahoma City", "PHI": "Philadelphia", "ORL": "Orlando",
        "MIL": "Milwaukee", "SAC": "Sacramento", "LAL": "LA Lakers", "BKN": "Brooklyn", "NYK": "New York", "POR": "Portland", "CHA": "Charlotte", "UTA": "Utah", "CHI": "Chicago", "DAL": "Dallas", "BOS": "Boston", "ATL": "Atlanta", "UTA": "Utah"}

TITLE_PT, SUB_PT, LABEL_PT, SMALL_PT, NOTE_PT = 18, 10.5, 9.5, 8.5, 7.5
W, W_MOBILE = 7.2, 4.8
AUTHOR = "Mounir Arayssi"
NBA = "Data: NBA.com Stats"
NBA_SYNERGY = "Data: NBA.com Stats, Synergy, Second Spectrum, Hawk-Eye"


HISTORICAL = "HISTORICAL MEASURE  ·  SHOT LOCATION ONLY  ·  2000–01 TO 2025–26"
TRACKING = "TRACKING-ERA MEASURE  ·  FIVE OFFENSIVE DIMENSIONS  ·  2013–14 TO 2025–26"


def season(s: str) -> str:
    """'2015-16' -> '2015–16' (en dash)."""
    return s.replace("-", "–")


def year(s: str) -> int:
    """'2015-16' -> 2015, so time axes keep real chronological spacing."""
    return int(s[:4])


def season_ticks(ax, years, short=False):
    ax.set_xticks(years, [f"{y % 100:02d}–{(y + 1) % 100:02d}" if short else f"{y}–{(y + 1) % 100:02d}" for y in years])


def kicker(fig, y, s):
    """Small uppercase coverage line (which measure, which seasons). Returns the y below it."""
    text(fig, fig.margin, y, s, 7.5, TEXT_SEMI, INK3, va="top")
    return y - 0.22


def ref(ax, v, axis="y", label=None, **kw):
    """Dashed INK3 reference line, optionally labelled at its end."""
    (ax.axhline if axis == "y" else ax.axvline)(v, color=INK3, lw=0.9, ls=(0, (3, 2)), zorder=1)
    if label:
        kw = {"size": NOTE_PT, "color": INK3, "fontproperties": TEXT, **kw}
        if axis == "y":
            ax.text(ax.get_xlim()[1], v, " " + label, va="center", ha="left", **kw)
        else:
            ax.text(v, ax.get_ylim()[1], label, va="bottom", ha="center", **kw)


# ----------------------------------------------------------------- layout (inches from bottom-left)
def figure(h, w=W):
    fig = plt.figure(figsize=(w, h), facecolor=BG)
    fig.W, fig.H = w, h
    fig.margin = 0.42 if w >= 5 else 0.24
    return fig


def text(fig, x, y, s, size=SMALL_PT, font=None, color=INK, **kw):
    return fig.text(x, y, s, transform=fig.dpi_scale_trans, fontproperties=font or TEXT, size=size, color=color, **kw)


def line(fig, xs, ys, color=GRID, lw=0.8, **kw):
    fig.add_artist(plt.Line2D(xs, ys, transform=fig.dpi_scale_trans, color=color, lw=lw, **kw))


def axes(fig, left, bottom, width, height):
    ax = fig.add_axes([left / fig.W, bottom / fig.H, width / fig.W, height / fig.H])
    ax.set_facecolor("none")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, labelsize=SMALL_PT, labelcolor=INK3, pad=3)
    return ax


def ticks(ax, size=SMALL_PT, grid="y"):
    """Barlow tick labels in INK3 and a light value-axis grid behind the data."""
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(TEXT)
        lab.set_fontsize(size)
        lab.set_color(INK3)
    if grid:
        ax.grid(axis=grid, color=GRID, lw=0.6, zorder=0)
        ax.set_axisbelow(True)


def wrap(s, width_in, pt):
    return "\n".join(textwrap.fill(p, max(10, int(width_in * 72 / (pt * 0.47)))) for p in s.split("\n"))


def header(fig, title, subtitle="", top=0.3):
    """Headline + wrapped subtitle; returns the y below them."""
    m = fig.margin
    tp = TITLE_PT if fig.W >= 5 else 14
    y = fig.H - top
    title = wrap(title, fig.W - 2 * m, tp * 0.82)
    text(fig, m, y, title, tp, HEAD, INK, va="top", linespacing=1.05)
    y -= tp * (1.22 + 1.3 * title.count("\n")) / 72
    if subtitle:
        sub = wrap(subtitle, fig.W - 2 * m, SUB_PT)
        text(fig, m, y, sub, SUB_PT, TEXT, INK2, va="top", linespacing=1.3)
        y -= SUB_PT * 1.3 * (sub.count("\n") + 1) / 72
    return y


def footer(fig, note="", src=NBA):
    m, w = fig.margin, fig.W
    y = 0.2
    if w < 5:
        if src:
            text(fig, m, y, src, NOTE_PT, TEXT, INK3, va="bottom")
            y += NOTE_PT * 1.5 / 72
        text(fig, m, y, f"Chart: {AUTHOR}", NOTE_PT, TEXT_SEMI, INK2, va="bottom")
    else:
        text(fig, m, y, f"Chart: {AUTHOR}", NOTE_PT, TEXT_SEMI, INK2, va="bottom")
        text(fig, w - m, y, src, NOTE_PT, TEXT, INK3, va="bottom", ha="right")
    y += NOTE_PT * 1.6 / 72 + 0.06
    line(fig, [m, w - m], [y, y], GRID, 0.7)
    y += 0.1
    if note:
        body = wrap(note, w - 2 * m, NOTE_PT)
        text(fig, m, y, body, NOTE_PT, TEXT_ITAL, INK3, va="bottom", linespacing=1.35)
        y += NOTE_PT * 1.35 * (body.count("\n") + 1) / 72 + 0.06
    return y


def compact(draw, note="", src=NBA, w=W, gap=0.3):
    """Draw once on a tall probe to measure the content, then at the exact height."""
    probe = figure(40, w)
    used = 40 - draw(probe)
    foot = footer(probe, note, src)
    plt.close(probe)
    fig = figure(used + gap + foot, w)
    draw(fig)
    footer(fig, note, src)
    return fig


def legend(fig, x, y, items, size=SMALL_PT, gap=0.24):
    """Inline legend row. items: (kind, color, label), kind in dot | ring | diamond | line | dash | bar."""
    for kind, color, label in items:
        if kind in ("line", "dash", "bar"):
            lw = {"line": 2.2, "dash": 1.2, "bar": 6}[kind]
            line(fig, [x, x + 0.24], [y, y], color, lw, ls=(0, (3, 2)) if kind == "dash" else "-", solid_capstyle="butt")
            x += 0.3
        else:
            marker = {"dot": "o", "ring": "o", "diamond": "D"}[kind]
            fig.add_artist(plt.Line2D([x + 0.06], [y], transform=fig.dpi_scale_trans, marker=marker, ms=6 if kind != "diamond" else 5.5,
                                      mfc=BG if kind == "ring" else color, mec=color, mew=1.6, ls=""))
            x += 0.18
        text(fig, x, y, label, size, TEXT, INK2, va="center")
        x += len(label) * size * 0.47 / 72 + gap
    return x


# ----------------------------------------------------------------- QA + export
def check(fig):
    """Text clipped by the canvas, or text boxes overlapping by more than 1.5 px."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    full = Bbox.from_bounds(0, 0, fig.W * fig.dpi, fig.H * fig.dpi)
    boxes = []
    for t in fig.findobj(matplotlib.text.Text):
        if not (t.get_visible() and t.get_text().strip()):
            continue
        b = t.get_window_extent(r)
        if b.width >= 1:
            boxes.append((t.get_text().replace("\n", " ")[:40], b))
    issues = [f"clipped: '{s}'" for s, b in boxes
              if b.x0 < full.x0 - 1 or b.y0 < full.y0 - 1 or b.x1 > full.x1 + 1 or b.y1 > full.y1 + 1]
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if min(a.x1, b.x1) - max(a.x0, b.x0) > 1.5 and min(a.y1, b.y1) - max(a.y0, b.y0) > 1.5:
                issues.append(f"overlap: '{boxes[i][0]}' x '{boxes[j][0]}'")
    return issues


def save(fig, stem):
    """drafts/<stem>.png (300 dpi) and .svg (text as outlines). Returns layout issues."""
    (DRAFTS / stem).parent.mkdir(parents=True, exist_ok=True)
    issues = check(fig)
    fig.savefig(DRAFTS / f"{stem}.png", dpi=300, facecolor=BG)
    with plt.rc_context({"svg.fonttype": "path", "svg.hashsalt": stem}):
        fig.savefig(DRAFTS / f"{stem}.svg", facecolor=BG, metadata={"Date": None})
    plt.close(fig)
    return issues


def csv(df: pd.DataFrame, stem: str):
    DATA.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA / f"{stem}.csv", index=False, float_format="%.4f", encoding="utf-8")


def read(stem: str) -> pd.DataFrame:
    return pd.read_csv(DATA / f"{stem}.csv")
