"""Draw every chart.

Usage:
    python -m src.viz            recompute the chart data (figures/data/*.csv), then draw every chart
    python -m src.viz --draw     redraw from the saved CSVs only (fast; for design changes)

Each chart is saved as figures/<stem>.png (300 dpi) and .svg (text as outlines). Chart code lives
in src/viz/charts/, the shared look in src/viz/style.py. Prints any overlapping or clipped text it finds.
"""
import argparse

from src.viz import style as S
from src.viz.charts import court as C, diagram as G, dimensions as D, history as H, results as R, teams as T

# stem, drawing function
CHARTS = [
    ("01_three_point_vs_convergence", H.c01),
    ("02_every_team_three_point_rate", H.c02),
    ("03_historical_shot_diversity", H.c03),
    ("04_shot_selection_spread", H.c04),
    ("04b_shot_selection_court", C.c04b),
    ("05_decline_by_dimension", D.c05),
    ("06_five_dimensions_over_time", D.c06),
    ("07_pair_distances", D.c07),
    ("08_appendix_methodology", D.c08),
    ("09_distinctiveness_over_time", T.c09),
    ("10_warriors_vs_rockets", T.c10),
    ("11_league_vs_outliers", T.c11),
    ("11b_league_distance_to_outliers", T.c11b),
    ("12_distinctive_vs_unique", T.c12),
    ("13_uniqueness_vs_results", R.c13),
    ("14_similar_style_different_results", R.c14),
    ("15_rebound", R.c15),
    ("16_closest_pair", R.c16),
    ("17_measuring_offensive_identity", G.c17),
]


def draw():
    for stem, fn in CHARTS:
        issues = S.save(fn(), stem)
        print(f"{stem}: {'ok' if not issues else issues}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draw", action="store_true", help="redraw from figures/data only")
    if not parser.parse_args().draw:
        from src.viz.data import export
        export()
    draw()
