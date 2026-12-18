"""Similarity tests on SYNTHETIC teams (made-up numbers, no API calls).

Run: python -m pytest
"""

import numpy as np
import pandas as pd
import pytest

from src.similarity import diversity, franchise_change, jackknife_se, pair_distances, uniqueness

LAYERS = {"Where": ["x", "y"], "How": ["z"], "Who": ["w"]}


@pytest.fixture
def teams():
    rng = np.random.default_rng(0)
    df = pd.DataFrame(rng.normal(size=(12, 4)), columns=["x", "y", "z", "w"])
    df["season"] = ["s1"] * 6 + ["s2"] * 6
    df["team_abbreviation"] = [f"T{i}" for i in range(6)] * 2
    df["team_id"] = list(range(6)) * 2
    return df


def test_placebo_league_shift_leaves_diversity_unchanged(teams):
    shifted = teams.copy()
    shifted.loc[shifted.season == "s2", "x"] += 10  # every team in s2 takes "more threes"
    pd.testing.assert_frame_equal(diversity(teams, LAYERS), diversity(shifted, LAYERS))


def test_narrower_season_has_lower_diversity(teams):
    narrow = teams.copy()
    s2 = narrow.season == "s2"
    narrow.loc[s2, ["x", "y", "z", "w"]] = teams.loc[s2, ["x", "y", "z", "w"]] * 0.5
    d = diversity(narrow, LAYERS)
    assert (d.loc["s2"] < d.loc["s1"]).all()


def test_identical_teams_have_zero_distance(teams):
    same = teams.copy()
    same.loc[same.season == "s1", ["x", "y", "z", "w"]] = 1.0
    assert diversity(same, LAYERS).loc["s1"].eq(0).all()


def test_pairs_match_diversity(teams):
    pairs = pair_distances(teams, LAYERS)
    assert len(pairs) == 2 * 15  # 6 teams -> 15 pairs per season
    pd.testing.assert_series_equal(pairs.groupby("season").composite.mean(),
                                   diversity(teams, LAYERS).composite, check_names=False)


def test_jackknife_is_positive(teams):
    assert (jackknife_se(teams, LAYERS) > 0).all().all()


def test_franchise_change_is_zero_when_a_team_repeats_its_style(teams):
    repeat = teams.copy()
    repeat.loc[repeat.season == "s2", ["x", "y", "z", "w"]] = teams.loc[teams.season == "s1", ["x", "y", "z", "w"]].values
    change = franchise_change(repeat, LAYERS)
    assert len(change) == 6 and np.allclose(change.composite, 0)


def test_uniqueness_with_one_twin(teams):
    twin = teams.copy()
    s1 = twin.season == "s1"
    twin.loc[s1, ["x", "y", "z", "w"]] = 0.0
    twin.loc[twin.index[[0, 1]], ["x", "y", "z", "w"]] = 50.0  # two far-out teams that copy each other
    u = uniqueness(twin, LAYERS, k=1).set_index(["season", "team"]).composite
    assert u[("s1", "T0")] == 0 and u[("s1", "T1")] == 0
