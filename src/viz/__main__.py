"""Draft publication graphics.

python -m src.viz            export chart data (outputs/figures/data), then draw every chart
python -m src.viz --draw     redraw from the exported CSVs only
python -m src.viz --palettes render 01, 03 and 05 in each candidate palette (drafts/palettes/)

Drafts go to outputs/figures/drafts/<stem>.png (300 dpi) and .svg (text as outlines);
<stem>_mobile.* is a 4.8 in layout for charts that need one. outputs/figures/README.md is the
preview gallery with each chart's takeaway, placement and overlap notes.
"""
import argparse

from src.viz import style as S
from src.viz.charts import court as C, diagram as G, dimensions as D, history as H, results as R, teams as T

# stem, function, mobile layout?, section, takeaway, placement, overlaps, main or appendix
CHARTS = [
    ("01_three_point_vs_convergence", H.c01, True, "Historical evolution",
     "League 3PA rate went from 17% to 42%, but the spread between teams stayed around 4 points: a league shift is not convergence.",
     "Opening: separates the two ideas the article rests on.", "02 (same data at team level).", "main"),
    ("02_every_team_three_point_rate", H.c02, False, "Historical evolution",
     "Every team moved up together; Houston 2016–20 was the one far outlier.",
     "Opening, after 01, or instead of 01's top panel.", "01.", "main (or swap with 01)"),
    ("03_historical_shot_diversity", H.c03, True, "Historical evolution",
     "Shot profiles converged from the late 2000s, before the Warriors era; 2023–24 is the low of 26 seasons; 2024–26 partly rebounded.",
     "Flagship chart: the historical answer.", "04 (which features drive it), 08 (robustness).", "main"),
    ("04_shot_selection_spread", H.c04, False, "Historical evolution",
     "Corner share converged on every scale; midrange gaps shrank only in points because midrange shrank.",
     "Shot-selection section, after 03.", "03.", "main or appendix"),
    ("04b_shot_selection_court", C.c04b, True, "Historical evolution",
     "Same finding as 04 on a half-court: midrange fell from 33% to 11% of shots and threes doubled, but only corner share converged.",
     "Alternative to 04 (use one, not both).", "04 (same data), 01.", "main (alternative to 04)"),
    ("05_decline_by_dimension", D.c05, True, "Dimensions of offensive identity",
     "Ball movement and tempo converged most (−25%, −22%); half-court shot creation least (−7%).",
     "Core finding: which dimensions converged.", "06 (same numbers over time).", "main"),
    ("06_five_dimensions_over_time", D.c06, False, "Dimensions of offensive identity",
     "Each dimension took its own path; shot creation and tempo bounced back after 2023–24, responsibility kept falling.",
     "Follows 05, or replaces it if one chart must cover time and dimension.", "05, 15.", "main or appendix"),
    ("07_pair_distances", D.c07, False, "Dimensions of offensive identity",
     "The whole distribution of team-pair distances moved left, so ordinary teams converged, not only the extremes.",
     "Supports the 'everyone, not just outliers' point.", "09 (upper tail).", "main"),
    ("08_appendix_methodology", D.c08, False, "Methodology",
     "All 16 specifications put 2021–24 diversity at 80–89% of 2015–18; no single franchise drives it.",
     "Methodology appendix.", "05, 03.", "appendix"),
    ("09_distinctiveness_over_time", T.c09, False, "Distinctive and unique offenses",
     "The most extreme offenses (Houston 2018–19, Golden State 2015–17) have no equal since 2020; Miami 2025–26 comes closest.",
     "Team section opener.", "07, 12.", "main"),
    ("10_warriors_vs_rockets", T.c10, False, "Distinctive and unique offenses",
     "Golden State stood out on movement (off-screen, cuts, passing); Houston on isolation and threes off the dribble.",
     "Case study: the two outlier offenses.", "11.", "main"),
    ("11_league_vs_outliers", T.c11, False, "Distinctive and unique offenses",
     "The league passed Golden State's three-point rate but moved away from its identity; it moved toward Houston's shot mix, not its isolation.",
     "Directly after 10.", "10.", "main"),
    ("11b_league_distance_to_outliers", T.c11b, True, "Distinctive and unique offenses",
     "Against fixed references, the average offense moved from 1.94 to 2.82 away from 2015–16 Golden State; its distance from 2018–19 Houston has stayed at 2.10–2.31 since.",
     "Directly after 10; a simpler alternative to the top half of 11.", "11 (same data).", "main (alternative to 11)"),
    ("12_distinctive_vs_unique", T.c12, False, "Distinctive and unique offenses",
     "The two measures mostly agree; a few teams have no close match without being far from the league.",
     "Definitions box or appendix.", "09, 13.", "appendix"),
    ("13_uniqueness_vs_results", R.c13, False, "Effectiveness",
     "Unique offenses are only loosely tied to better offense (ρ 0.18; 0.12 without GSW and HOU) and not to wins.",
     "Style vs results section.", "14.", "main"),
    ("14_similar_style_different_results", R.c14, False, "Effectiveness",
     "2023–24 Indiana and its two closest matches shared a style but finished 10–11 points apart in offensive rating.",
     "Style vs results section, after 13.", "13.", "main"),
    ("15_rebound", R.c15, False, "Recent developments",
     "Diversity partly returned in 2024–26, in tempo and shot creation; responsibility kept converging; Miami adds the most.",
     "Closing section: is diversity coming back?", "06, 09.", "main"),
    ("16_closest_pair", R.c16, True, "Distinctive and unique offenses",
     "2013–14 Atlanta and 2016–17 Sacramento are the closest pair from different seasons (0.42, 2nd of 73,515); relative to their own leagues they are far apart, because the league moved between them.",
     "Short subsection on 'offensive twins', after 11/11b.", "14 (similar style, different results).", "main"),
    ("17_measuring_offensive_identity", G.c17, True, "Methodology",
     "Where / How / Who became shot selection, shot creation + tempo, ball movement + responsibility after feature validation; similarity is computed on style, results are judged afterwards.",
     "Method box near the top of the article, or the start of the appendix.", "08 (robustness).", "main or appendix"),
]


