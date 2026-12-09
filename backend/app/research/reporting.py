"""Local dataset packages and evidence-driven tables, figures and reports."""

import base64
import hashlib
import html
import json
import re
import shutil
from pathlib import Path
from uuid import uuid4
import os
from app.core.config import DATA_DIR

os.environ.setdefault("MPLCONFIGDIR", str(DATA_DIR / "matplotlib"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pydantic import Field, model_validator
from app.core.config import DATA_DIR
from app.database.models import ResearchArtifact, Calibration
from app.ml.predictor import details
from app.research.controller import get, now
from app.research.dataset import Selection, coverage, eligible, records, verified
from app.research.design import FACTORS, PROFILES_BY_LANGUAGE
from app.research.statistics import analysis, hypotheses
from app.research.print_report import write_pdf
from app.research.recommend import Constraints, recommendations
from app.research.workloads import PORTS, SIZES, UNITS


class Report(Selection):
    carbon_intensity: float | None = Field(None, ge=0)
    intensity_source: str | None = Field(None, max_length=200)

    @model_validator(mode="after")
    def source_required(self):
        if self.carbon_intensity is not None and not self.intensity_source:
            raise ValueError("Supply the carbon-intensity source")
        return self


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False, default=str))


def csv_frame(rows):
    return pd.DataFrame(
        [
            {
                k: json.dumps(v, sort_keys=True) if isinstance(v, (list, dict)) else v
                for k, v in r.items()
            }
            for r in rows
        ]
    )


def public_rows(rows):
    # Errors may include host paths. The local audit view preserves full diagnostics.
    return [
        {
            k: v
            for k, v in r.items()
            if k not in ("error", "error_message", "host_id", "command")
        }
        for r in rows
    ]


def dataset_package(db, s, folder):
    c = get(db, s.campaign_id)
    rows = records(db, s)
    public = public_rows(rows)
    folder.mkdir(parents=True, exist_ok=True)
    dump(folder / "records.json", public)
    csv_frame(public).to_csv(folder / "records.csv", index=False)
    try:
        csv_frame(public).to_parquet(folder / "records.parquet", index=False)
    except ImportError:
        pass
    dump(folder / "manifest.json", c.manifest)
    host = dict(c.host or {})
    host.pop("host_id", None)
    dump(folder / "host.json", host)
    ids = {r.get("calibration_id") for r in rows} | {c.calibration_id}
    dump(
        folder / "calibrations.json",
        [
            {k: v for k, v in db.get(Calibration, i).details.items() if k != "host"}
            for i in sorted(filter(None, ids))
        ],
    )
    digest = hashlib.sha256((folder / "records.json").read_bytes()).hexdigest()
    dump(
        folder / "dataset.json",
        dict(
            schema_version=1,
            sha256=digest,
            selection=s.model_dump(exclude={"host_id"}),
            coverage=coverage(rows),
            license="No redistribution license specified. Obtain the owner's permission before publication.",
        ),
    )
    for file in ("DATA_DICTIONARY", "REPRODUCIBILITY"):
        source = Path(__file__).resolve().parents[3] / "docs" / (file + ".md")
        if source.exists():
            shutil.copyfile(source, folder / source.name)
    return rows, digest


def slug(text):
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", text).strip("-")


