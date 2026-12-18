"""Feature specifications and season windows (compared in notebooks/07_framework_sensitivity.ipynb).

ORIGINAL / ORIGINAL_NO_BREAK are the baseline three-layer framework (src.analysis.CORE).
REVISED is the five-layer alternative; its choices follow notebooks/06_feature_validation.ipynb:
- corner share returns to shot selection (reliable within seasons, split-half r about 0.7, and unlike any other feature)
- the half-court play-type mix enters as ONE item, and transition moves to a tempo layer
- ball movement is separated from responsibility
- concentration is measured relative to minutes concentration
Tracking features hit by the 2024-25 break are dropped from the *_NO_BREAK versions.

Usage: from src.specs import REVISED_NO_BREAK, TRACK; pass a spec to src.framework.pair_table.
"""

from src.analysis import CORE
from src.features.extended import HALF_COURT
from src.similarity import CORE_NO_BREAK

SHOT = ["three_point_rate", "restricted_area_rate", "paint_non_ra_rate", "midrange_rate"]
HC = [f"hc_{t}" for t in HALF_COURT]

# Seasons: shot-location history from 2000-01, the tracking era from 2013-14, and the index bases.
HIST = [f"{y}-{str(y + 1)[-2:]}" for y in range(2000, 2026)]
TRACK = HIST[13:]
HIST_BASE, TRACK_BASE = HIST[:15], TRACK[2:5]          # 2000-15 and 2015-18

# Historical specification: the only features measured the same way since 2000-01.
H1 = {"Shot selection": [*SHOT, "corner_three_share"]}

ORIGINAL = CORE
ORIGINAL_NO_BREAK = CORE_NO_BREAK

REVISED = {
    "Shot selection": [*SHOT, "corner_three_share"],
    "Shot creation": ["catch_shoot_three_share", "drives_per_100", ("half-court play mix", "rms", HC)],
    "Ball movement": ["passes_per_100", "avg_sec_per_touch"],
    "Tempo": ["pace", "transition_frequency"],
    "Responsibility": ["fga_hhi_per_minutes", "three_pa_hhi_per_minutes", "possession_time_hhi_per_minutes"],
}
REVISED_NO_BREAK = {
    "Shot selection": REVISED["Shot selection"],
    "Shot creation": ["catch_shoot_three_share", ("half-court play mix", "rms", HC)],
    "Tempo": REVISED["Tempo"],
    "Responsibility": ["fga_hhi_per_minutes", "three_pa_hhi_per_minutes"],
}
