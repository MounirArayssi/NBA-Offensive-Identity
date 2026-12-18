"""Draw every chart.

Usage:
    python -m src.viz            recompute the chart data (figures/data/*.csv), then draw every chart
    python -m src.viz --draw     redraw from the saved CSVs only (fast; for design changes)

Each chart is saved as figures/<stem>.png (300 dpi) and .svg (text as outlines); charts with a
phone layout also get <stem>_mobile.*. Chart code lives in src/viz/charts/, the shared look in
src/viz/style.py. Prints any overlapping or clipped text it finds.
"""
import argparse

from src.viz import style as S
from src.viz.charts import court as C, diagram as G, dimensions as D, history as H, results as R, teams as T

# stem, drawing function, also draw a 4.8 in phone layout?
CHARTS = [
    ("01_three_point_vs_convergence", H.c01, True),
    ("02_every_team_three_point_rate", H.c02, False),
    ("03_historical_shot_diversity", H.c03, True),
    ("04_shot_selection_spread", H.c04, False),
    ("04b_shot_selection_court", C.c04b, True),
    ("05_decline_by_dimension", D.c05, True),
    ("06_five_dimensions_over_time", D.c06, False),
    ("07_pair_distances", D.c07, False),
    ("08_appendix_methodology", D.c08, False),
    ("09_distinctiveness_over_time", T.c09, False),
    ("10_warriors_vs_rockets", T.c10, False),
    ("11_league_vs_outliers", T.c11, False),
    ("11b_league_distance_to_outliers", T.c11b, True),
    ("12_distinctive_vs_unique", T.c12, False),
    ("13_uniqueness_vs_results", R.c13, False),
    ("14_similar_style_different_results", R.c14, False),
    ("15_rebound", R.c15, False),
    ("16_closest_pair", R.c16, True),
    ("17_measuring_offensive_identity", G.c17, True),
]


def draw():
    for stem, fn, mobile in CHARTS:
        for w, name in [(S.W, stem)] + ([(S.W_MOBILE, stem + "_mobile")] if mobile else []):
            issues = S.save(fn(w), name)
            print(f"{name}: {'ok' if not issues else issues}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draw", action="store_true", help="redraw from figures/data only")
    if not parser.parse_args().draw:
        from src.viz.data import export
        export()
    draw()
