"""Interpretation only. No function here supplies model features."""

import numpy as np
import pandas as pd
from scipy.stats import t

from .common import CFG, DATA, OUT, RAW, require, save


def molecular():
    effects = pd.read_csv(RAW / "effects.csv").set_index("TAIR")
    genes = pd.read_csv(RAW / "sets.csv")
    samples = pd.read_csv(RAW / "samples251.csv")
    groups = samples.groupby("Factor Value[Altered Gravity]")["Sample Name"].agg(
        "|".join
    )
    control = "1G by centrifugation"
    results = []
    links = []
    for column in effects:
        label = column.split(" & ")[1].split(")")[0]
        g = 0 if label == "uG" else float(label.split("G")[0])
        contrast = "251-" + label.split()[0] + "-vs-1G"
        links.append(
            {
                "contrast_id": contrast,
                "sample_ids": groups[label],
                "reference_ids": groups[control],
                "exact_growth_condition_id": None,
                "candidate_series": "SG-1-1 to SG-1-6",
                "source_id": "OSD251",
                "evidence": "Shared flights, Ler blue, 96 + 48 h. RNA pools use different gravity bins. No cassette join.",
            }
        )
        for go, name in CFG["gene_sets"].items():
            ids = genes.loc[genes.go == go, "TAIR"]
            x = effects[column].reindex(ids)
            measured = x.dropna()
            require(len(measured) > 0, "No measured genes")
            results.append(
                {
                    "contrast_id": contrast,
                    "gravity_label": label,
                    "g_plot": g,
                    "matched_control": "onboard 1G (paper ~0.99 g)",
                    "tissue": "whole seedlings",
                    "gene_set": name,
                    "go": go,
                    "annotation_version": "OSD-251 v13 GOSLIM_IDS direct tags",
                    "genes_listed": len(ids),
                    "genes_measured": len(measured),
                    "missing_count": x.isna().sum(),
                    "missing_genes": "|".join(x[x.isna()].index),
                    "score": measured.median(),
                    "fraction_positive": measured.gt(0).mean(),
                    "unit": "log2 fold change",
                    "exposure_h": 48,
                    "source_id": "DE251",
                    "locator": column,
                    "match_quality": "partial",
                }
            )
    save(links, DATA / "contrast_map.csv")
    df = pd.DataFrame(results).sort_values(["gene_set", "g_plot"])
    save(df, DATA / "omics.csv")
    return df


def context():
    for i, n in [(251, 20), (314, 17), (480, 408)]:
        s = pd.read_csv(RAW / f"samples{i}.csv")
        require(len(s) == n and s["Sample Name"].is_unique, "ISA sample count")
        cols = [c for c in s if c.startswith("Factor Value") or "Run Number" in c]
        counts = s.groupby(cols).size().reset_index(name="samples")
        counts["source_id"] = f"OSD{i}"
        save(counts, DATA / f"groups{i}.csv")
    df = pd.read_csv(RAW / "welch.csv")
    df["source_id"] = "S1"
    df["locator"] = "Supplementary Table 1"
    df["line"] = df.line.replace({"pgm": "pgm-1", "col-0": "Col-0"})
    df["endpoint"] = (
        "final angle in degrees vs own onboard 1 g after dark gravity treatment"
    )
    df["qc"] = np.where(df.p.isna(), "camera failure, one visible", "as reported")
    df["p_recomputed"] = 2 * t.sf(abs(df.t), df.df)
    require(
        np.allclose(df.p, df.p_recomputed, rtol=0.003, equal_nan=True),
        "Check Welch transcription",
    )
    save(df, DATA / "orientation.csv")
    pixel = pd.read_csv(RAW / "angle_pixels.csv")
    pixel["probability"] = (pixel.y0_px - pixel.y_px) / (pixel.y0_px - pixel.y1_px)
    pixel["reading_tolerance"] = 4 / (pixel.y0_px - pixel.y1_px)
    pixel["source_id"] = "Fig2"
    pixel["locator"] = "Figure 2a, PDF page 5 at 216 dpi"
    pixel["statistic"] = "digitized published logistic curve, response toward gravity"
    pixel["window"] = "84-120 h scoring window"
    save(pixel, OUT / "responsiveness.csv")
    ground = pd.read_csv(RAW / "ground.csv")
    ground["status"] = "Different endpoint. No verified numeric bar heights."
    save(ground, OUT / "ground.csv")
    return molecular(), pixel
