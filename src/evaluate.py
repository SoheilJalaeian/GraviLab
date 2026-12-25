import itertools

import numpy as np
import pandas as pd

from .common import CFG, FOLDS, LIGHTS, LINES, OUT, SCENARIOS, require, save
from .fit import MODELS, bounds, bracket, choose, draws, group_for, smoother
from .validate import safe_control


def split(d, g, variant):
    train = d[d.nominal_g != g]
    test = d[d.nominal_g == g]
    if variant == "no_micro":
        train = train[train.nominal_g > 0]
    if variant in ("verified", "weighted"):
        train = train[train.error_value.notna()]
        test = test[test.error_value.notna()]
    valid = [
        q.Index
        for q in test.itertuples()
        if bracket(group_for(train, q.line, q.light_schedule), g)
    ]
    return train, test.loc[valid]


def score(d, variant):
    trait = d.trait.iloc[0]
    errors = []
    metrics = []
    for g in FOLDS["held_out"]:
        train, test = split(d, g, variant)
        sims = draws(train)
        require(
            g not in train.nominal_g.values and len(train[train.nominal_g == 1]) == 9,
            "Invalid split",
        )
        for model in MODELS:
            stats = {
                "trait": trait,
                "variant": variant,
                "model": model,
                "held_out_g": g,
                "n": len(test),
                "unsupported": 9 - len(test),
            }
            if len(test):
                H = smoother(train, test, model, variant == "weighted")
                pred = H @ train["mean"].to_numpy()
                lo, hi = bounds(H @ sims)
                actual = test["mean"].to_numpy()
                err = pred - actual
                control = (
                    d.set_index("condition_id").loc[test.control_id, "mean"].to_numpy()
                )
                within = (lo <= actual) & (hi >= actual)
                stats.update(
                    mae_mm=np.abs(err).mean(),
                    bias_mm=err.mean(),
                    largest_mm=np.abs(err).max(),
                    retention_mae_pp=np.mean(100 * abs(err) / control),
                    coverage=within.mean(),
                )
                for i, r in enumerate(test.itertuples()):
                    errors.append(
                        {
                            "trait": trait,
                            "variant": variant,
                            "model": model,
                            "held_out_g": g,
                            "condition_id": r.condition_id,
                            "line": r.line,
                            "light_schedule": r.light_schedule,
                            "observed_mm": r.mean,
                            "predicted_mm": pred[i],
                            "residual_mm": err[i],
                            "low_mm": lo[i],
                            "high_mm": hi[i],
                            "covered": within[i],
                            "control_id": r.control_id,
                        }
                    )
            metrics.append(stats)
    return metrics, errors


def plan(d, line, light, g):
    group = group_for(d, line, light)
    if group.empty:
        return None, "Unobserved line or light schedule"
    ref = group[group.nominal_g == 1]
    if len(ref) != 1:
        return None, "Missing matched onboard 1 g"
    if not np.isfinite(g) or g < 0:
        return None, "Invalid gravity"
    if g > group.nominal_g.max() or g < group.nominal_g.min():
        return (
            None,
            "Outside flight support. Closest endpoint is onboard 1 g. See separate ground study."
            if g > 1
            else "Below matching range",
        )
    pair = bracket(group, g)
    if pair is None:
        return None, "No bracketing data"
    return (*pair, ref.index[0]), ""


def variants():
    return {
        "primary": {},
        "correlated": {"rho": CFG["correlations"][1]},
        "double_SE": {"scale": 2},
        "verified": {},
        "weighted": {},
        "no_micro": {},
        "g_minus5": {"shift": -0.05},
        "g_plus5": {"shift": 0.05},
    }


def scenario_training(d, variant, shift=0):
    train = d.copy()
    if variant in ("verified", "weighted"):
        train = train[train.error_value.notna()]
    if variant == "no_micro":
        train = train[train.nominal_g > 0]
    if shift:
        train.loc[train.nominal_g.between(0, 1, inclusive="neither"), "nominal_g"] *= (
            1 + shift
        )
    return train


