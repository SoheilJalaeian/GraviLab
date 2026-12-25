"""One portable, offline HTML report with linked evidence and switchable study arms."""

import base64
from html import escape

from threadpoolctl import threadpool_limits

from .common import CFG, FIG, LIGHTS, OUT, ROOT, SCENARIOS, digest, require, save
from .context import context
from .dashboard import dashboard
from .evaluate import run
from .figures import comparison, context_figures, curves, diagnostics
from .ingest import build


def figure(name, alt):
    content = base64.b64encode((FIG / (name + ".png")).read_bytes()).decode()
    return f'<img src="data:image/png;base64,{content}" alt="{escape(alt)}">'


def table(header, rows):
    return (
        '<div class="scroll"><table><thead><tr>'
        + "".join(f"<th>{x}</th>" for x in header)
        + "</tr></thead><tbody>"
        + "".join(
            "<tr>" + "".join(f"<td>{x}</td>" for x in row) + "</tr>" for row in rows
        )
        + "</tbody></table></div>"
    )


def controls(name, options, default):
    return (
        '<div class="toggle">'
        + "".join(
            f'<button data-group="{name}" data-option="{i}" aria-pressed="{str(i == default).lower()}">{s}</button>'
            for i, s in enumerate(options)
        )
        + "</div>"
    )


def panel(name, index, default, body):
    return f'<div class="panel {name}" data-index="{index}" {"hidden" if index != default else ""}>{body}</div>'


def explorer(p, pairs):
    names = ["Moon", "Mars", "Onboard", "Orbital", "Super-Earth A", "Super-Earth B"]
    content = controls("light", LIGHTS, 1) + controls(
        "destination",
        [
            f"{s} · {SCENARIOS[s]:g} g" if s != "Orbital" else "Orbital µg"
            for s in names
        ],
        1,
    )
    for i, light in enumerate(LIGHTS):
        html = ""
        for j, name in enumerate(names):
            s = p[(p.scenario == name) & (p.light_schedule == light)]
            section = f"<h3>{name} &nbsp; / &nbsp; {light} light</h3>"
            if s.estimate_mm.isna().all():
                section += "<aside>Withheld. The flight series ends at 1 g. The separate ground study measured total length in darkness. See the centrifuge comparison below.</aside>"
            else:
                section += table(
                    [
                        "Line",
                        "Trait",
                        "Evidence",
                        "Growth, mm",
                        "95% range, mm",
                        "1 g, mm",
                        "Change, mm",
                        "Retained",
                        "95% range",
                    ],
                    [
                        [
                            r.line,
                            r.trait,
                            r.model if r.model != "observation" else "measured",
                            f"{r.estimate_mm:.2f}",
                            f"{r.lower:.2f} – {r.upper:.2f}"
                            + (" *" if r.assumed_se else ""),
                            f"{r.control_mm:.2f}",
                            f"{r.change_mm:+.2f}",
                            f"<b>{r.retained_pct:.1f}%</b>",
                            f"{r.retained_low:.0f} – {r.retained_high:.0f}%",
                        ]
                        for r in s.itertuples()
                    ],
                )
                if s.assumed_se.any():
                    section += "<small>* Ler blue root intervals use a sensitivity assumption for ambiguous SEs. This applies to both displayed ranges.</small>"
                if j < 2:
                    q = pairs[
                        (pairs.scenario == name)
                        & (pairs.light_schedule == light)
                        & (pairs.variant == "primary")
                    ]
                    for trait, group in q.groupby("trait"):
                        texts = []
                        for r in group.itertuples():
                            texts.append(
                                f"{r.left} vs {r.right} — "
                                + (
                                    "unresolved"
                                    if r.closer == "unresolved"
                                    else r.closer + " closer"
                                )
                            )
                        section += (
                            f"<p><strong>{trait.capitalize()}s</strong> &nbsp; "
                            + " &nbsp; · &nbsp; ".join(texts)
                            + "</p>"
                        )
                elif name == "Onboard":
                    section += "<p>Each measurement is its own reference. Retention is exactly 100% by construction.</p>"
                else:
                    section += "<p>Microgravity was measured in orbit. The zero position on the chart is a plotting convention.</p>"
            html += panel("destination", j, 1, section)
        html += figure(f"curves{i}", light + " light growth curves by trait and line")
        content += panel("light", i, 1, html)
    return content


def render(p, decisions, m, errors, pairs):
    rows = []
    for choice in decisions.itertuples():
        for model in ["B0", "B1", "M1", "M2"]:
            s = m[
                (m.trait == choice.trait)
                & (m.variant == "primary")
                & (m.model == model)
            ]
            rows.append(
                [
                    choice.trait,
                    "<b>" + model + " ✓</b>" if choice.selected == model else model,
                    *[f"{x:.3f}" for x in s.mae_mm],
                    f"<b>{s.mae_mm.mean():.3f}</b>",
                    f"{s.bias_mm.mean():+.3f}",
                    f"{s.largest_mm.max():.3f}",
                    f"{s.retention_mae_pp.mean():.1f}",
                    f"{s.coverage.mean():.0%}",
                ]
            )
    metrics = table(
        [
            "Trait",
            "Model",
            "0.1 g",
            "0.3 g",
            "0.5 g",
            "0.8 g",
            "MAE",
            "Bias",
            "Worst",
            "MAE, pp",
            "Covered",
        ],
        rows,
    )
    template = (ROOT / "src/template.html").read_text(encoding="utf8")
    counts = []
    for r in decisions.itertuples():
        s = errors[
            (errors.trait == r.trait)
            & (errors.model == r.selected)
            & (errors.variant == "primary")
        ]
        counts.append(f"{s.covered.sum()} of {len(s)} held-out {r.trait} means")
    blocks = {
        "coverage": " and ".join(counts),
        "explorer": explorer(p, pairs),
        "metrics": metrics,
        "main": figure("destinations", "Retention by light, line and trait"),
        "residuals": figure("residuals", "Residuals for all held-out cells"),
        "omics": figure("molecular", "Ler growth and RNA summaries"),
        "orientation": figure(
            "orientation", "Digitized probabilities for root response"
        ),
    }
    for key, value in blocks.items():
        template = template.replace("@@" + key + "@@", value)
    require("@@" not in template, "Unresolved report marker")
    (OUT / "index.html").write_text(template, encoding="utf8")


def main():
    with threadpool_limits(limits=1):
        d = build()
        p, choices, m, e, pairs = run(d)
        rna, pixel = context()
        curves(d, p, choices)
        comparison(p)
        diagnostics(e, choices)
        context_figures(d, rna, pixel)
        render(p, choices, m, e, pairs)
        dashboard(d, choices, m)
        (OUT / "configuration.txt").write_text(
            "".join(
                f.name + "\n" + f.read_text(encoding="utf8") + "\n"
                for f in sorted((ROOT / "config").glob("*.yaml"))
            ),
            encoding="utf8",
        )
        paths = sorted(
            f
            for base in [OUT, ROOT / "data/curated", ROOT / "config"]
            for f in base.rglob("*")
            if f.is_file() and f.name != "checksums.csv"
        )
        save(
            [
                {"file": f.relative_to(ROOT).as_posix(), "sha256": digest(f)}
                for f in paths
            ],
            OUT / "checksums.csv",
        )
        print(choices.to_string(index=False))
        print(
            f"{len(d)} means, {len(p)} scenario rows, {CFG['draws']} draws. Report saved to {OUT / 'index.html'}"
        )


if __name__ == "__main__":
    main()
