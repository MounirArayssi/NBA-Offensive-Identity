"""Tests for the revised-framework features and specifications (synthetic data, no API calls).

Run: python -m pytest
"""

import pandas as pd
import pytest

from src.features.extended import HALF_COURT, derive
from src.specs import ORIGINAL, ORIGINAL_NO_BREAK, REVISED, REVISED_NO_BREAK


def columns(spec: dict) -> list[str]:
    return [c for items in spec.values() for it in items for c in ([it] if isinstance(it, str) else it[2])]


def test_half_court_mix_and_minutes_relative_concentration():
    # SYNTHETIC: two teams with made-up play-type frequencies and HHIs
    freq = {f"{t}_frequency": [0.1, 0.05] for t in HALF_COURT}
    df = pd.DataFrame({**freq, "transition_frequency": [0.2, 0.6], "minutes_hhi": [0.1, 0.08],
                       "fga_hhi": [0.12, 0.08], "three_pa_hhi": [0.2, 0.16], "possession_time_hhi": [0.15, 0.08]})
    out = derive(df)
    hc = out[[f"hc_{t}" for t in HALF_COURT]]
    assert hc.sum(axis=1).tolist() == pytest.approx([1, 1])
    assert hc.iloc[0].tolist() == pytest.approx(hc.iloc[1].tolist())  # transition volume does not leak into the mix
    assert out.fga_hhi_per_minutes.tolist() == pytest.approx([1.2, 1.0])  # 1 = shots spread exactly like minutes


@pytest.mark.parametrize("spec", [ORIGINAL, ORIGINAL_NO_BREAK, REVISED, REVISED_NO_BREAK])
def test_no_feature_counted_twice(spec):
    cols = columns(spec)
    assert len(cols) == len(set(cols))


def test_revised_does_not_double_count_transition():
    cols = columns(REVISED)
    assert "transition_frequency" in REVISED["Tempo"]
    assert not any(c.startswith("hc_transition") for c in cols)
