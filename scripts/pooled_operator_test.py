"""Pooled 7-48 h operator comparison with uncertainty (exploratory).

The report's Part 2 tests 7-24 h and 25-48 h separately. Any claim about
"7-48 h" needs a pooled test of its own, with an interval on the MAE
difference rather than a bare p-value. This script scores Track A and
Track B against the community-archive vintages at matched issue times
(2026-07 onward), reports every bucket with both tests and the bootstrap
95% interval of the mean error difference, and states whether the interval
supports equivalence at a 5% margin.

Writes results/exploratory/pooled_operator_test.json and the per-pair
errors to results/exploratory/leg2_pairs.parquet (also used by the
decision replay). The sealed artifacts are not touched.

Run:
    PYTHONPATH=src uv run python scripts/pooled_operator_test.py \
        --run-a runs/<final-A> --run-b runs/<final-B>
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
sys.path.insert(0, "scripts")

from score_operator_legs import MATCH_TOLERANCE, model_predictions_at  # noqa: E402

from gbcarbon import evaluate, metrics  # noqa: E402

OUT_DIR = Path("results/exploratory")
EQUIVALENCE_MARGIN_PCT = 5.0

BUCKETS = {
    "01_06h": (0.0, 6.0, 12),
    "07_24h": (6.0, 24.0, 48),
    "25_48h": (24.0, 48.0, 96),
    "07_48h_pooled": (6.0, 48.0, 96),
    "overall": (0.0, 48.0, 96),
}


def compare(joined: pd.DataFrame, model_col: str) -> list[dict]:
    err_model = (joined[model_col] - joined["y"]).abs()
    err_op = (joined["operator_vintage"] - joined["y"]).abs()
    rows = []
    for bucket, (lo, hi, steps) in BUCKETS.items():
        mask = (joined["horizon_h"] > lo) & (joined["horizon_h"] <= hi)
        a = err_model[mask].to_numpy()
        b = err_op[mask].to_numpy()
        diff = a - b
        boot = metrics.block_bootstrap_test(diff)
        dm = metrics.dm_test_hac(a, b, steps)
        mae_op = float(b.mean())
        ci = [float(boot["ci95"][0]), float(boot["ci95"][1])]
        ci_pct = [round(100 * c / mae_op, 2) for c in ci]
        rows.append(
            {
                "bucket": bucket,
                "n": int(mask.sum()),
                "mae_model": round(float(a.mean()), 2),
                "mae_operator": round(mae_op, 2),
                "delta_pct": round(100 * (a.mean() - mae_op) / mae_op, 2),
                "diff_ci95_g": [round(c, 3) for c in ci],
                "diff_ci95_pct_of_operator": ci_pct,
                "bootstrap_p": round(float(boot["p_value"]), 5),
                "dm_p": round(float(dm["p_value"]), 5),
                "dm_stat": round(float(dm["dm_stat"]), 3),
                "equivalent_at_5pct_margin": bool(
                    max(abs(ci_pct[0]), abs(ci_pct[1])) < EQUIVALENCE_MARGIN_PCT
                ),
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-a", default="runs/20261121T115304Z_trackA_finalA")
    parser.add_argument("--run-b", default="runs/20261121T115450Z_trackB_finalB")
    parser.add_argument("--leg2-start", default="2026-07-01")
    args = parser.parse_args()

    history = pd.read_parquet("data/raw/neso_api_history.parquet")
    weather = pd.read_parquet("data/raw/weather_prev_runs.parquet")
    community = pd.read_parquet("data/external/community_vintages.parquet")
    community["capture_utc"] = pd.to_datetime(community["capture_utc"], utc=True)
    community["window_start"] = pd.to_datetime(community["window_start"], utc=True)
    vintages = community[
        community["capture_utc"] >= pd.Timestamp(args.leg2_start, tz="UTC")
    ]

    bundles = {
        "track_a": evaluate.ModelBundle(Path(args.run_a)),
        "track_b": evaluate.ModelBundle(Path(args.run_b)),
    }
    issues = pd.DatetimeIndex(vintages["capture_utc"].unique()).round("30min").unique()
    preds = model_predictions_at(issues, history, weather, bundles)

    payload: dict = {
        "computed_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"),
        "note": (
            "Exploratory analysis. Community-archive vintages at matched issue "
            "times, 2026-07 onward; out of sample for models trained through "
            "2024. Equivalence flag = bootstrap 95% CI of the MAE difference "
            f"entirely within +/-{EQUIVALENCE_MARGIN_PCT}% of the operator MAE."
        ),
        "models": {},
    }
    pairs_frames = []
    for name, model_preds in preds.items():
        joined = evaluate.score_against_vintages(
            model_preds, vintages, MATCH_TOLERANCE
        ).dropna(subset=["operator_vintage", "y"])
        joined = joined.sort_values(["issue_time", "target_time"])
        payload["models"][name] = compare(joined, "p50")
        keep = joined[
            ["issue_time", "target_time", "horizon_h", "y", "operator_vintage"]
        ].copy()
        keep["model"] = name
        keep[["p10", "p50", "p90"]] = joined[["p10", "p50", "p90"]]
        pairs_frames.append(keep)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.concat(pairs_frames, ignore_index=True).to_parquet(
        OUT_DIR / "leg2_pairs.parquet", index=False
    )
    (OUT_DIR / "pooled_operator_test.json").write_text(
        json.dumps(payload, indent=2) + "\n"
    )
    print(json.dumps(payload["models"]["track_b"], indent=2))
    print(f"-> {OUT_DIR / 'pooled_operator_test.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
