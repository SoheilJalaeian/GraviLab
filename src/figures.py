import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".mpl"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from .common import FIG, LIGHTS, LINES, SCENARIOS
from .fit import smoother

INK = "#172f3d"
TEAL = "#007767"
ORANGE = "#b44824"
GOLD = "#ad7514"
BLUE = "#3456a4"
COLORS = [TEAL, BLUE, ORANGE]
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#d4dee1",
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 11,
        "legend.frameon": False,
        "axes.axisbelow": True,
    }
)


def finish(fig, name):
    fig.savefig(FIG / (name + ".png"), dpi=150, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def grid(ax):
    ax.grid(axis="y", color="#e5ebee")
    ax.tick_params(length=0, pad=6)


def curves(d, p, decisions):
    for num, light in enumerate(LIGHTS):
        fig, axes = plt.subplots(2, 3, figsize=(11, 5.8), sharex=True, sharey=True)
        fig.subplots_adjust(wspace=0.12, hspace=0.38, bottom=0.2, top=0.87)
        for i, trait in enumerate(["root", "shoot"]):
            train = d[d.trait == trait]
            choice = decisions.set_index("trait").loc[trait]
            for j, line in enumerate(LINES):
                ax = axes[i, j]
                grid(ax)
                group = train[(train.line == line) & (train.light_schedule == light)]
                ax.set_title(f"{line}  /  {trait}", size=12)
                ax.set(
                    ylim=(0, 3.45),
                    xlim=(-0.035, 1.04),
                    xticks=[0, 0.3, 0.5, 0.8, 1],
                    xticklabels=["µg", "0.3", "0.5", "0.8", "1 g"],
                )
                if not j:
                    ax.set_ylabel("Growth (mm)")
                ax.axhline(group["mean"].iloc[-1], lw=1, ls=":", color="#889ca3")
                if choice.selected != choice.baseline:
                    ax.plot(
                        group.nominal_g, group["mean"], ls="--", color="#92a5ae", lw=1
                    )
                if choice.selected == "B1":
                    ax.plot(group.nominal_g, group["mean"], color=TEAL, lw=1.6)
                else:
                    q = pd.DataFrame(
                        {
                            "nominal_g": np.linspace(0, 1, 101),
                            "line": line,
                            "light_schedule": light,
                        }
                    )
                    ax.plot(
                        q.nominal_g,
                        smoother(train, q, choice.selected) @ train["mean"],
                        color=TEAL,
                        lw=1.6,
                    )
                ax.errorbar(
                    group.nominal_g,
                    group["mean"],
                    yerr=group.error_value,
                    fmt="o",
                    color=INK,
                    ms=4,
                    capsize=2,
                    lw=1,
                )
                for name, col, symbol in [("Moon", BLUE, "D"), ("Mars", ORANGE, "^")]:
                    ax.axvline(SCENARIOS[name], lw=1, alpha=0.35, color=col)
                    dot = p[
                        (p.trait == trait)
                        & (p.line == line)
                        & (p.light_schedule == light)
                        & (p.scenario == name)
                    ].iloc[0]
                    ax.scatter(
                        dot.target_g,
                        dot.estimate_mm,
                        c=col,
                        s=55,
                        marker=symbol,
                        zorder=6,
                        edgecolor="white",
                        lw=0.7,
                    )
        items = [
            Line2D([], [], color=c, marker=m, ls=ls, label=l)
            for c, m, ls, l in [
                (INK, "o", "", "Measured ± SE"),
                (BLUE, "D", "", "Moon"),
                (ORANGE, "^", "", "Mars"),
                (TEAL, "", "-", "Selected model"),
                ("#92a5ae", "", "--", "B1 for shoots"),
                ("#889ca3", "", ":", "Onboard 1 g"),
            ]
        ]
        fig.legend(
            handles=items,
            loc="lower center",
            ncol=6,
            fontsize=9,
            columnspacing=1.4,
            bbox_to_anchor=(0.51, 0.015),
        )
        finish(fig, f"curves{num}")


def comparison(p):
    fig, axes = plt.subplots(1, 2, figsize=(11, 6), sharey=True)
    fig.subplots_adjust(wspace=0.09, top=0.82, bottom=0.16)
    labels = [f"{light}   /   {line}" for light in LIGHTS for line in LINES]
    for ax, trait in zip(axes, ["root", "shoot"]):
        ax.set_title(trait.capitalize() + " growth retained", size=14)
        for j in [0, 2]:
            ax.axhspan(j * 3 - 0.49, j * 3 + 2.49, color="#f2f6f7")
        ax.axvline(100, c=INK, lw=1, ls="--")
        for name, col, offset, marker in [
            ("Moon", BLUE, -0.14, "D"),
            ("Mars", ORANGE, 0.14, "^"),
        ]:
            s = p[(p.trait == trait) & (p.scenario == name)]
            ax.errorbar(
                s.retained_pct,
                np.arange(9) + offset,
                xerr=[
                    s.retained_pct - s.retained_low,
                    s.retained_high - s.retained_pct,
                ],
                fmt=marker,
                c=col,
                capsize=2,
                ms=5,
                lw=1.3,
                label=name,
            )
        ax.set(
            yticks=range(9),
            yticklabels=labels,
            ylim=(8.6, -0.6),
            xlim=(0, 410),
            xlabel="Percent of matched onboard 1 g",
        )
        ax.tick_params(length=0, pad=7)
    axes[0].legend(ncol=2, loc="upper left", bbox_to_anchor=(0, 1.24))
    finish(fig, "destinations")


def diagnostics(errors, decisions):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.3), sharey=True)
    for ax, choice in zip(axes, decisions.itertuples()):
        e = errors[
            (errors.trait == choice.trait)
            & (errors.variant == "primary")
            & (errors.model == choice.selected)
        ]
        grid(ax)
        ax.axhline(0, color=INK, lw=1)
        for j, line in enumerate(LINES):
            s = e[e.line == line]
            ax.scatter(
                s.held_out_g + (j - 1) * 0.019,
                s.residual_mm,
                color=COLORS[j],
                s=27,
                label=line,
                alpha=0.8,
            )
        ax.set(
            xticks=[0.1, 0.3, 0.5, 0.8],
            xlim=(0.02, 0.88),
            xlabel="Omitted gravity (g)",
            ylim=(-1.7, 1.4),
        )
        ax.set_title(f"{choice.trait.capitalize()}   /   {choice.selected}")
    axes[0].set_ylabel("Predicted − measured (mm)")
    axes[1].legend(loc="lower center", ncol=3)
    finish(fig, "residuals")


