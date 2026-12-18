"""Unit tests on small SYNTHETIC data (made-up numbers, no API calls).

Run: python -m pytest
"""

import json

import pandas as pd
import pytest

from src import load as load_module
from src.features.organization import concentration
from src.features.shot_creation import per_100
from src.load import load, snake, to_frame


def test_snake():
    assert snake("FG3A") == "fg3a"
    assert snake("In The Paint (Non-RA)") == "in_the_paint_non_ra"


def test_to_frame_two_row_header():
    response = {"resultSets": {
        "headers": [
            {"columnsToSkip": 1, "columnSpan": 2, "columnNames": ["Restricted Area", "Mid-Range"]},
            {"columnNames": ["TEAM_ID", "FGM", "FGA", "FGM", "FGA"]},
        ],
        "rowSet": [[1, 5, 10, 2, 8]],
    }}
    df = to_frame(response)
    assert list(df.columns) == ["team_id", "restricted_area_fgm", "restricted_area_fga", "mid_range_fgm", "mid_range_fga"]
    assert df.mid_range_fga.iloc[0] == 8


def test_traded_player_counts_for_requested_team(tmp_path, monkeypatch):
    # The API labels a traded player with his last team even in another team's request.
    monkeypatch.setattr(load_module, "RAW_DIR", tmp_path)
    folder = tmp_path / "2000-01" / "player_traditional"
    folder.mkdir(parents=True)
    for team_id, fga in [(1, 100), (2, 300)]:
        response = {"resultSets": [{"headers": ["PLAYER_ID", "TEAM_ID", "FGA"], "rowSet": [[7, 2, fga]]}]}
        (folder / f"{team_id}.json").write_text(json.dumps({"response": response}))
    df = load("2000-01", "player_traditional")
    assert df.set_index("team_id").fga.to_dict() == {1: 100, 2: 300}


def test_concentration():
    players = pd.DataFrame({"team_id": [1, 1, 1, 1, 2], "fga": [50, 30, 10, 10, 40]})
    c = concentration(players, "fga", "fga")
    assert c.loc[1, "fga_hhi"] == pytest.approx(0.5**2 + 0.3**2 + 0.1**2 + 0.1**2)
    assert c.loc[1, "fga_top1_share"] == pytest.approx(0.5)
    assert c.loc[1, "fga_top3_share"] == pytest.approx(0.9)
    assert c.loc[2, "fga_hhi"] == pytest.approx(1.0)  # one player takes every shot


def test_per_100_uses_tracked_games():
    df = pd.DataFrame({"poss": [8200.0], "gp": [82]})
    # 80 tracked games -> 8000 tracked possessions
    assert per_100(pd.Series([4000.0]), pd.Series([80]), df).iloc[0] == pytest.approx(50.0)