def draw():
    issues = {}
    for stem, fn, mobile, *_ in CHARTS:
        issues[stem] = S.save(fn(), stem)
        if mobile:
            issues[stem + "_mobile"] = S.save(fn(S.W_MOBILE), stem + "_mobile")
    for k, v in issues.items():
        print(f"{k}: {'ok' if not v else v}")
    gallery()


def palettes(stems=("01_three_point_vs_convergence", "03_historical_shot_diversity", "05_decline_by_dimension")):
    charts = {c[0]: c for c in CHARTS}
    lines = ["# Palette comparison", "", "Charts 01, 03 and 05 in each candidate accent pair (neutrals unchanged).", ""]
    for name, (a, b) in S.PALETTES.items():
        S.use(name)
        lines += [f"## {name.replace('_', ' + ')}  (`{a}`, `{b}`)", ""]
        for stem in stems:
            _, fn, mobile, *_ = charts[stem]
            for w, suffix in [(S.W, "")] + ([(S.W_MOBILE, "_mobile")] if mobile else []):
                out = f"palettes/{stem[:2]}_{name}{suffix}"
                issues = S.save(fn(w), out)
                print(out, "ok" if not issues else issues)
            lines.append(f"![{stem} {name}](drafts/palettes/{stem[:2]}_{name}.png)")
        lines.append("")
    S.use("burgundy_blue")
    (S.OUT / "PALETTES.md").write_text("\n".join(lines), encoding="utf-8")


def gallery():
    lines = ["# Chart drafts: preview gallery", "",
             "Drafts for editorial selection (the article will use about 7–9). Regenerate with `python -m src.viz`. "
             "Each chart: `drafts/<stem>.png` (300 dpi), `.svg` (text as outlines), `data/` CSV of the plotted numbers, "
             "source in `src/viz/charts/`. Charts 01–04 use the historical shot-location measure (2000–01 on); "
             "05–15 use the tracking-era framework (2013–14 on).", "",
             "| # | Chart | Takeaway | Where | Overlaps | Use |", "|---|---|---|---|---|---|"]
    for stem, _, mobile, section, take, where, overlap, use in CHARTS:
        mob = f" ([mobile](drafts/{stem}_mobile.png))" if mobile else ""
        lines.append(f"| {stem.split('_')[0]} | [{stem.split('_', 1)[1].replace('_', ' ')}](drafts/{stem}.png){mob} | {take} | {where} | {overlap} | {use} |")
    lines += ["", "## Previews", ""]
    section = None
    for stem, _, _, sec, take, *_ in CHARTS:
        if sec != section:
            lines += [f"### {sec}", ""]
            section = sec
        lines += [f"**{stem}**: {take}", "", f"![{stem}](drafts/{stem}.png)", ""]
    (S.OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draw", action="store_true", help="redraw from outputs/figures/data only")
    parser.add_argument("--palettes", action="store_true", help="palette comparison for 01, 03, 05 only")
    args = parser.parse_args()
    if args.palettes:
        palettes()
        raise SystemExit
    if not args.draw:
        from src.viz.data import export
        export()
    draw()
