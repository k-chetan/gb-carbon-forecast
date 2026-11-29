"""Overnight EV charging replay (exploratory, simulation only).

Replays one concrete decision against historical actuals: a car plugs in
during the evening and needs a 3 h charge (21 kWh) complete by a morning
deadline. Strategies compared on identical nights:

  - charge_now:   start at plug-in
  - fixed_0030:   a dumb timer, start 00:30
  - model_p50:    cleanest 3 h block by the model median
  - model_p90:    cleanest 3 h block by the model p90 (cautious variant)
  - operator:     cleanest 3 h block by the operator's forward curve
                  (2026 window only, where vintages exist)
  - oracle:       cleanest 3 h block in hindsight (upper bound)
  - worst:        dirtiest 3 h block in hindsight (lower bound)

Everything here is a simulated replay of attributed emissions under NESO's
methodology against published actuals. No user behaviour was observed and
no causal or metered reduction is claimed.

Part 1 runs on the sealed 2025 predictions over a plug-in/deadline grid.
Part 2 runs on the 2026 community-vintage window at matched issue times
(requires results/exploratory/leg2_pairs.parquet from
scripts/pooled_operator_test.py). Part 3 counts days without an issued
forecast in the live history, where the fallback is the fixed timer.

Writes results/exploratory/decision_replay.json.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

OUT = Path("results/exploratory/decision_replay.json")
CHARGE_KWH = 21.0
BLOCK = 6  # 3 h of half-hour windows


def replay_night(w: pd.DataFrame, pick_cols: dict[str, str]) -> dict | None:
    """One night's outcome per strategy; None if any needed data is missing."""
    w = w.sort_values("target_time").reset_index(drop=True)
    rolls = {name: w[col].rolling(BLOCK).mean() for name, col in pick_cols.items()}
    y_roll = w["y"].rolling(BLOCK).mean()
    if y_roll[BLOCK - 1 :].isna().any():
        return None
    out = {"charge_now": float(y_roll[BLOCK - 1])}
    fixed = w[(w["target_time"].dt.hour == 3) & (w["target_time"].dt.minute == 0)].index
    if len(fixed) == 0 or fixed[0] < BLOCK - 1:
        return None
    out["fixed_0030"] = float(y_roll[fixed[0]])
    for name, roll in rolls.items():
        valid = roll[BLOCK - 1 :]
        if valid.isna().any():
            return None
        out[name] = float(y_roll[int(valid.idxmin())])
    out["oracle"] = float(y_roll[BLOCK - 1 :].min())
    out["worst"] = float(y_roll[BLOCK - 1 :].max())
    return out


def summarize(nights: list[dict]) -> dict:
    frame = pd.DataFrame(nights)
    means = frame.mean()
    now, fixed, oracle = means["charge_now"], means["fixed_0030"], means["oracle"]
    rows: dict = {
        "n_nights": int(len(frame)),
        "mean_intensity_g_per_kwh": {k: round(float(v), 1) for k, v in means.items()},
        "saving_g_per_charge_vs_charge_now": {},
        "saving_g_per_charge_vs_fixed_0030": {},
    }
    for k, v in means.items():
        if k in ("charge_now", "worst"):
            continue
        rows["saving_g_per_charge_vs_charge_now"][k] = round(CHARGE_KWH * (now - v), 0)
        if k != "fixed_0030":
            rows["saving_g_per_charge_vs_fixed_0030"][k] = round(
                CHARGE_KWH * (fixed - v), 0
            )
    for name in frame.columns:
        if name.startswith("model") or name == "operator":
            rows[f"{name}_share_of_oracle_saving_vs_now"] = (
                round(float((now - means[name]) / (now - oracle)), 3)
                if now > oracle
                else None
            )
            rows[f"{name}_nights_worse_than_charge_now"] = round(
                float((frame[name] > frame["charge_now"]).mean()), 3
            )
    return rows


def sealed_grid() -> dict:
    df = pd.read_parquet("results/sealed/sealed_predictions.parquet")
    dd = df.dropna(subset=["y"])
    grid = {}
    for plug in (17, 18, 19, 20):
        for deadline in (7, 8):
            max_h = (24 - plug) + deadline
            nights = []
            for _, grp in dd[dd["issue_time"].dt.hour == plug].groupby("issue_time"):
                w = grp[(grp["horizon_h"] >= 0.5) & (grp["horizon_h"] <= max_h)]
                if len(w) < max_h * 2:
                    continue
                night = replay_night(
                    w.rename(columns={"b_p50": "p50", "b_p90": "p90"}),
                    {"model_p50": "p50", "model_p90": "p90"},
                )
                if night:
                    nights.append(night)
            grid[f"plugin_{plug}00_deadline_{deadline:02d}00"] = summarize(nights)
    return grid


def window_2026() -> dict | None:
    pairs_path = Path("results/exploratory/leg2_pairs.parquet")
    if not pairs_path.exists():
        return None
    pairs = pd.read_parquet(pairs_path)
    pairs = pairs[pairs["model"] == "track_b"]
    evening = pairs[pairs["issue_time"].dt.hour.isin((17, 18, 19))].copy()
    evening["date"] = evening["issue_time"].dt.date
    nights = []
    for _, day in evening.groupby("date"):
        # the capture closest to 18:00 that night
        issue = min(
            day["issue_time"].unique(),
            key=lambda t: abs(pd.Timestamp(t).hour + pd.Timestamp(t).minute / 60 - 18),
        )
        w = day[(day["issue_time"] == issue) & (day["horizon_h"] <= 14)]
        if len(w) < 28:
            continue
        night = replay_night(w, {"model_p50": "p50", "operator": "operator_vintage"})
        if night:
            nights.append(night)
    return summarize(nights) if nights else None


def live_forecast_gaps() -> dict:
    stamps = sorted(
        pd.Timestamp(p.stem.replace("T", " ").replace("Z", ""), tz="UTC")
        for p in Path("forecasts/history").glob("*.json")
    )
    if not stamps:
        return {"days_observed": 0}
    days = pd.date_range(stamps[0].floor("D"), stamps[-1].floor("D"), freq="D")
    issued_days = {s.floor("D") for s in stamps}
    missing = [d.strftime("%Y-%m-%d") for d in days if d not in issued_days]
    return {
        "days_observed": len(days),
        "days_without_forecast": missing,
        "note": "On a day without a fresh forecast the fallback is the fixed timer.",
    }


def main() -> int:
    payload = {
        "computed_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"),
        "charge_kwh": CHARGE_KWH,
        "note": (
            "Simulated replay of attributed emissions (NESO methodology) "
            "against published actuals. No observed user behaviour; no causal "
            "or metered claim. Savings in grams CO2e per 21 kWh charge."
        ),
        "sealed_2025_grid": sealed_grid(),
        "window_2026_jul_nov": window_2026(),
        "live_forecast_gaps": live_forecast_gaps(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    headline = payload["sealed_2025_grid"]["plugin_1800_deadline_0800"]
    print(json.dumps(headline, indent=2))
    print(json.dumps(payload["window_2026_jul_nov"], indent=2))
    print(f"-> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
