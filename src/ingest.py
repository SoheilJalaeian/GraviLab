import re

import numpy as np
import pandas as pd

from .common import DATA, LEVELS, LIGHTS, LINES, OUT, RAW, require, save
from .validate import sources, validate


def build():
    ids = sources()
    raw = pd.read_csv(RAW / "growth_cells.csv")
    check = pd.read_csv(RAW / "author_check.csv")
    pd.testing.assert_frame_equal(raw[check.columns], check)
    conditions = []
    traits = []
    for r in raw.itertuples():
        trait = ["root", "shoot"][r.table - 1]
        line = LINES[(r.row - 1) // 3]
        light = LIGHTS[(r.row - 1) % 3]
        g = LEVELS[r.column - 1]
        key = f"SG-{r.row}-{r.column}"
        label = f"{g:g} g" if g else "µg"
        if trait == "root":
            conditions.append(
                {
                    "condition_id": key,
                    "experiment_id": "SG1+SG2",
                    "mission": "ISS 35-36 / 41",
                    "run": "not resolved per cell",
                    "platform": "ISS EMCS",
                    "species": "Arabidopsis thaliana",
                    "line": line,
                    "tissue": "seedling",
                    "stage": "96-144 h",
                    "light_schedule": light,
                    "exposure_h": 48,
                    "gravity_label": label,
                    "nominal_g": g,
                    "actual_g": np.nan,
                    "gravity_mode": "onboard centrifuge"
                    if g
                    else "orbital microgravity",
                    "control_id": f"SG-{r.row}-6",
                }
            )
        flags = []
        n = (
            int(r.count_token)
            if re.fullmatch(r"n = [1-9][0-9]*", r.printed_count)
            else None
        )
        if n is None:
            flags.append("unclear count")
        se = r.se
        if se > r.mean:
            # For nonnegative independent observations the usual SE cannot exceed the mean.
            flags.append("suspect SE")
            se = np.nan
        traits.append(
            {
                "condition_id": key,
                "trait": trait,
                "statistic": "mean",
                "mean": r.mean,
                "unit": "mm",
                "error_type": "SE",
                "error_value": se,
                "printed_se": r.se,
                "printed_count": r.printed_count,
                "n": n,
                "replicate_unit": "seedling count, clustering unknown",
                "source_id": "T" + str(r.table),
                "locator": f"Table {r.table} row {r.row} {line} {light} column {r.column} {g:g} g",
                "qc_flag": " / ".join(flags) or "ok",
            }
        )
    c = pd.DataFrame(conditions)
    t = pd.DataFrame(traits)
    d = t.merge(c, validate="many_to_one")
    validate(d, ids)
    save(c, DATA / "conditions.csv")
    save(t, DATA / "traits.csv")
    save(
        d.pivot(
            index=["trait", "light_schedule", "line"],
            columns="nominal_g",
            values="qc_flag",
        ).reset_index(),
        OUT / "coverage.csv",
    )
    require(
        {"OSD251", "OSD314", "OSD480", "LDC", "S1", "Fig2", "DE251"} <= ids,
        "context provenance",
    )
    return d
