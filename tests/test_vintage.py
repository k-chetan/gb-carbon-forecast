import csv
import gzip
import json

from gbcarbon import vintage

ROWS = [
    ("2026-11-21T09:30Z", "2026-11-21T10:00Z", 226),
    ("2026-11-21T10:00Z", "2026-11-21T10:30Z", 230),
    ("2026-11-21T10:30Z", "2026-11-21T11:00Z", None),
]

REGIONAL = [
    {
        "from": "2026-11-21T09:30Z",
        "to": "2026-11-21T10:00Z",
        "regions": [
            {
                "regionid": 1,
                "dnoregion": "Scottish Hydro Electric Power Distribution",
                "shortname": "North Scotland",
                "intensity": {"forecast": 21, "index": "very low"},
                "generationmix": [{"fuel": "wind", "perc": 92.1}],
            }
        ],
    }
]


def read_csv(path):
    with open(path, newline="") as handle:
        return list(csv.reader(handle))


def test_write_capture_appends_single_header(tmp_path):
    first = vintage.write_capture(tmp_path, "2026-11-21T09:17Z", ROWS)
    second = vintage.write_capture(tmp_path, "2026-11-21T10:17Z", ROWS)
    assert first == second  # same capture date, same daily file
    content = read_csv(first)
    assert content[0] == vintage.CSV_HEADER
    assert len(content) == 1 + 2 * len(ROWS)
    assert content[3][3] == ""  # missing forecast stored as empty string


def test_new_day_gets_new_file(tmp_path):
    a = vintage.write_capture(tmp_path, "2026-11-21T23:17Z", ROWS)
    b = vintage.write_capture(tmp_path, "2026-11-22T00:17Z", ROWS)
    assert a != b


def test_manifest_counts_and_gap_detection(tmp_path):
    vintage.update_manifest(tmp_path, "2026-11-21T09:17Z", 96)
    manifest = vintage.update_manifest(tmp_path, "2026-11-21T10:17Z", 96)
    assert manifest["total_captures"] == 2
    assert manifest["gaps"] == []  # one-hour cadence is not a gap

    manifest = vintage.update_manifest(tmp_path, "2026-11-21T14:17Z", 96)
    assert len(manifest["gaps"]) == 1
    gap = manifest["gaps"][0]
    assert gap["after"] == "2026-11-21T10:17Z"
    assert gap["hours"] == 4.0

    on_disk = json.loads((tmp_path / "manifest.json").read_text())
    assert on_disk["total_captures"] == 3


def test_regional_capture_roundtrip(tmp_path):
    path = vintage.write_regional_capture(tmp_path, "2026-11-21T09:17Z", REGIONAL)
    assert path.name == "2026-11-21T0917Z.json.gz"
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        stored = json.load(handle)
    assert stored["capture_utc"] == "2026-11-21T09:17Z"
    assert stored["data"] == REGIONAL


def test_main_captures_regional_alongside_national(tmp_path, monkeypatch):
    monkeypatch.setattr(vintage.neso, "utc_now_minute", lambda: "2026-11-21T09:17Z")
    monkeypatch.setattr(vintage.neso, "fw48h", lambda stamp: ["raw"])
    monkeypatch.setattr(vintage.neso, "parse_windows", lambda data: ROWS)
    monkeypatch.setattr(vintage.neso, "regional_fw48h", lambda stamp: REGIONAL)
    assert vintage.main(["--out", str(tmp_path)]) == 0
    assert (tmp_path / "regional" / "daily" / "2026-11-21T0917Z.json.gz").exists()
    manifest = json.loads((tmp_path / "regional" / "manifest.json").read_text())
    assert manifest["total_captures"] == 1


def test_main_survives_regional_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(vintage.neso, "utc_now_minute", lambda: "2026-11-21T09:17Z")
    monkeypatch.setattr(vintage.neso, "fw48h", lambda stamp: ["raw"])
    monkeypatch.setattr(vintage.neso, "parse_windows", lambda data: ROWS)

    def boom(stamp):
        raise RuntimeError("regional endpoint down")

    monkeypatch.setattr(vintage.neso, "regional_fw48h", boom)
    assert vintage.main(["--out", str(tmp_path)]) == 0
    assert (tmp_path / "manifest.json").exists()
    assert not (tmp_path / "regional").exists()
