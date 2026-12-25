import hashlib
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
DATA = ROOT / "data/curated"
OUT = ROOT / "reports"
FIG = OUT / "figures"
for path in (RAW, DATA, OUT, FIG):
    path.mkdir(exist_ok=True, parents=True)


def config(name):
    return yaml.safe_load((ROOT / f"config/{name}.yaml").read_text(encoding="utf8"))


CFG = config("analysis")
FOLDS = config("folds")
SCENARIOS = config("scenarios")
LEVELS = FOLDS["nominal_g"]
LINES = ["Ler", "phyA", "phyB"]
LIGHTS = ["Blue", "Red", "Red then blue"]


def save(frame, path):
    pd.DataFrame(frame).to_csv(
        path, index=False, na_rep="NA", float_format="%.10g", lineterminator="\n"
    )


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)
