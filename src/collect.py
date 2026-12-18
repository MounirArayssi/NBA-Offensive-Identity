"""Collect raw NBA Stats responses into data/raw/<season>/.

    python -m src.collect --season 2016-17
    python -m src.collect --season 2016-17 --dataset shot_locations --refresh

Each file stores the untouched API response plus the request that produced it.
Cached files are reused; a failed request never overwrites one.
"""

import argparse
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from nba_api.stats import endpoints

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
DELAY, TIMEOUT, ATTEMPTS = 1.5, 30, 4

TEAM = {"season_type_all_star": "Regular Season", "per_mode_detailed": "Totals"}
TRACKING = {"season_type_all_star": "Regular Season", "per_mode_simple": "Totals"}
PLAY_TYPES = ["Isolation", "PRBallHandler", "PRRollman", "Postup", "Handoff",
              "OffScreen", "Cut", "Transition", "Spotup", "OffRebound", "Misc"]

# name -> (nba_api endpoint, params). Datasets ending in "/" are requested once per team.
DATASETS = {
    "team_traditional": ("LeagueDashTeamStats", {**TEAM, "measure_type_detailed_defense": "Base"}),
    "team_advanced": ("LeagueDashTeamStats", {**TEAM, "measure_type_detailed_defense": "Advanced"}),
    "team_scoring": ("LeagueDashTeamStats", {**TEAM, "measure_type_detailed_defense": "Scoring"}),
    "shot_locations": ("LeagueDashTeamShotLocations", {**TEAM, "distance_range": "By Zone"}),
    **{f"tracking_{m.lower()}": ("LeagueDashPtStats", {**TRACKING, "player_or_team": "Team", "pt_measure_type": m})
       for m in ["CatchShoot", "PullUpShot", "Drives", "Passing", "Possessions"]},
    **{f"synergy_{p.lower()}": ("SynergyPlayTypes", {**TRACKING, "player_or_team_abbreviation": "T",
                                                     "type_grouping_nullable": "offensive", "play_type_nullable": p})
       for p in PLAY_TYPES},
    "player_traditional/": ("LeagueDashPlayerStats", {**TEAM, "measure_type_detailed_defense": "Base"}),
    "player_possessions/": ("LeagueDashPtStats", {**TRACKING, "player_or_team": "Player", "pt_measure_type": "Possessions"}),
}

# Optional datasets, requested only when named with --dataset.
SHOT_CLOCK = {"24_22": "24-22", "22_18": "22-18 Very Early", "18_15": "18-15 Early",
              "15_7": "15-7 Average", "7_4": "7-4 Late", "4_0": "4-0 Very Late"}
SPLIT = ["team_traditional", "team_advanced", "shot_locations", *[n for n in DATASETS if n.startswith("tracking_")]]
EXTRA = {
    **{f"ptshot_clock_{k}": ("LeagueDashTeamPtShot", {**TRACKING, "shot_clock_range_nullable": v}) for k, v in SHOT_CLOCK.items()},
    "ptshot_dribbles_0": ("LeagueDashTeamPtShot", {**TRACKING, "dribble_range_nullable": "0 Dribbles"}),
    # Pre / post All-Star splits of the same team datasets, for split-half reliability.
    **{f"{half}_all_star/{name}": (DATASETS[name][0], {**DATASETS[name][1], "season_segment_nullable": seg})
       for half, seg in [("pre", "Pre All-Star"), ("post", "Post All-Star")] for name in SPLIT},
}
ALL = {**DATASETS, **EXTRA}

_last_request = 0.0


def fetch(endpoint: str, params: dict, path: Path, refresh: bool = False) -> dict:
    """Return the cached file at `path`, or request it from NBA Stats and save it."""
    global _last_request
    if path.exists() and not refresh:
        return json.loads(path.read_text())

    for attempt in range(1, ATTEMPTS + 1):
        time.sleep(max(0.0, DELAY - (time.monotonic() - _last_request)))
        _last_request = time.monotonic()
        try:
            logging.info("GET %s %s", endpoint, params)
            response = getattr(endpoints, endpoint)(**params, timeout=TIMEOUT).get_dict()
            break
        except (requests.RequestException, ValueError) as exc:  # network trouble or empty body: back off and retry
            logging.warning("attempt %d/%d failed: %s", attempt, ATTEMPTS, exc)
            if attempt == ATTEMPTS:
                raise
            time.sleep(3 * 2 ** (attempt - 1))
        # Any other error (e.g. an invalid parameter value) is raised immediately.

    if not (response.get("resultSets") or response.get("resultSet")):
        raise ValueError(f"{endpoint} returned no result sets: {str(response)[:200]}")
    record = {"endpoint": endpoint, "params": params,
              "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "response": response}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.with_suffix(".tmp").write_text(json.dumps(record))
    path.with_suffix(".tmp").replace(path)
    return record


def collect(season: str, name: str, refresh: bool = False) -> None:
    endpoint, params = ALL[name]
    params = {**params, "season": season}
    if not name.endswith("/"):
        fetch(endpoint, params, RAW_DIR / season / f"{name}.json", refresh)
        return
    # Per-team requests: the response labels traded players with their *last* team,
    # so the team is recorded from the request (the file name), not the response.
    collect(season, "team_traditional")
    teams = json.loads((RAW_DIR / season / "team_traditional.json").read_text())
    for team_id in (row[0] for row in teams["response"]["resultSets"][0]["rowSet"]):
        fetch(endpoint, {**params, "team_id_nullable": team_id}, RAW_DIR / season / name / f"{team_id}.json", refresh)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--season", nargs="+", required=True)
    parser.add_argument("--dataset", nargs="+", choices=list(ALL), help="default: all core datasets")
    parser.add_argument("--refresh", action="store_true", help="ignore cached files")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    for season in args.season:
        for name in args.dataset or DATASETS:
            collect(season, name, args.refresh)


if __name__ == "__main__":
    main()
