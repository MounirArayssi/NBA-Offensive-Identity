"""Build the team-season feature table from cached raw data.

    python -m src.build --season 2016-17

Writes to data/processed/:
  offensive_features_<season>.parquet / .csv  one row per team: raw counts + features
  team_performance_<season>.parquet           efficiency stats, kept apart from style
  quality_<season>.csv                        validation checks (summary in docs/data_quality.md)
"""

import argparse
from pathlib import Path

import pandas as pd

from src.collect import PLAY_TYPES
from src.features.organization import organization
from src.features.shot_creation import shot_creation
from src.features.shot_selection import shot_selection
from src.load import load
from src.validate import validate, write_report

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "processed"


def build(season: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    def get(name):
        return load(season, name)

    trad, adv = get("team_traditional"), get("team_advanced")
    synergy = pd.concat([get(f"synergy_{p.lower()}") for p in PLAY_TYPES])
    player_box = get("player_traditional")
    player_tracking = get("player_possessions")

    layers = [
        shot_selection(trad, adv, get("shot_locations")),
        shot_creation(get("tracking_catchshoot"), get("tracking_pullupshot"), get("tracking_drives"),
                      get("tracking_possessions"), adv, get("team_scoring"), synergy),
        organization(get("tracking_passing"), get("tracking_possessions"), adv, player_box, player_tracking),
    ]
    features = get("tracking_catchshoot")[["team_id", "team_abbreviation", "team_name"]].merge(
        trad[["team_id", "gp"]], on="team_id", validate="1:1")
    for layer in layers:
        features = features.merge(layer, on="team_id", how="left", validate="1:1")
    assert len(features) == len(trad) == 30, f"{season}: expected 30 teams, got {len(features)}"
    features.insert(0, "season", season)

    performance = trad[["team_id", "fg_pct", "fg3_pct"]].merge(
        adv[["team_id", "w_pct", "off_rating", "net_rating", "efg_pct", "ts_pct", "pace"]], on="team_id")
    performance.insert(0, "season", season)
    return features, performance, validate(features, adv, player_box, player_tracking)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--season", nargs="+", required=True)
    args = parser.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for season in args.season:
        features, performance, quality = build(season)
        features.to_parquet(OUT_DIR / f"offensive_features_{season}.parquet", index=False)
        features.to_csv(OUT_DIR / f"offensive_features_{season}.csv", index=False)
        performance.to_parquet(OUT_DIR / f"team_performance_{season}.parquet", index=False)
        quality.to_csv(OUT_DIR / f"quality_{season}.csv", index=False)
        n = quality.status.value_counts()
        print(f"{season}: {features.shape[0]} teams x {features.shape[1]} columns | "
              f"checks: {n.get('pass', 0)} pass, {n.get('warn', 0)} warn, {n.get('fail', 0)} fail")
    write_report(OUT_DIR, ROOT / "docs" / "data_quality.md")


if __name__ == "__main__":
    main()
