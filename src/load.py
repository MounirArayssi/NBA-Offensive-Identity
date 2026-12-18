"""Read cached raw responses as DataFrames with snake_case columns.

Usage: load("2016-17", "team_advanced") returns one cached dataset (run src.collect first).
"""

import json
import re

import pandas as pd

from src.collect import RAW_DIR


def snake(name: str) -> str:
    """'FG3A' -> 'fg3a', 'In The Paint (Non-RA)' -> 'in_the_paint_non_ra'."""
    return re.sub(r"[^0-9a-zA-Z]+", "_", name).strip("_").lower()


def to_frame(response: dict) -> pd.DataFrame:
    """First result set as a DataFrame. Shot-location endpoints use a two-row
    header (zone, then stat); those columns become '<zone>_<stat>'."""
    rs = response.get("resultSets", response.get("resultSet"))
    rs = rs if isinstance(rs, dict) else rs[0]
    headers = rs["headers"]
    if isinstance(headers[0], str):
        columns = [snake(h) for h in headers]
    else:
        zones, stats = headers[0], headers[1]["columnNames"]
        skip, span = zones["columnsToSkip"], zones["columnSpan"]
        columns = [snake(c) for c in stats[:skip]] + [
            f"{snake(zone)}_{snake(stat)}"
            for i, zone in enumerate(zones["columnNames"])
            for stat in stats[skip + i * span : skip + (i + 1) * span]
        ]
    return pd.DataFrame(rs["rowSet"], columns=columns)


def load(season: str, dataset: str) -> pd.DataFrame:
    """One dataset for one season. Per-team datasets (folders) are stacked, with
    `team_id` taken from the requested team rather than the response."""
    path = RAW_DIR / season / dataset
    if path.is_dir():
        frames = [to_frame(json.loads(f.read_text())["response"]).assign(team_id=int(f.stem))
                  for f in sorted(path.glob("*.json"))]
        return pd.concat(frames, ignore_index=True)
    return to_frame(json.loads(path.with_suffix(".json").read_text())["response"])
