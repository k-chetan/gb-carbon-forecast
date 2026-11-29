"""View helpers: the cleanest-window chip may only name upcoming windows."""

import pandas as pd

from views.forecast import cleanest_window

NOW = pd.Timestamp("2026-11-29 04:00", tz="UTC")


def _frame(start: str, values: list[float]) -> pd.DataFrame:
    times = pd.date_range(start, periods=len(values), freq="30min", tz="UTC")
    return pd.DataFrame({"window_start": times, "p50": values})


def test_past_windows_never_win():
    # a half-elapsed forecast whose cleanest block lies in the past
    values = [10.0] * 12 + [100.0] * 36  # past dirt-cheap, future flat at 100
    df = _frame("2026-11-28 22:00", values)
    label = cleanest_window(df, "p50", now=NOW)
    assert label != "—"
    assert "≈100" in label  # picked from the future plateau, not the past 10s


def test_future_minimum_is_found():
    values = [100.0] * 20 + [50.0] * 6 + [100.0] * 22
    df = _frame("2026-11-29 04:00", values)
    label = cleanest_window(df, "p50", now=NOW)
    assert "≈50" in label


def test_too_little_future_returns_dash():
    df = _frame("2026-11-28 20:00", [80.0] * 18)  # ends 05:00, only 2 future windows
    assert cleanest_window(df, "p50", now=NOW) == "—"