def generate(db, req):
    c = get(db, req.campaign_id)
    rid = uuid4().hex
    root = DATA_DIR / "reports" / rid
    rows, digest = dataset_package(db, req, root / "dataset")
    stats = analysis(rows, req.target)
    tests = hypotheses(rows, req.target)
    valid = eligible(rows, req.target)
    tables = []
    figures = []

    def table(name, frame):
        directory = root / "tables"
        directory.mkdir(exist_ok=True)
        file = slug(name)
        frame.to_csv(directory / (file + ".csv"), index=False)
        (directory / (file + ".md")).write_text(frame.to_markdown(index=False))

        # Escape manuscript control characters in cell text; no optional TeX engine required.
        def tex(v):
            return "".join(
                {
                    "&": r"\&",
                    "%": r"\%",
                    "_": r"\_",
                    "$": r"\$",
                    "#": r"\#",
                    "{": r"\{",
                    "}": r"\}",
                    "\\": r"\textbackslash{}",
                    "~": r"\textasciitilde{}",
                    "^": r"\textasciicircum{}",
                }.get(ch, ch)
                for ch in str(v)
            )

        lines = [
            " & ".join(map(tex, row)) + r" \\"
            for row in [frame.columns, *frame.itertuples(index=False, name=None)]
        ]
        (directory / (file + ".tex")).write_text(
            r"\begin{tabular}{"
            + ("l" * len(frame.columns))
            + "}\n"
            + "\n".join(lines)
            + "\n"
            + r"\end{tabular}"
        )
        tables.append(name)

    def figure(name, n, scope, draw):
        fig, ax = plt.subplots(figsize=(7, 4.6), layout="constrained")
        try:
            draw(ax)
            ax.set_title(name, fontsize=11, wrap=True)
            folder = root / "figures"
            folder.mkdir(exist_ok=True)
            file = slug(name)
            for fmt in ("png", "svg", "pdf"):
                fig.savefig(folder / (file + "." + fmt), dpi=300)
            figures.append(
                dict(
                    file=file,
                    caption=name,
                    n=int(n),
                    scope=scope,
                    selection=req.model_dump(exclude={"host_id"}),
                    source="verified campaign records or grouped model evaluation",
                )
            )
        finally:
            plt.close(fig)

    table(
        "Experimental factors",
        pd.DataFrame(
            [dict(factor=k, levels=", ".join(map(str, v))) for k, v in FACTORS.items()]
        ),
    )
    table(
        "Environment",
        pd.DataFrame(
            [
                {"property": k, "value": str(v)}
                for k, v in (c.host or {}).items()
                if k != "host_id"
            ],
            columns=["property", "value"],
        ),
    )
    table(
        "Optimization profiles",
        pd.DataFrame(
            [
                dict(language=l, level=o, flags=" ".join(v[0]), meaning=v[1])
                for l, profiles in PROFILES_BY_LANGUAGE.items()
                for o, v in profiles.items()
            ]
        ),
    )
    table(
        "Workloads",
        pd.DataFrame(
            [
                dict(workload=w, profiles=str(SIZES[k]), unit=UNITS[k])
                for w, k in PORTS.items()
            ]
        ),
    )
    table("Completeness", pd.DataFrame([coverage(rows)]))
    table(
        "Excluded and failed trials",
        pd.DataFrame(
            [
                {
                    "trial": r["trial_id"],
                    "status": r["status"],
                    "reason": r.get("quality") or r["status"],
                }
                for r in rows
                if not eligible([r], req.target)
            ],
            columns=["trial", "status", "reason"],
        ),
    )
    table("Hypothesis tests", pd.DataFrame(tests))
    evidence = pd.DataFrame([r for r in rows if verified(r)])
    reference = pd.DataFrame(index=list(PORTS), columns=list(FACTORS["languages"]))
    sizes = {r["size"] for r in rows}
    if valid and len(sizes) == 1:
        f = pd.DataFrame(valid)
        ref = f[
            (f.optimization == "O2") & (f.concurrency == 1) & (f.deployment == "Native")
        ]
        if len(ref):
            reference.update(
                ref.pivot_table(
                    index="workload",
                    columns="language",
                    values=req.target,
                    aggfunc="median",
                )
            )
    table(
        "Table III reference cell measured median J",
        reference.fillna("Unavailable").rename_axis("workload").reset_index(),
    )
    recs = []
    if not evidence.empty:
        for (w, size, host), g in evidence.groupby(["workload", "size", "host_id"]):
            scope = f"{w} {size}"
            group = ["language", "optimization", "concurrency", "deployment"]
            g = g.copy()
            g["energy"] = g[req.target].where(g[req.target] > 0)
            g["efficiency"] = g.completed_work_units / g.energy
            summary = (
                g.groupby(group)[
                    [
                        "energy",
                        "execution_time_ms",
                        "memory_mb",
                        "cpu_percent",
                        "throughput",
                        "efficiency",
                    ]
                ]
                .median()
                .reset_index()
            )
            table(scope + " cell medians", summary)
            fixed = g[
                (g.optimization == "O2")
                & (g.concurrency == 1)
                & (g.deployment == "Native")
            ]
            for col, label in [
                ("energy", "Median energy (J)"),
                ("execution_time_ms", "Execution time (ms)"),
                ("cpu_percent", "CPU utilization (%)"),
                ("memory_mb", "Peak memory (MiB)"),
                ("throughput", "Throughput (" + UNITS[PORTS[w]] + "/s)"),
                ("efficiency", "Efficiency (" + UNITS[PORTS[w]] + "/J)"),
            ]:
                vals = fixed.dropna(subset=[col])
                if len(vals):

                    def bars(ax, vals=vals, col=col, label=label):
                        v = vals.groupby("language")[col].median()
                        ax.bar(v.index, v.values, color="#287c70")
                        ax.set_ylabel(label)

                    figure(
                        scope + " " + label, len(vals), "O2, native, one worker", bars
                    )
            if g.energy.notna().any():
                v = g.dropna(subset=["energy"])
                figure(
                    scope + " energy vs time",
                    len(v),
                    scope,
                    lambda ax: (
                        ax.scatter(v.execution_time_ms, v.energy),
                        ax.set(xlabel="Time (ms)", ylabel="Energy (J)"),
                    ),
                )

                def boxes(ax):
                    groups = list(v.groupby(group))
                    ax.boxplot(
                        [z.energy for _, z in groups],
                        tick_labels=["/".join(map(str, k)) for k, _ in groups],
                    )
                    ax.tick_params(axis="x", rotation=90)
                    ax.set_ylabel("Energy (J)")

                figure(scope + " energy distributions", len(v), scope, boxes)
                for factor, held in [
                    ("optimization", ["concurrency", "deployment"]),
                    ("deployment", ["concurrency", "optimization"]),
                    ("concurrency", ["optimization", "deployment"]),
                ]:
                    for fixed_values, sub in v.groupby(held):
                        if sub[factor].nunique() < 2:
                            continue

                        def interaction(ax):
                            for lang, gg in sub.groupby("language"):
                                pts = gg.groupby(factor).energy.median()
                                ax.plot(pts.index, pts.values, marker="o", label=lang)
                            ax.legend()
                            ax.set(xlabel=factor, ylabel="Median energy (J)")

                        figure(
                            f"{scope} language by {factor} {fixed_values}",
                            len(sub),
                            str(dict(zip(held, fixed_values))),
                            interaction,
                        )
                pairs = v.pivot_table(
                    index=["language", "optimization", "concurrency"],
                    columns="deployment",
                    values="energy",
                    aggfunc="median",
                )
                if {"Native", "Docker"} <= set(pairs):
                    delta = (pairs.Docker - pairs.Native).dropna()
                    if len(delta):
                        table(
                            scope + " matched Docker overhead",
                            delta.rename("delta_joules").reset_index(),
                        )
                        figure(
                            scope + " matched Docker overhead",
                            len(delta),
                            "Matched cell medians",
                            lambda ax: delta.plot.bar(
                                ax=ax, ylabel="Docker minus native (J)"
                            ),
                        )
                corr = (
                    v.groupby("fingerprint")[
                        [
                            "energy",
                            "execution_time_ms",
                            "memory_mb",
                            "cpu_percent",
                            "throughput",
                        ]
                    ]
                    .median()
                    .corr(method="spearman")
                )
                if len(v.fingerprint.unique()) >= 4 and corr.notna().any().any():

                    def heat(ax):
                        im = ax.imshow(corr, vmin=-1, vmax=1, cmap="coolwarm")
                        ax.set_xticks(
                            range(len(corr)), corr.columns, rotation=45, ha="right"
                        )
                        ax.set_yticks(range(len(corr)), corr.index)
                        ax.figure.colorbar(im, ax=ax)

                    figure(
                        scope + " Spearman correlations",
                        v.fingerprint.nunique(),
                        scope,
                        heat,
                    )
                rec = recommendations(
                    db,
                    Constraints(
                        campaign_id=c.id,
                        workload=w,
                        size=size,
                        target=req.target,
                        host_id=host,
                    ),
                )
                recs.append(rec)
                if rec["pareto"]:
                    figure(
                        scope + " energy performance Pareto frontier",
                        len(rec["eligible"]),
                        scope,
                        lambda ax: (
                            ax.scatter(
                                [i["execution_time_ms"] for i in rec["eligible"]],
                                [i["energy"] for i in rec["eligible"]],
                            ),
                            ax.scatter(
                                [i["execution_time_ms"] for i in rec["pareto"]],
                                [i["energy"] for i in rec["pareto"]],
                                marker="x",
                                color="orange",
                            ),
                            ax.set(
                                xlabel="Median time (ms)", ylabel="Median energy (J)"
                            ),
                        ),
                    )
    for group in stats["strata"]:
        a = group["factorial"]
        name = group["workload"] + " " + group["size"]
        if "results" in a:
            frame = pd.DataFrame(a["results"])
            table(name + " factorial tests and effect sizes", frame)
            effect = next(
                (k for k in ("partial_eta_squared", "epsilon_squared") if k in frame),
                None,
            )
            if effect:
                figure(
                    name + " effect sizes",
                    group["descriptive"]["n"],
                    name,
                    lambda ax: frame.plot.barh(x="term", y=effect, ax=ax),
                )
        if "diagnostics" in a:
            d = a["diagnostics"]
            figure(
                name + " residual diagnostic",
                len(d["residuals"]),
                name,
                lambda ax: (
                    ax.scatter(d["fitted"], d["residuals"]),
                    ax.axhline(0, color="gray"),
                    ax.set(xlabel="Fitted J", ylabel="Residual J"),
                ),
            )
    models = []
    for artifact in db.query(ResearchArtifact).filter_by(
        campaign_id=c.id, kind="model"
    ):
        m = details(db, artifact.id)
        sel = m["training_request"]
        if (
            m["stale"]
            or m["target"] != req.target
            or any(
                getattr(req, k) and getattr(req, k) != sel[k]
                for k in ("size", "workload", "host_id")
            )
        ):
            continue
        models.append(m)
        label = m["mode"] + " " + m["id"][:8]
        ev = m["heldout_comparison"] or m["comparison"]
        scores = pd.DataFrame(ev).T.rename_axis("candidate").reset_index()
        table(label + " model comparison", scores)
        for metric in ("mae", "rmse", "r2"):
            if scores[metric].notna().any():
                figure(
                    label + " " + metric,
                    len(m["actual"]),
                    m["validation"],
                    lambda ax: scores.plot.bar(
                        x="candidate",
                        y=metric,
                        ax=ax,
                        ylabel="J" if metric != "r2" else "R²",
                    ),
                )
        figure(
            label + " actual vs predicted",
            len(m["actual"]),
            m["validation"],
            lambda ax: (
                ax.scatter(m["actual"], m["predicted"]),
                ax.set(xlabel="Measured energy (J)", ylabel="Predicted energy (J)"),
            ),
        )
        figure(
            label + " residual distribution",
            len(m["actual"]),
            m["validation"],
            lambda ax: (
                ax.hist(m["residuals"]),
                ax.set(xlabel="Actual minus predicted (J)", ylabel="Count"),
            ),
        )
        if m["importance"]:
            figure(
                label + " permutation importance",
                len(m["actual"]),
                m["validation"],
                lambda ax: pd.Series(m["importance"]).plot.barh(
                    ax=ax, xlabel="Increase in MAE (J)"
                ),
            )
        for k, series in m["partial_dependence"].items():
            figure(
                label + " partial dependence " + k,
                len(m["actual"]),
                m["validation"],
                lambda ax: (
                    ax.plot(
                        [v["value"] for v in series],
                        [v["energy"] for v in series],
                        marker="o",
                    ),
                    ax.set(xlabel=k, ylabel="Mean prediction (J)"),
                ),
            )
    if rows:
        df = pd.DataFrame(rows)
        counts = df.pivot_table(
            index="workload", columns="language", values="run_id", aggfunc="count"
        )

        def cov(ax):
            im = ax.imshow(counts.fillna(0), aspect="auto", cmap="viridis")
            ax.set_xticks(range(len(counts.columns)), counts.columns)
            ax.set_yticks(range(len(counts)), counts.index)
            ax.figure.colorbar(im, ax=ax, label="Attempted trials")

        figure(
            "Factorial coverage", len(rows), "Scheduled workload/language cells", cov
        )
    if models:
        table(
            "Predictor modes",
            pd.DataFrame(
                [
                    dict(mode=m["mode"], model=m["winner"], **m["evaluation"])
                    for m in models
                ]
            ),
        )
    dump(root / "captions.json", figures)
    if not evidence.empty:
        perf = evidence.groupby(
            [
                "workload",
                "size",
                "language",
                "optimization",
                "concurrency",
                "deployment",
            ],
            as_index=False,
        )
        table(
            "Execution time comparison",
            perf.agg(
                median_ms=("execution_time_ms", "median"),
                n=("execution_time_ms", "count"),
            ),
        )
        table(
            "CPU and memory comparison",
            perf.agg(
                cpu_percent=("cpu_percent", "median"), peak_MiB=("memory_mb", "median")
            ),
        )
    if valid:
        measured = pd.DataFrame(valid)
        for title, columns in [
            (
                "Median energy by workload and language",
                [
                    "workload",
                    "size",
                    "optimization",
                    "concurrency",
                    "deployment",
                    "language",
                ],
            ),
            (
                "Optimization effects",
                [
                    "workload",
                    "size",
                    "language",
                    "concurrency",
                    "deployment",
                    "optimization",
                ],
            ),
            (
                "Concurrency effects",
                [
                    "workload",
                    "size",
                    "language",
                    "optimization",
                    "deployment",
                    "concurrency",
                ],
            ),
        ]:
            table(
                title,
                measured.groupby(columns)[req.target]
                .agg(["median", "count", "min", "max"])
                .reset_index(),
            )
    for stratum in stats["strata"]:
        stratum.pop("host_id", None)
    sections = {
        "Objective": "Measure energy and performance of verified equivalent workloads under controlled treatments.",
        "Methodology": c.manifest,
        "Hardware and software": {
            k: v for k, v in (c.host or {}).items() if k != "host_id"
        },
        "Measurement protocol": c.manifest["measurement_boundary"],
        "Dataset coverage": coverage(rows),
        "Descriptive and factorial analysis": stats,
        "Hypothesis evaluation": tests,
        "Model validation": [
            {k: m[k] for k in ("mode", "evaluation", "validation", "winner", "groups")}
            for m in models
        ],
        "Recommendations": recs,
        "Threats to validity": "Package energy includes background load. Runtime treatments differ. Results are conditional on this host and input. Correlation cannot establish causation.",
        "Reproduction": f"Dataset SHA-256 {digest}. Use dataset/manifest.json and the recorded Git revision.",
        "Sustainability": "SDG 7 and 12 concern energy use and consumption choices. SDG 9 relates to the reusable harness. SDG 13 requires an explicit emissions assumption.",
    }
    if req.carbon_intensity is not None:
        energy = sum(
            r["raw_energy_joules"] for r in eligible(rows, "raw_energy_joules")
        )
        sections["Package-domain operational carbon"] = (
            dict(
                kWh=energy / 3600000,
                gCO2e=energy / 3600000 * req.carbon_intensity,
                source=req.intensity_source,
            )
            if eligible(rows, "raw_energy_joules")
            else "No valid measured package energy"
        )
    md = "# " + c.manifest["name"] + "\n"
    body = ""
    for name, value in sections.items():
        content = (
            value
            if isinstance(value, str)
            else json.dumps(value, indent=2, default=str, ensure_ascii=False)
        )
        md += (
            "\n## "
            + name
            + "\n\n"
            + (content if isinstance(value, str) else "```json\n" + content + "\n```")
            + "\n"
        )
        body += (
            "<h2>" + html.escape(name) + "</h2><pre>" + html.escape(content) + "</pre>"
        )
    md += "\n## Figures and paper tables\n\n"
    for f in figures:
        md += f"![{f['caption']}](figures/{f['file']}.png)\n\n{f['scope']} · n={f['n']}\n\n"
        image = base64.b64encode(
            (root / "figures" / (f["file"] + ".svg")).read_bytes()
        ).decode()
        body += f"<figure><img style='max-width:100%' src='data:image/svg+xml;base64,{image}' alt='{html.escape(f['caption'])}'><figcaption>{html.escape(f['scope'])} · n={f['n']}</figcaption></figure>"
    for title in tables:
        md += f"- [{title}](tables/{slug(title)}.md)\n"
        rendered = pd.read_csv(root / "tables" / (slug(title) + ".csv")).to_html(
            index=False, na_rep="—", escape=True
        )
        body += f"<details><summary>{html.escape(title)}</summary>{rendered}</details>"
    (root / "report.md").write_text(md)
    (root / "report.html").write_text(
        '<!doctype html><meta charset="utf-8"><style>body{font:16px system-ui;max-width:65rem;margin:3rem auto}pre{white-space:pre-wrap}</style><h1>'
        + html.escape(c.manifest["name"])
        + "</h1>"
        + body
    )
    write_pdf(
        root,
        c.manifest["name"],
        coverage(rows),
        tests,
        models,
        req.target,
        digest,
        figures,
    )
    shutil.make_archive(str(root), "zip", root)
    info = dict(
        id=rid,
        campaign_id=c.id,
        timestamp=now().isoformat(),
        dataset_fingerprint=digest,
        coverage=coverage(rows),
        tables=tables,
        figures=figures,
    )
    db.add(ResearchArtifact(id=rid, kind="report", campaign_id=c.id, details=info))
    db.commit()
    return info
