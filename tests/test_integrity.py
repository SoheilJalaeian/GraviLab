import csv

from src.common import OUT, ROOT, digest


def test_report_checksums():
    with (OUT / "checksums.csv").open(encoding="utf8", newline="") as stream:
        files = list(csv.DictReader(stream))
    assert {"reports/dashboard.html", "reports/index.html", "reports/predictions.csv"} <= {
        row["file"] for row in files
    }
    for row in files:
        assert digest(ROOT / row["file"]) == row["sha256"], row["file"]
