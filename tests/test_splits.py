import numpy as np
import pandas as pd
import pytest

from src.common import FOLDS, OUT
from src.evaluate import split
from src.fit import choose, draws, smoother


@pytest.mark.parametrize("g", FOLDS["held_out"])
def test_holdout(data, g):
    for _, d in data.groupby("trait"):
        d = d.reset_index(drop=True)
        train, test = split(d, g, "primary")
        assert g not in train.nominal_g.values
        assert len(test) == 9 and test.nominal_g.eq(g).all()
        assert not set(test.condition_id) & set(train.condition_id)
        assert set(test.control_id) <= set(train.condition_id)
        for m in ("B0", "B1", "M1", "M2"):
            op = smoother(train, test, m)
            assert np.allclose(op.sum(axis=1), 1)
            np.testing.assert_allclose(
                op,
                smoother(
                    train, test.assign(mean=900, error_value=22, control_id="bad"), m
                ),
            )


def test_no_micro(data):
    train, test = split(data[data.trait == "root"], 0.1, "no_micro")
    assert test.empty and train.nominal_g.min() == 0.3


def test_decision_rule():
    table = pd.DataFrame(
        {"B0": [1] * 4, "B1": [1] * 4, "M1": [0.1, 0.1, 1.1, 1.1], "M2": [1] * 4}
    )
    assert choose(table) == ("B0", "B0")
    table.loc[2, "M1"] = 0.9
    assert choose(table) == ("B0", "M1")


def test_metrics():
    e = pd.read_csv(OUT / "residuals.csv")
    primary = e[e.variant == "primary"]
    assert len(primary) == 2 * 4 * 36
    for (trait, model), s in primary.groupby(["trait", "model"]):
        d = pd.read_csv(OUT / "decisions.csv").set_index("trait")
        assert np.mean(abs(s.predicted_mm - s.observed_mm)) == pytest.approx(
            d.at[trait, model]
        )
        assert all(
            s.covered == ((s.low_mm <= s.observed_mm) & (s.high_mm >= s.observed_mm))
        )


def test_seed(data):
    d = data[data.trait == "root"]
    assert np.array_equal(draws(d), draws(d))
    assert not np.array_equal(draws(d), draws(d, 0.5))
