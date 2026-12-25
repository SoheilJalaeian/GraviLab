import numpy as np
import pandas as pd

from .common import LEVELS, LIGHTS, LINES, RAW, ROOT, digest, require


def sources():
    registry = pd.read_csv(ROOT / "data/sources.csv")
    require(registry.source_id.is_unique, "Duplicate source")
    for r in registry.itertuples():
        path = RAW / r.file_name
        if r.kind == "compact" or (r.kind == "archive" and path.exists()):
            require(
                path.is_file() and digest(path) == r.checksum,
                "Input changed: " + r.file_name,
            )
    return set(registry.source_id)


def validate(d, ids):
    require(
        len(d) == 108
        and d.groupby("trait").size().to_dict() == {"root": 54, "shoot": 54},
        "Incomplete grid",
    )
    require(
        d.condition_id.nunique() == 54
        and not d.duplicated(["condition_id", "trait"]).any(),
        "Duplicate key",
    )
    require(set(d.source_id) <= ids and d.locator.notna().all(), "Missing source")
    require(
        d.unit.eq("mm").all() and d.exposure_h.eq(48).all(), "Inconsistent endpoint"
    )
    require(
        d.nominal_g.ge(0).all() and d.gravity_label.eq("µg").equals(d.nominal_g.eq(0)),
        "Gravity code",
    )
    require(
        set(d.line) == set(LINES) and set(d.light_schedule) == set(LIGHTS),
        "Unknown group",
    )
    for _, g in d.groupby(["trait", "line", "light_schedule"]):
        require(sorted(g.nominal_g) == LEVELS, "Levels")
    require(np.isfinite(d["mean"]).all() and d["mean"].gt(0).all(), "Invalid growth")
    require((d.error_value.gt(0) | d.qc_flag.str.contains("SE")).all(), "SE reason")
    require((d.n.gt(0) | d.qc_flag.str.contains("count")).all(), "Count reason")
    c = (
        d.set_index(["condition_id", "trait"])
        .reindex(pd.MultiIndex.from_frame(d[["control_id", "trait"]]))
        .reset_index(drop=True)
    )
    require(c.nominal_g.eq(1).all(), "Unresolved onboard control")
    for k in [
        "species",
        "experiment_id",
        "line",
        "platform",
        "light_schedule",
        "exposure_h",
        "stage",
        "run",
        "unit",
    ]:
        require(c[k].tolist() == d[k].tolist(), "Control mismatch: " + k)


def safe_control(mean, error):
    return (
        np.isfinite(mean) and np.isfinite(error) and error > 0 and mean > 1.96 * error
    )
