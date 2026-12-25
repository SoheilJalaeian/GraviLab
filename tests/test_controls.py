import numpy as np
import pandas as pd
import pytest

from src.common import RAW
from src.evaluate import plan
from src.validate import safe_control, sources, validate


def test_coverage(data):
    assert data.condition_id.nunique() == 54 and len(data) == 108
    assert data.error_value.isna().sum() == 3
    assert data.n.isna().sum() == 6
    assert (data.printed_se > 10).sum() == 3
    assert data.actual_g.isna().all()
    assert len(data[data.gravity_label == "µg"]) == 18
    raw = pd.read_csv(RAW / "growth_cells.csv")
    assert raw["mean"].tolist() == data["mean"].tolist()


@pytest.mark.parametrize(
    "field,value",
    [
        ("control_id", "SG-2-6"),
        ("nominal_g", -1),
        ("source_id", "bogus"),
        ("unit", "cm"),
        ("condition_id", "SG-1-2"),
        ("run", "other"),
    ],
)
def test_bad_metadata(data, field, value):
    d = data.copy()
    d.loc[0, field] = value
    with pytest.raises(ValueError):
        validate(d, sources())


@pytest.mark.parametrize(
    "m,e", [(0, 0.1), (-1, 0.1), (0.1, 0.2), (np.nan, 0.1), (1, np.nan)]
)
def test_reference_suppression(m, e):
    assert not safe_control(m, e)


def test_missing_reference(data):
    assert plan(data[data.nominal_g < 1], "Ler", "Blue", 0.38)[0] is None
