import numpy as np
import pandas as pd
import pytest
from bs4 import BeautifulSoup

from src.common import DATA, FIG, OUT
from src.fit import interpolate
from src.query import gravity, query


def test_worked_example(data):
    assert interpolate([0.3, 0.5], [1.51, 2.03], 0.38) == pytest.approx(1.718)
    d = data[data.trait == "root"]
    r = query(d, "B1", "Ler", "Red", 0.38)
    assert r["estimate_mm"] == pytest.approx(1.718)
    assert r["retained_pct"] == pytest.approx(100 * 1.718 / 1.63)
    assert r["inputs"] == "SG-2-3|SG-2-4"
    assert gravity(6, 2) == 1.5


@pytest.mark.parametrize(
    "g,line,light",
    [
        (1.5, "Ler", "Red"),
        (2, "phyA", "Blue"),
        (-0.1, "Ler", "Blue"),
        (0.166, "Col-0", "Red"),
        (0.38, "Ler", "Dark"),
    ],
)
def test_withheld(data, g, line, light):
    r = query(data[data.trait == "shoot"], "M1", line, light, g)
    assert r["evidence_status"] == "withheld" and r["reason"] and "estimate_mm" not in r
    with pytest.raises(ValueError):
        interpolate([0.1, 1], [3, 4], 1.5)


def test_invalid_control(data):
    d = data[data.trait == "root"].copy()
    d.loc[d.condition_id == "SG-2-6", "mean"] = 0
    assert "retained_pct" not in query(d, "B1", "Ler", "Red", 0.38)


def test_release():
    d = pd.read_csv(OUT / "predictions.csv")
    assert len(d) == 108
    assert len(d[d.evidence_status == "withheld"]) == 36
    assert d[d.target_g > 1].estimate_mm.isna().all()
    assert d[d.target_g > 1].reason.notna().all()
    onboard = d[d.scenario == "Onboard"]
    assert (
        onboard[["retained_pct", "retained_low", "retained_high"]].eq(100).all().all()
    )
    q = d[d.evidence_status == "interpolated"]
    assert np.allclose(q.retained_pct, 100 * q.estimate_mm / q.control_mm)
    pairs = pd.read_csv(OUT / "pairwise.csv")
    assert len(pairs[pairs.variant == "primary"]) == 36
    assert (
        pairs.closer.eq("unresolved")
        == ((pairs.difference_low_pp <= 0) & (pairs.difference_high_pp >= 0))
    ).all()


def test_context():
    r = pd.read_csv(DATA / "omics.csv")
    assert len(r) == 15 and r.missing_count.sum() == 0
    assert set(r.genes_measured) == {23, 32, 65}
    assert r.fraction_positive.between(0, 1).all()
    a = pd.read_csv(DATA / "orientation.csv")
    assert len(a) == 22 and a.p.isna().sum() == 1
    assert pd.read_csv(OUT / "responsiveness.csv").probability.between(0, 1).all()


def test_portable_report():
    html = BeautifulSoup((OUT / "index.html").read_bytes(), "html.parser")
    assert len(html.select(".destination")) == 18
    assert len(html.select("button")) == 9
    assert len(html.select("img")) == len(list(FIG.glob("*.png"))) == 7
    assert all(
        img["src"].startswith("data:image/png;base64,") for img in html.select("img")
    )


def test_portable_dashboard():
    import json

    html = BeautifulSoup((OUT / "dashboard.html").read_text(encoding="utf8"), "html.parser")
    data = json.loads(html.select_one("#payload").string)
    choices = pd.read_csv(OUT / "decisions.csv").set_index("trait")
    for trait in ("root", "shoot"):
        spec = data["models"][trait]
        assert len(spec["means"]) == 54
        assert spec["selected"] == choices.at[trait, "selected"]
        assert len(spec["settings"]) == 8
    assert not html.select("script[src], link[rel=stylesheet]")
    assert html.select_one("img")["src"].startswith("data:image/png;base64,")
    assert "reports/dashboard.html" in (OUT.parent / "README.md").read_text(encoding="utf8")
