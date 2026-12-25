"""Compile the offline simulator from the same training frames as the report."""

import base64
import itertools
import json
from pathlib import Path

import pandas as pd

from .common import CFG, LIGHTS, LINES, OUT, SCENARIOS
from .evaluate import scenario_training, variants
from .fit import draws, smoother
from .validate import safe_control

SRC = Path(__file__).parent


def encoded(data):
    return base64.b64encode(data).decode("ascii")


def trait_payload(frame, selected):
    d = frame.reset_index(drop=True)
    # Both ridge designs are quadratic in g at fixed line and light.
    # Three evaluations determine each observation's weight at any query.
    queries = pd.DataFrame(
        itertools.product(LINES, LIGHTS, [0.0, 0.5, 1.0]),
        columns=["line", "light_schedule", "nominal_g"],
    )
    designs = {}
    samples = {}
    settings = {}
    for key, params in variants().items():
        design = "primary" if key in ("correlated", "double_SE") else key
        noise = key if "rho" in params or "scale" in params else "primary"
        settings[key] = [design, noise]
        if noise not in samples:
            sims = draws(d, params.get("rho", 0), params.get("scale", 1))
            samples[noise] = encoded(sims.astype("<f8").tobytes())
        if design in designs:
            continue
        train = scenario_training(d, key, params.get("shift", 0))
        spec = {
            "indices": train.index.tolist(),
            "g": train.nominal_g.tolist(),
        }
        for model in ("M1", "M2"):
            weights = smoother(train, queries, model, design == "weighted")
            spec[model] = weights.reshape(-1, 3, len(train)).tolist()
        designs[design] = spec
    return {
        "selected": selected,
        "means": d["mean"].tolist(),
        "groups": [LINES.index(r.line) * len(LIGHTS) + LIGHTS.index(r.light_schedule)
                   for r in d.itertuples()],
        "ids": d.condition_id.tolist(),
        "assumed": d.error_value.isna().tolist(),
        "safe": [bool(safe_control(r.mean, r.error_value)) for r in d.itertuples()],
        "designs": designs,
        "settings": settings,
        "samples": samples,
    }


def dashboard(data, choices, metrics):
    models = {
        r.trait: trait_payload(data[data.trait == r.trait], r.selected)
        for r in choices.itertuples()
    }
    payload = {
        "lines": LINES,
        "lights": LIGHTS,
        "scenarios": SCENARIOS,
        "config": CFG,
        "models": models,
        "metrics": json.loads(metrics.to_json(orient="records")),
    }
    html = (SRC / "dashboard.html").read_text(encoding="utf8")
    for name in ("dashboard.js", "dashboard.css"):
        html = html.replace("@@" + name + "@@", (SRC / name).read_text(encoding="utf8"))
    for name in ("seedling", "planets"):
        html = html.replace("@@" + name + "@@", encoded((SRC / (name + ".png")).read_bytes()))
    html = html.replace("@@data@@", json.dumps(payload, allow_nan=False, separators=(",", ":")))
    (OUT / "dashboard.html").write_text(html, encoding="utf8")