def scenarios(d, model, variant, rho=0, scale=1, shift=0, targets=None):
    trait = d.trait.iloc[0]
    train = scenario_training(d, variant, shift)
    sims = draws(d, rho, scale)
    rows = []
    comparisons = []
    for name, g in (targets or SCENARIOS).items():
        for light in LIGHTS:
            dev = {}
            for line in LINES:
                plan_data, reason = plan(train, line, light, g)
                group = group_for(train, line, light)
                row = {
                    "scenario": name,
                    "target_g": g if name != "Orbital" else np.nan,
                    "gravity_label": "µg" if name == "Orbital" else f"{g:g} g",
                    "trait": trait,
                    "line": line,
                    "light_schedule": light,
                    "exposure_h": 48,
                    "platform": "ISS EMCS",
                    "control_id": group.control_id.iloc[0],
                    "model_version": CFG["model_version"],
                    "model": model,
                    "variant": variant,
                    "source_ids": d.source_id.iloc[0],
                    "support_range": f"{group.nominal_g.min():g}–1 nominal g",
                    "reason": reason,
                    "evidence_status": "withheld",
                    "interval_type": "none",
                }
                rows.append(row)
                if not plan_data:
                    continue
                a, b, c = plan_data
                ref = d.loc[c]
                if a == b:
                    y = d.at[a, "mean"]
                    samples = sims[a]
                    row.update(
                        evidence_status="measured",
                        model="observation",
                        inputs=d.at[a, "condition_id"],
                    )
                    suspect = pd.isna(d.at[a, "error_value"])
                else:
                    q = pd.DataFrame(
                        [{"line": line, "light_schedule": light, "nominal_g": g}]
                    )
                    weights = smoother(train, q, model, variant == "weighted")[0]
                    y = weights @ train["mean"].to_numpy()
                    samples = weights @ sims[train.index]
                    included = train[abs(weights) > 1e-12]
                    suspect = included.error_value.isna().any()
                    row.update(
                        evidence_status="baseline" if model == "B0" else "interpolated",
                        inputs="|".join(included.condition_id),
                        bracket_g=f"{train.at[a, 'nominal_g']:g}–{train.at[b, 'nominal_g']:g}",
                    )
                low, high = bounds(samples)
                row.update(
                    estimate_mm=y,
                    control_mm=ref["mean"],
                    change_mm=y - ref["mean"],
                    lower=low,
                    upper=high,
                    interval_type="95% sensitivity"
                    + (" / assumed SE" if suspect else ""),
                    assumed_se=bool(suspect),
                )
                if not safe_control(ref["mean"], ref.error_value):
                    row.update(
                        reason="Reference indistinguishable from zero. Ratio suppressed."
                    )
                    continue
                ratio = 100 * (y / ref["mean"])
                pct = 100 * (samples / sims[c])
                left, right = bounds(pct)
                row.update(
                    retained_pct=ratio,
                    retained_low=left,
                    retained_high=right,
                    deviation_pp=abs(ratio - 100),
                )
                dev[line] = abs(pct - 100)
            if name not in ["Moon", "Mars"]:
                continue
            for l, r in itertools.combinations(dev, 2):
                diff = dev[l] - dev[r]
                lo, hi = bounds(diff)
                comparisons.append(
                    {
                        "trait": trait,
                        "scenario": name,
                        "light_schedule": light,
                        "variant": variant,
                        "left": l,
                        "right": r,
                        "difference_low_pp": lo,
                        "difference_high_pp": hi,
                        "median_pp": np.median(diff),
                        "closer": l if hi < 0 else r if lo > 0 else "unresolved",
                    }
                )
    return rows, comparisons


def run(d):
    metrics = []
    errors = []
    preds = []
    pairs = []
    decisions = []
    for trait, data in d.groupby("trait"):
        data = data.reset_index(drop=True)
        for variant in ["primary", "no_micro", "verified", "weighted"]:
            m, e = score(data, variant)
            metrics.extend(m)
            errors.extend(e)
            if variant == "primary":
                folds = pd.DataFrame(m).pivot(
                    index="held_out_g", columns="model", values="mae_mm"
                )
                baseline, selected = choose(folds)
                decisions.append(
                    dict(
                        trait=trait,
                        baseline=baseline,
                        selected=selected,
                        **folds.mean().to_dict(),
                    )
                )
        for name, kwargs in variants().items():
            p, c = scenarios(data, selected, name, **kwargs)
            preds.extend(p)
            pairs.extend(c)
    m = pd.DataFrame(metrics)
    e = pd.DataFrame(errors)
    allpred = pd.DataFrame(preds)
    comparisons = pd.DataFrame(pairs)
    out = allpred[allpred.variant == "primary"].copy()
    require(
        len(out) == 108 and out[out.target_g > 1].estimate_mm.isna().all(),
        "Scenario count or extrapolation",
    )
    require(out[out.scenario == "Onboard"].retained_pct.eq(100).all(), "Reference")
    agg = (
        m.groupby(["trait", "variant", "model"])
        .agg(
            folds=("mae_mm", "count"),
            n=("n", "sum"),
            unsupported=("unsupported", "sum"),
            mae_mm=("mae_mm", "mean"),
            bias_mm=("bias_mm", "mean"),
            largest_mm=("largest_mm", "max"),
            retention_mae_pp=("retention_mae_pp", "mean"),
            coverage=("coverage", "mean"),
        )
        .reset_index()
    )
    decisions = pd.DataFrame(decisions)
    for table, file in [
        (out, "predictions"),
        (allpred, "sensitivity"),
        (comparisons, "pairwise"),
        (m, "metrics"),
        (e, "residuals"),
        (agg, "summary"),
        (decisions, "decisions"),
    ]:
        save(table, OUT / (file + ".csv"))
    return out, decisions, m, e, comparisons
