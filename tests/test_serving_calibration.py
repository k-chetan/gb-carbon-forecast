"""Serving-side trailing conformal: offsets from the job's own scored history.

The sealed evaluation calibrates from trailing matured errors. These tests
pin the serving path to the same design: seed offsets until enough windows
mature, then the finite-sample quantile of raw conformity scores, with the
applied offset undone first.
"""

import json

import numpy as np
import pandas as pd

from gbcarbon.conformal import _finite_sample_q, serving_offsets
from gbcarbon.scoring import load_model_forecasts, score_model

NOW = pd.Timestamp("2026-11-29 06:00", tz="UTC")
SEED = {"01_06h": 7.0, "07_24h": 7.3, "25_48h": 8.9}


def test_empty_history_keeps_seed_offsets():
    offsets, meta = serving_offsets(pd.DataFrame(), SEED, NOW)
    assert offsets == SEED
    assert all(m["mode"] == "static_seed" and m["n"] == 0 for m in meta.values())


def test_small_pool_keeps_seed_offsets():
    scored = pd.DataFrame(
        {
            "window_start": [NOW - pd.Timedelta(days=1)] * 10,
            "bucket": ["07_24h"] * 10,
            "p10": [-3.0] * 10,
            "p90": [3.0] * 10,
            "actual": [0.0] * 10,
            "widen_applied": [2.0] * 10,
        }
    )
    offsets, meta = serving_offsets(scored, SEED, NOW)
    assert offsets == SEED
    assert meta["07_24h"] == {"mode": "static_seed", "n": 10}


def test_matured_pool_yields_trailing_quantile():
    # raw band [-1, 1] served with widen 2.0; actual = 1 + s gives raw score s
    scores = np.linspace(0.0, 10.0, 500)
    scored = pd.DataFrame(
        {
            "window_start": [NOW - pd.Timedelta(days=2)] * 500,
            "bucket": ["07_24h"] * 500,
            "p10": [-3.0] * 500,
            "p90": [3.0] * 500,
            "actual": 1.0 + scores,
            "widen_applied": [2.0] * 500,
        }
    )
    offsets, meta = serving_offsets(scored, SEED, NOW)
    assert meta["07_24h"] == {"mode": "trailing", "n": 500}
    assert offsets["07_24h"] == _finite_sample_q(scores, 0.2)
    # untouched buckets fall back to their seeds
    assert offsets["01_06h"] == SEED["01_06h"]
    assert offsets["25_48h"] == SEED["25_48h"]


def test_stale_rows_outside_window_are_ignored():
    scored = pd.DataFrame(
        {
            "window_start": [NOW - pd.Timedelta(days=45)] * 500,
            "bucket": ["07_24h"] * 500,
            "p10": [-3.0] * 500,
            "p90": [3.0] * 500,
            "actual": np.linspace(1.0, 11.0, 500),
            "widen_applied": [2.0] * 500,
        }
    )
    offsets, meta = serving_offsets(scored, SEED, NOW)
    assert meta["07_24h"]["mode"] == "static_seed"
    assert offsets == SEED


def _forecast_payload(issued: str, offsets: dict | None) -> dict:
    windows = []
    for h in (1.0, 30.0):  # one window per bucket of interest
        start = pd.Timestamp(issued.replace("Z", "+00:00")) + pd.Timedelta(hours=h)
        windows.append(
            {
                "start": start.strftime("%Y-%m-%dT%H:%MZ"),
                "end": (start + pd.Timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%MZ"),
                "p10": 50.0,
                "p50": 100.0,
                "p90": 150.0,
            }
        )
    payload = {
        "schema_version": "1.1",
        "issued_utc": issued,
        "model": "test",
        "windows": windows,
    }
    if offsets is not None:
        payload["calibration"] = {"method": "trailing", "offsets": offsets}
    return payload


def test_load_model_forecasts_tracks_applied_offsets(tmp_path):
    history = tmp_path / "history"
    history.mkdir()
    own = {"01_06h": 5.0, "07_24h": 6.0, "25_48h": 7.0}
    default = {"01_06h": 1.0, "07_24h": 2.0, "25_48h": 3.0}
    (history / "a.json").write_text(
        json.dumps(_forecast_payload("2026-11-22T06:00Z", own))
    )
    (history / "b.json").write_text(
        json.dumps(_forecast_payload("2026-11-23T06:00Z", None))
    )
    df = load_model_forecasts(tmp_path, default)
    assert len(df) == 4
    with_block = df[df["issued_utc"] == pd.Timestamp("2026-11-22T06:00Z")]
    without = df[df["issued_utc"] == pd.Timestamp("2026-11-23T06:00Z")]
    assert sorted(with_block["widen_applied"]) == [5.0, 7.0]  # 1 h and 30 h buckets
    assert sorted(without["widen_applied"]) == [1.0, 3.0]
    # widen_applied survives scoring into the parquet the serving job reads
    actuals = pd.DataFrame(
        {"window_start": df["window_start"], "actual": 100.0}
    ).drop_duplicates()
    scored = score_model(df, actuals)
    assert "widen_applied" in scored.columns
