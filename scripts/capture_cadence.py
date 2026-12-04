"""Measured capture cadence and accumulation projection (exploratory).

The report projected Part 3 growth from the designed hourly cadence. The
platform scheduler delivers far fewer runs, so the projection must come
from the measured rate in the vintage manifest instead. Pass the manifest
from the vintage-log branch (default: .vintage-ro as laid out by
`make refresh`).

Writes results/exploratory/capture_cadence.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

OUT = Path("results/exploratory/capture_cadence.json")
TARGET = pd.Timestamp("2027-06-30", tz="UTC")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=".vintage-ro/vintages/manifest.json")
    args = parser.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())
    first = pd.Timestamp(manifest["created_utc"])
    last = pd.Timestamp(manifest["last_capture_utc"])
    captures = int(manifest["total_captures"])
    days = (last - first).total_seconds() / 86400
    per_day = captures / days
    remaining = (TARGET - last).total_seconds() / 86400
    projected = captures + per_day * remaining

    gaps = manifest.get("gaps", [])
    forecasts = len(list(Path("forecasts/history").glob("*.json")))
    f_days = max((last - pd.Timestamp("2026-11-21T12:00Z")).total_seconds() / 86400, 1)

    payload = {
        "computed_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"),
        "note": (
            "Exploratory. Measured scheduler delivery, not the designed "
            "cadence. The designed cadence is 48 captures/day (two cron "
            "entries per hour)."
        ),
        "window": [str(first), str(last)],
        "days_measured": round(days, 1),
        "captures": captures,
        "captures_per_day_measured": round(per_day, 1),
        "designed_captures_per_day": 48,
        "delivery_ratio": round(per_day / 48, 3),
        "gaps_over_2h": len(gaps),
        "gap_hours_total": round(sum(g["hours"] for g in gaps), 1),
        "projected_captures_by_2027_06_30": int(projected),
        "projected_scored_windows_by_2027_06_30": int(projected * 90),
        "model_forecasts_per_day_measured": round(forecasts / f_days, 2),
        "projected_model_forecasts_by_2027_06_30": int(
            forecasts + (forecasts / f_days) * remaining
        ),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
