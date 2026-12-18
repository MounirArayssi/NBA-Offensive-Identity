"""Spec-based distance tests on SYNTHETIC teams (made-up numbers, no API calls)."""

import numpy as np
import pandas as pd
import pytest

from src import similarity
from src.framework import as_index, diversity, pair_table

LAYERS = {"Where": ["x", "y"], "How": ["z"], "Who": ["w"]}


@pytest.fixture
def teams():
    rng = np.random.default_rng(1)
    df = pd.DataFrame(rng.uniform(0.05, 0.5, size=(18, 4)), columns=["x", "y", "z", "w"])
    df["season"] = ["s1"] * 6 + ["s2"] * 6 + ["s3"] * 6
    df["team_abbreviation"] = [f"T{i}" for i in range(6)] * 3
    return df


def test_plain_spec_matches_original_method(teams):
    new = diversity(pair_table(teams, LAYERS))
    old = similarity.diversity(teams, LAYERS)
    pd.testing.assert_frame_equal(new[old.columns], old, check_names=False)


def test_placebo_holds_for_every_kind(teams):
    spec = {"A": [("mix", "hellinger", ["x", "y", "z"]), ("rel", "log", ["w"])], "B": [("mix", "aitchison", ["x", "y", "z"])]}
    shifted = teams.copy()
    shifted.loc[shifted.season == "s2", "w"] *= 3  # every team triples w: relative gaps unchanged
    assert np.allclose(diversity(pair_table(teams, spec))["A"], diversity(pair_table(shifted, spec))["A"])


def test_aitchison_ignores_league_wide_abandonment_of_a_category(teams):
    """If every team uses category x half as much, absolute gaps in x shrink but relative ones do not."""
    spec = {"rel": [("mix", "aitchison", ["x", "y", "z"])], "abs": [("mix", "rms", ["x", "y", "z"])]}
    abandoned = teams.copy()
    s3 = abandoned.season == "s3"
    abandoned.loc[s3, "x"] *= 0.1
    total = abandoned.loc[s3, ["x", "y", "z"]].sum(axis=1)
    before = teams.loc[s3, ["x", "y", "z"]].sum(axis=1)
    abandoned.loc[s3, ["x", "y", "z"]] = abandoned.loc[s3, ["x", "y", "z"]].mul(before / total, axis=0)
    d0, d1 = diversity(pair_table(teams, spec)), diversity(pair_table(abandoned, spec))
    assert np.isclose(d0.loc["s3", "rel"], d1.loc["s3", "rel"], rtol=1e-3)
    assert not np.isclose(d0.loc["s3", "abs"], d1.loc["s3", "abs"], rtol=1e-3)


def test_items_weighted_equally_within_a_layer(teams):
    doubled = teams.assign(x=teams.x * 100)  # units must not change the weighting
    assert np.allclose(diversity(pair_table(teams, LAYERS)), diversity(pair_table(doubled, LAYERS)))


def test_index_base_is_100(teams):
    idx = as_index(diversity(pair_table(teams, LAYERS)), ["s1", "s2"])
    assert np.allclose(idx.loc[["s1", "s2"]].mean(), 100)
