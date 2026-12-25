"""Linear smoothers. Each row maps training means to a single query."""

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .common import CFG

MODELS = ("B0", "B1", "M1", "M2")


def interpolate(x, y, g):
    x = np.asarray(x)
    if len(x) < 2 or np.any(np.diff(x) <= 0) or not x[0] <= g <= x[-1]:
        raise ValueError("No bracketing observations")
    return np.interp(g, x, y)


def bracket(group, g):
    if not np.isfinite(g) or g < 0:
        return None
    left = group[group.nominal_g <= g]
    right = group[group.nominal_g >= g]
    if left.empty or right.empty:
        return None
    return left.nominal_g.idxmax(), right.nominal_g.idxmin()


def group_for(d, line, light):
    return d[(d.line == line) & (d.light_schedule == light)]


def smoother(train, queries, model, weighted=False):
    # Arrays are positional. Reset so no outside index can address a response.
    train = train.reset_index(drop=True)
    eye = np.eye(len(train))
    if model in ("B0", "B1"):
        rows = []
        for q in queries.itertuples():
            group = group_for(train, q.line, q.light_schedule)
            pair = bracket(group, q.nominal_g)
            if pair is None:
                raise ValueError("Unsupported query")
            if model == "B0":
                rows.append(eye[group[group.nominal_g == 1].index.item()])
            else:
                a, b = pair
                x = train.nominal_g
                f = 0 if a == b else (q.nominal_g - x[a]) / (x[b] - x[a])
                rows.append((1 - f) * eye[a] + f * eye[b])
        return np.array(rows)
    if model not in ("M1", "M2"):
        raise ValueError(model)
    categories = ["line", "light_schedule"]
    encoder = OneHotEncoder(sparse_output=False).fit(train[categories])

    def features(frame):
        x = frame.nominal_g.to_numpy()[:, None]
        z = encoder.transform(frame[categories])
        return np.hstack([x, x * x, z] + ([x * z] if model == "M2" else []))

    scale = StandardScaler()
    X = scale.fit_transform(features(train))
    weights = np.ones(len(train))
    if weighted:
        se = train.error_value.to_numpy()
        if not np.isfinite(se).all():
            raise ValueError("Weighting needs verified SE")
        weights = 1 / se**2
        weights = np.minimum(weights, CFG["weight_cap"] * np.median(weights))
        weights /= weights.mean()
    # Ridge with fixed design and alpha is linear in y. Fitting all unit vectors
    # once yields exactly the same predictions as fitting every draw separately.
    reg = Ridge(alpha=CFG["alpha"], solver="svd").fit(X, eye, sample_weight=weights)
    return reg.predict(scale.transform(features(queries)))


def draws(d, rho=0, scale=1):
    rng = np.random.default_rng(CFG["seed"] + int(d.trait.iloc[0] == "shoot"))
    n = CFG["draws"]
    se = d.error_value.fillna(d.error_value.median() * scale).to_numpy()
    codes, _ = pd.factorize(d.control_id)
    common = rng.normal(size=(max(codes) + 1, n))
    noise = rng.normal(size=(len(d), n))
    return d["mean"].to_numpy()[:, None] + se[:, None] * (
        np.sqrt(rho) * common[codes] + np.sqrt(1 - rho) * noise
    )


def bounds(values):
    return np.quantile(values, [0.025, 0.975], axis=-1)


def choose(mae):
    avg = mae.mean()
    best = "B1" if avg.B1 < avg.B0 else "B0"
    eligible = [
        m
        for m in ["M1", "M2"]
        if avg[m] < avg[best] and (mae[m] < mae[best]).sum() >= 3
    ]
    return best, min(eligible, key=avg.get) if eligible else best
