"""Prospective operator legs (2 and 3): re-runnable, maturing over time.

Leg 2: this project's sealed-eval models vs community-archive vintages at
matched issue times on 2026-07 onward (out-of-sample for models trained
through 2024; the archive's 2023-2024 months instead yield the operator's own
horizon curve as context).

Leg 3: the deployed model's issued forecasts (forecasts/history/, the
project's own vintages) vs this repo's own hourly fw48h operator log at
matched issue times. The issued files already embed the weather available
at issue, so no re-prediction and no refreshed raw pulls are needed;
actuals beyond the frozen history pull are fetched live. The sample starts
near zero and grows as the logger runs. Note the model here is the deployed
refit, not the sealed-evaluated Track B.

Unlike the sealed run, this script is MEANT to be re-run (weekly self-scoring
summarizes continuously; `make refresh` re-runs this before submission).

Run:
    PYTHONPATH=src uv run python scripts/score_operator_legs.py \
        --run-a runs/<final-A> --run-b runs/<final-B> \
        --own-vintages <path to vintages dir from the vintage-log branch>
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")

from gbcarbon import conformal, evaluate, features, scoring  # noqa: E402
from gbcarbon.scoring import load_vintages  # noqa: E402
from gbcarbon.train import gb_holiday_dates  # noqa: E402

OUT_DIR = Path("results/legs")
MATCH_TOLERANCE = pd.Timedelta(minutes=30)


def model_predictions_at(
    issues: pd.DatetimeIndex,
    history: pd.DataFrame,
    weather: pd.DataFrame,
    bundles: dict[str, evaluate.ModelBundle],
) -> dict[str, pd.DataFrame]:
    hol = gb_holiday_dates(issues.min().year - 1, issues.max().year + 1)
    frame = features.build_training_frame(
        history, issues, holiday_dates=hol, weather_prev=weather
    )
    if frame.empty:  # nothing matured yet at these issue times
        return {name: pd.DataFrame() for name in bundles}
    return {
        name: conformal.apply_trailing(
            bundle.predict(frame, calibrate=False),
            seed_offsets=bundle.conformal["offsets"],
        )
        for name, bundle in bundles.items()
    }


def leg_rows(
    label: str,
    vintages: pd.DataFrame,
    history: pd.DataFrame,
    weather: pd.DataFrame,
    bundles: dict[str, evaluate.ModelBundle],
) -> dict:
    captures = pd.DatetimeIndex(vintages["capture_utc"].unique()).sort_values()
    if len(captures) == 0:
        return {"leg": label, "n_captures": 0, "comparisons": []}
    issues = captures.round("30min").unique()
    preds = model_predictions_at(issues, history, weather, bundles)

    out: dict = {
        "leg": label,
        "n_captures": int(len(captures)),
        "capture_span": [
            captures.min().strftime("%Y-%m-%dT%H:%MZ"),
            captures.max().strftime("%Y-%m-%dT%H:%MZ"),
        ],
        "comparisons": [],
    }
    for name, model_preds in preds.items():
        out["comparisons"].append(_model_vs_vintages(name, model_preds, vintages))
    return out


def _model_vs_vintages(
    name: str, model_preds: pd.DataFrame, vintages: pd.DataFrame
) -> dict:
    if model_preds.empty:
        return {"model": name, "n": 0, "note": "nothing matured yet"}
    joined = evaluate.score_against_vintages(
        model_preds, vintages, MATCH_TOLERANCE
    ).dropna(subset=["operator_vintage", "y"])
    if joined.empty:
        return {"model": name, "n": 0}
    joined = joined.sort_values(["issue_time", "target_time"])
    err_model = (joined["p50"] - joined["y"]).abs().to_numpy()
    err_op = (joined["operator_vintage"] - joined["y"]).abs().to_numpy()
    try:
        rows = evaluate.paired_comparison(
            err_model, err_op, joined["horizon_h"], f"{name}_vs_operator_vintage"
        )
    except ValueError:  # too few pairs for block inference yet
        rows = [
            {
                "comparison": f"{name}_vs_operator_vintage",
                "bucket": "overall",
                "n": int(len(joined)),
                "mae_a": round(float(err_model.mean()), 2),
                "mae_b": round(float(err_op.mean()), 2),
                "note": "n too small for block inference yet",
            }
        ]
    return {"model": name, "rows": rows}


def leg3_rows(own: pd.DataFrame, history: pd.DataFrame) -> dict:
    """Leg 3: the deployed model's issued forecasts vs the own operator log.

    The dated files under forecasts/history/ are the model's true vintages,
    issued with whatever weather was live at the time, so scoring them needs
    no re-prediction and keeps working after the frozen raw pulls go stale.
    Actuals beyond the history pull are fetched from the API.
    """
    label = "leg3_own_logged_fw48h"
    if own.empty:
        return {"leg": label, "n_captures": 0, "comparisons": []}
    captures = pd.DatetimeIndex(own["capture_utc"].unique()).sort_values()
    out: dict = {
        "leg": label,
        "n_captures": int(len(captures)),
        "capture_span": [
            captures.min().strftime("%Y-%m-%dT%H:%MZ"),
            captures.max().strftime("%Y-%m-%dT%H:%MZ"),
        ],
        "model_source": "deployed refit's issued forecasts (forecasts/history/)",
        "comparisons": [],
    }
    deployed_cal = Path("models/deployed/conformal.json")
    default_offsets = (
        json.loads(deployed_cal.read_text()).get("offsets", {})
        if deployed_cal.exists()
        else {}
    )
    issued = scoring.load_model_forecasts(Path("forecasts"), default_offsets)
    if issued.empty:
        out["comparisons"].append(
            {"model": "deployed", "n": 0, "note": "no issued forecasts yet"}
        )
        return out
    preds = issued.rename(
        columns={"issued_utc": "issue_time", "window_start": "target_time"}
    )
    preds["horizon_h"] = (
        preds["target_time"] - preds["issue_time"]
    ).dt.total_seconds() / 3600
    grid = features.half_hour_grid(history)["actual"]
    preds["y"] = grid.reindex(pd.DatetimeIndex(preds["target_time"])).to_numpy()
    matured = preds["target_time"] < datetime.now(UTC) - pd.Timedelta(hours=1)
    missing = preds["y"].isna() & matured
    if missing.any():
        fresh = scoring.fetch_actuals(
            preds.loc[missing, "target_time"].min().to_pydatetime(),
            datetime.now(UTC),
        )
        lookup = fresh.set_index("window_start")["actual"]
        preds.loc[missing, "y"] = lookup.reindex(
            pd.DatetimeIndex(preds.loc[missing, "target_time"])
        ).to_numpy()
    out["comparisons"].append(_model_vs_vintages("deployed", preds, own))
    return out


def operator_context_curve(vintages: pd.DataFrame, history: pd.DataFrame) -> list:
    """The archive operator's own MAE by horizon bucket (2023-2024 context)."""
    grid = features.half_hour_grid(history)["actual"]
    v = vintages.copy()
    v["y"] = grid.reindex(pd.DatetimeIndex(v["window_start"])).to_numpy()
    v = v.dropna(subset=["y", "forecast"])
    v["horizon_h"] = (v["window_start"] - v["capture_utc"]).dt.total_seconds() / 3600
    from gbcarbon.train import bucket_of

    rows = []
    for bucket, group in v.groupby(bucket_of(v["horizon_h"])):
        err = (group["forecast"] - group["y"]).abs()
        rows.append(
            {
                "bucket": str(bucket),
                "mae": round(float(err.mean()), 2),
                "n": int(len(group)),
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-a", required=True)
    parser.add_argument("--run-b", required=True)
    parser.add_argument("--own-vintages", required=True)
    parser.add_argument("--leg2-start", default="2026-07-01")
    args = parser.parse_args()

    history = pd.read_parquet("data/raw/neso_api_history.parquet")
    weather = pd.read_parquet("data/raw/weather_prev_runs.parquet")
    bundles = {
        "track_a": evaluate.ModelBundle(Path(args.run_a)),
        "track_b": evaluate.ModelBundle(Path(args.run_b)),
    }

    community = pd.read_parquet("data/external/community_vintages.parquet")
    community["capture_utc"] = pd.to_datetime(community["capture_utc"], utc=True)
    community["window_start"] = pd.to_datetime(community["window_start"], utc=True)
    leg2_mask = community["capture_utc"] >= pd.Timestamp(args.leg2_start, tz="UTC")

    own = load_vintages(Path(args.own_vintages))
    own = own.rename(columns={"window_end": "_we"}).drop(columns=["_we"])

    payload = {
        "computed_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"),
        "leg2": leg_rows(
            "leg2_community_archive",
            community[leg2_mask],
            history,
            weather,
            bundles,
        ),
        "leg2_context_operator_curve_2023_24": operator_context_curve(
            community[~leg2_mask], history
        ),
        "leg3": leg3_rows(own, history),
        "labels": {
            "leg2": (
                "archive vintages at matched issue times, 2026-07 onward; "
                "out-of-sample for models trained through 2024; no 2025 archive"
            ),
            "leg3": (
                "own hourly fw48h log vs the deployed refit's issued "
                "forecasts at matched issue times; the sample starts near "
                "zero and grows as the logger runs"
            ),
        },
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "legs.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload["leg2"]["comparisons"], indent=2)[:1200])
    print(json.dumps(payload["leg3"], indent=2)[:600])
    print(f"-> {OUT_DIR / 'legs.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