def context_figures(d, rna, pixel):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
    for trait, c in [("root", TEAL), ("shoot", ORANGE)]:
        s = d[(d.trait == trait) & (d.light_schedule == "Blue") & (d.line == "Ler")]
        axes[0].errorbar(
            s.nominal_g,
            s["mean"],
            s.error_value,
            fmt="o-",
            color=c,
            label=trait,
            capsize=3,
        )
    axes[0].set(
        title="Growth   /   Ler, blue light", ylabel="Growth (mm)", ylim=(0, 2.7)
    )
    axes[1].axhline(0, lw=1, c=INK)
    for c, (name, s) in zip(COLORS, rna.groupby("gene_set")):
        axes[1].plot(s.g_plot, s.score, "o-", color=c, label=name)
    axes[1].set(
        title="Whole seedlings   /   OSD-251",
        ylabel="Median log₂ fold change",
        ylim=(-0.38, 0.34),
    )
    for ax in axes:
        grid(ax)
        ax.set_xlabel("Gravity (g), µg plotted at zero")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.51), ncol=2, fontsize=9)
    fig.subplots_adjust(wspace=0.25)
    finish(fig, "molecular")
    fig, ax = plt.subplots(figsize=(9, 2.8))
    for c, (name, s) in zip(COLORS, pixel.groupby("line")):
        ax.errorbar(
            s.g,
            s.probability,
            yerr=s.reading_tolerance,
            fmt="o-",
            color=c,
            label=name,
            ms=4,
        )
    for name in ("Moon", "Mars"):
        x = SCENARIOS[name]
        ax.axvline(x, c="#a6b6be", ls=":")
        ax.text(x, 0.06, name, ha="center", backgroundcolor="white")
    ax.set(
        xscale="log",
        ylim=(0, 1.05),
        xlabel="Centrifuge gravity (g, log scale)",
        ylabel="Response probability",
    )
    ax.set_xticks(
        [0.003, 0.01, 0.05, 0.1, 0.38, 1], ["0.003", "0.01", "0.05", "0.1", "0.38", "1"]
    )
    grid(ax)
    ax.legend(loc="center left")
    finish(fig, "orientation")
