"""Joint interval coverage for multi-hour decisions (exploratory).

The sealed 80.2% is marginal coverage of single half-hour windows. A user
acting on a k-hour block cares about different events: all windows of the
block inside the band (joint), or the block's mean inside the band of means.
This script measures both on the sealed Track B predictions, for 1 h, 3 h
and 6 h blocks at 7-48 h horizons.

Writes results/exploratory/joint_coverage.json. Reads the sealed artifacts,
never modifies them.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

OUT = Path("results/exploratory/joint_coverage.json")
BLOCK_HOURS = (1, 3, 6)


def main() -> int:
    df = pd.read_parquet("results/sealed/sealed_predictions.parquet")
    d = (
        df.dropna(subset=["y"])
        .loc[df["horizon_h"] >= 7.0]
        .sort_values(["issue_time", "target_time"])
        .copy()
    )
    d["inside"] = (d["y"] >= d["b_p10"]) & (d["y"] <= d["b_p90"])

    results = {}
    for hours in BLOCK_HOURS:
        k = hours * 2
        joint = mean_in = n_blocks = 0
        for _, grp in d.groupby("issue_time"):
            grp = grp.reset_index(drop=True)
            for s in range(0, len(grp) - k + 1, k):
                blk = grp.iloc[s : s + k]
                step = blk["target_time"].diff().dropna()
                if not (step == pd.Timedelta("30min")).all():
                    continue
                n_blocks += 1
                joint += bool(blk["inside"].all())
                mean_in += bool(
                    blk["b_p10"].mean() <= blk["y"].mean() <= blk["b_p90"].mean()
                )
        results[f"{hours}h_blocks"] = {
            "n_blocks": n_blocks,
            "joint_all_windows_inside": round(joint / n_blocks, 4),
            "block_mean_inside_mean_band": round(mean_in / n_blocks, 4),
        }

    half_hour = round(float(d["inside"].mean()), 4)
    payload = {
        "computed_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"),
        "note": (
            "Exploratory analysis on the sealed Track B predictions, horizons "
            "7-48 h, non-overlapping blocks. Marginal half-hour coverage does "
            "not transfer to multi-window events."
        ),
        "marginal_half_hour_coverage_7_48h": half_hour,
        "blocks": results,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
