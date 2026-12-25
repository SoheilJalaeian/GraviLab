"""Query a line and light schedule within the flight protocol."""

import argparse
import json

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from .common import OUT, require
from .evaluate import plan, scenarios
from .ingest import build


def gravity(mass, radius):
    """Relative gravity from mass and radius in Earth units."""
    require(
        np.isfinite([mass, radius]).all() and mass > 0 and radius > 0,
        "Expected positive finite inputs",
    )
    return mass / radius**2


def query(d, model, line, light, g):
    data = d.reset_index(drop=True)
    match, reason = plan(data, line, light, g)
    if not match:
        return {
            "trait": data.trait.iloc[0],
            "line": line,
            "light_schedule": light,
            "target_g": g if np.isfinite(g) else None,
            "evidence_status": "withheld",
            "reason": reason,
        }
    rows, _ = scenarios(
        data, model, "primary", targets={"Orbital" if g == 0 else "Requested": g}
    )
    result = next(r for r in rows if r["line"] == line and r["light_schedule"] == light)
    return json.loads(pd.Series(result).to_json())


def main():
    parser = argparse.ArgumentParser(
        description="ISS growth in mm during 48 h of directional light. Use 0 for orbital microgravity."
    )
    parser.add_argument("gravity", type=float)
    parser.add_argument("--line", default="Ler")
    parser.add_argument("--light", default="Red")
    parser.add_argument("--trait", choices=["root", "shoot"], default="root")
    a = parser.parse_args()
    d = build()
    choices = pd.read_csv(OUT / "decisions.csv").set_index("trait")
    with threadpool_limits(1):
        out = query(
            d[d.trait == a.trait],
            choices.loc[a.trait, "selected"],
            a.line,
            a.light,
            a.gravity,
        )
    print(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
