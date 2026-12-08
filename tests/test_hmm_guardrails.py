from pathlib import Path

import pandas as pd
import pytest

pytest.importorskip("hmmlearn")

from recession_monitor.hmm import eligible_features, load_series, state_with_corroboration, walk_forward

ROOT = Path(__file__).resolve().parents[1]


def test_seed_reproducibility_and_future_append_invariance():
    # Use committed observed history to exercise the fitter, independently of the
    # separately supplied licensed monthly spread used in the actual evaluation.
    history = pd.read_csv(ROOT / "outputs/indicator_history.csv", parse_dates=["month"], index_col="month")
    features = history[["unemployment_rise_12m", "cfnai_ma3", "baa_spread"]].dropna().head(123).copy()
    features["cfnai_ma3"] *= -1
    short, short_fit = walk_forward(features.iloc[:-1])
    full, full_fit = walk_forward(features)
    repeat, repeat_fit = walk_forward(features)
    assert short_fit == full_fit == repeat_fit
    assert full["probability"].notna().any()
    pd.testing.assert_frame_equal(short, full.iloc[:-1])
    pd.testing.assert_frame_equal(full, repeat)


def test_stale_input_is_unknown_and_baseline_is_preserved():
    raw = ROOT / "data/raw"
    as_of = pd.Timestamp("2026-12-08")
    sources = {"UNRATE": load_series(raw / "UNRATE.csv", "UNRATE").loc[:"2026-01-01"],
               "CFNAIMA3": load_series(raw / "CFNAIMA3.csv", "CFNAIMA3"),
               "BAA10YM": pd.Series(dtype=float, index=pd.DatetimeIndex([]))}
    result = state_with_corroboration({"overall_state": "ORANGE"}, pd.DataFrame(), sources, as_of)
    assert result["overall_state"] == "ORANGE"
    assert result["hmm_corroboration"]["state"] == "UNKNOWN"
    assert result["hmm_corroboration"]["probability"] is None
    assert "UNRATE" in result["hmm_corroboration"]["missing_or_stale"]
    dates = pd.date_range("2026-07-31", "2026-11-30", freq=pd.offsets.MonthEnd())
    assert eligible_features(sources, dates)["credit_spread"].isna().all()
