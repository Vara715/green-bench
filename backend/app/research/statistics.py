"""Workload-stratified inference; repeated trials stay within their treatment cell."""

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
from statsmodels.formula._manager import FormulaManager
from statsmodels.formula.api import ols
from statsmodels.stats.multitest import multipletests
from app.research.visuals import insight_series
from app.research.dataset import eligible, coverage

FACTORS = ["language", "optimization", "concurrency", "deployment"]
INTERACTIONS = [
    ("language", "optimization"),
    ("language", "deployment"),
    ("language", "concurrency"),
    ("concurrency", "deployment"),
]
METRICS = ["execution_time_ms", "cpu_percent", "memory_mb", "throughput"]


def describe(values):
    v = np.asarray(values, float)
    if not len(v):
        return {"n": 0}
    sd = float(v.std(ddof=1)) if len(v) > 1 else None
    return dict(
        n=len(v),
        mean=float(v.mean()),
        median=float(np.median(v)),
        minimum=float(v.min()),
        maximum=float(v.max()),
        sd=sd,
        variance=sd**2 if sd is not None else None,
        iqr=float(np.ptp(np.percentile(v, [25, 75]))),
        cv=sd / v.mean() if sd is not None and v.mean() else None,
    )


def cell_summary(values):
    info = describe(values)
    # Student interval only for a replicated, nonconstant cell with plausible normality.
    if (
        5 <= len(values) <= 5000
        and np.ptp(values) > 0
        and stats.shapiro(values).pvalue >= 0.05
    ):
        half = float(stats.t.ppf(0.975, len(values) - 1) * stats.sem(values))
        info["mean_ci95"] = [info["mean"] - half, info["mean"] + half]
    return info


def finite(value):
    return float(value) if np.isfinite(value) else None


def holm(rows):
    valid = [r for r in rows if r.get("p_value") is not None]
    if valid:
        for r, p in zip(
            valid, multipletests([r["p_value"] for r in valid], method="holm")[1]
        ):
            r["adjusted_p"] = float(p)


def factorial(frame):
    factors = [k for k in FACTORS if frame[k].nunique() > 1]
    groups = list(frame.groupby(FACTORS, observed=True)["energy"])
    if not factors or min(len(g) for _, g in groups) < 3:
        return dict(
            status="INSUFFICIENT_DATA",
            reason="Require at least two cells and three randomized repetitions per observed cell",
        )
    if frame.energy.nunique() < 2:
        return dict(status="INSUFFICIENT_DATA", reason="Constant energy")
    terms = {k: f"C({k}, Sum)" for k in factors}
    formula = "energy ~ " + " + ".join(
        [
            *terms.values(),
            *(
                f"{terms[a]}:{terms[b]}"
                for a, b in INTERACTIONS
                if a in terms and b in terms
            ),
        ]
    )
    model = ols(formula, data=frame).fit()
    X = model.model.exog
    if (
        np.linalg.matrix_rank(X) != X.shape[1]
        or model.df_resid < 3
        or np.std(model.resid) < 1e-12
    ):
        return dict(
            status="NOT_TESTABLE",
            reason="Rank-deficient design or insufficient residual variation",
            formula=formula,
        )
    shapiro = finite(stats.shapiro(model.resid[:5000]).pvalue)
    levene = finite(stats.levene(*(g for _, g in groups), center="median").pvalue)
    diagnostics = dict(
        shapiro_p=shapiro,
        brown_forsythe_p=levene,
        residuals=model.resid.tolist(),
        fitted=model.fittedvalues.tolist(),
        observed_cells=len(groups),
        cartesian_cells=int(np.prod([frame[k].nunique() for k in FACTORS])),
    )
    if shapiro is None or levene is None:
        return dict(
            status="NOT_TESTABLE",
            reason="Residual assumptions could not be assessed",
            diagnostics=diagnostics,
        )
    if len(factors) == 1 and min(shapiro, levene) < 0.05:
        h, p = stats.kruskal(*(g for _, g in groups))
        return dict(
            status="OK",
            method="Kruskal–Wallis",
            results=[
                dict(
                    term=factors[0],
                    statistic=h,
                    p_value=p,
                    adjusted_p=p,
                    epsilon_squared=(h - len(groups) + 1) / (len(frame) - len(groups)),
                )
            ],
            diagnostics=diagnostics,
        )
    table = sm.stats.anova_lm(model, typ=3)
    results = []
    # Under heterogeneous variances use HC3 sandwich Wald tests. For nonnormal,
    # exchangeable errors use Freedman–Lane reduced-model residual permutations.
    for term, row in table.iterrows():
        if term in ("Intercept", "Residual"):
            continue
        sl = FormulaManager().get_slice(model.model.data.model_spec, term)
        keep = np.ones(X.shape[1], bool)
        keep[sl] = False
        X0 = X[:, keep]
        y = frame.energy.to_numpy()
        residual = y - X0 @ np.linalg.lstsq(X0, y, rcond=None)[0]
        ss = max(0, float(residual @ residual - model.ssr))
        f, p = float(row["F"]), float(row["PR(>F)"])
        method = "Type III factorial ANOVA, sum contrasts"
        if levene < 0.05:
            if len(y) < max(30, 3 * X.shape[1]):
                return dict(
                    status="NOT_TESTABLE",
                    reason="Heteroscedastic design too small for robust Wald inference",
                    diagnostics=diagnostics,
                )
            test = model.get_robustcov_results(cov_type="HC3").f_test(
                np.eye(X.shape[1])[sl]
            )
            f, p = float(test.fvalue), float(test.pvalue)
            method = "HC3 robust factorial Wald F"
        elif shapiro < 0.05:
            rng = np.random.default_rng(117)
            fitted = y - residual
            q = np.linalg.qr(X)[0]
            q0 = np.linalg.qr(X0)[0]
            exceed = 0
            for _ in range(499):
                yp = fitted + rng.permutation(residual)
                full = np.sum((yp - q @ (q.T @ yp)) ** 2)
                red = np.sum((yp - q0 @ (q0.T @ yp)) ** 2)
                fp = (red - full) / int(row["df"]) / (full / model.df_resid)
                exceed += fp >= f
            p = (exceed + 1) / 500
            method = "Freedman–Lane partial F, 499 residual permutations"
        results.append(
            dict(
                term=term,
                statistic=finite(f),
                p_value=finite(p),
                eta_squared=ss / model.centered_tss,
                partial_eta_squared=ss / (ss + model.ssr),
                method=method,
            )
        )
    holm(results)
    return dict(status="OK", formula=formula, results=results, diagnostics=diagnostics)


def analysis(rows, target):
    frame = pd.DataFrame(eligible(rows, target))
    result = dict(coverage=coverage(rows), target=target, strata=[])
    if frame.empty:
        return dict(**result, status="INSUFFICIENT_DATA")
    frame["energy"] = frame[target]
    for (work, size, host), g in frame.groupby(["workload", "size", "host_id"]):
        corr = {}
        for k in METRICS:
            if k not in g:
                continue
            med = g.groupby("fingerprint")[[k, "energy"]].median().dropna()
            if len(med) >= 4 and med.nunique().min() > 1:
                rho, p = stats.spearmanr(med[k], med.energy)
                corr[k] = dict(
                    rho=finite(rho), p_value=finite(p), configurations=len(med)
                )
        item = dict(
            workload=work,
            size=size,
            host_id=host,
            descriptive=describe(g.energy),
            correlations=corr,
            factorial=factorial(g),
        )
        item["cells"] = [
            dict(
                zip(FACTORS, keys),
                **cell_summary(vals.energy),
                q1=float(vals.energy.quantile(0.25)),
                q3=float(vals.energy.quantile(0.75)),
            )
            for keys, vals in g.groupby(FACTORS)
        ]
        item["plots"] = insight_series(item)
        holm(list(corr.values()))
        result["strata"].append(item)
    return dict(**result, status="OK")


def signed(values, alternative="two-sided"):
    v = np.asarray(values, float)
    if len(v) < 5:
        return {}
    if (v == 0).all():
        return dict(statistic=0.0, p_value=1.0, effect_joules=0.0, n=len(v))
    # Distribution-free sign interval for the median paired difference.
    ranks = np.arange(1, len(v) // 2 + 1)
    admissible = ranks[stats.binom.cdf(ranks - 1, len(v), 0.5) <= 0.025]
    ci = None
    if len(admissible):
        k = int(admissible[-1])
        ordered = np.sort(v)
        ci = [float(ordered[k - 1]), float(ordered[-k])]
    test = stats.wilcoxon(v, alternative=alternative)
    return dict(
        statistic=float(test.statistic),
        p_value=float(test.pvalue),
        effect_joules=float(np.median(v)),
        median_difference_ci95=ci,
        n=len(v),
    )


def hypotheses(rows, target):
    valid = eligible(rows, target)
    specs = [
        (
            "H1",
            "Language effect on compute energy",
            "Matched complete four-language blocks",
            "Friedman; Kendall W ≥ 0.5",
        ),
        (
            "H2",
            "Go/Rust optimization savings exceed Python",
            "Matched O0 and O2 for each language on compute workloads",
            "One-sided paired Wilcoxon savings contrasts",
        ),
        (
            "H3",
            "Concurrency has an interior energy minimum",
            "Complete 1/2/4/8 worker blocks",
            "Intersection of paired one-sided early fall and late rise tests",
        ),
        (
            "H4",
            "Positive Docker overhead is larger for file processing than matrix multiplication",
            "Matched native/Docker pairs for both workloads",
            "Intersection of paired one-sided Wilcoxon tests",
        ),
    ]
    results = [
        dict(
            id=k,
            description=d,
            required=req,
            method=method,
            available=len(valid),
            statistic=None,
            p_value=None,
            adjusted_p=None,
            conclusion="Insufficient data",
            assumptions="Independent matched treatment blocks; signed-rank contrasts assume symmetric differences",
            limitations="Conditional on this campaign, size and host. H3 targets a trough with lower energy at 2 than 1 and higher energy at 8 than 4.",
        )
        for k, d, req, method in specs
    ]
    if not valid:
        return results
    f = pd.DataFrame(valid)
    if f["size"].nunique() != 1 or f.host_id.nunique() != 1:
        for r in results:
            r.update(
                conclusion="Not testable under the available design",
                limitations="Select one size and host",
            )
        return results
    med = f.groupby(["workload", *FACTORS])[target].median().reset_index(name="energy")
    compute = med[med.workload.isin(["Matrix Multiplication", "Cryptographic Hashing"])]

    def pivot(frame, cols):
        return frame.pivot_table(
            index=[k for k in ["workload", *FACTORS] if k not in cols],
            columns=cols,
            values="energy",
        )

    langs = ["Python", "Go", "Rust", "Node.js"]
    a = pivot(compute, ["language"]).reindex(columns=langs).dropna()
    if len(a) >= 5:
        h, p = stats.friedmanchisquare(*(a[l] for l in langs))
        results[0].update(
            statistic=finite(h),
            p_value=finite(p),
            kendall_w=finite(h / (len(a) * 3)),
            n=len(a),
        )
    opt = pivot(compute, ["optimization"]).reindex(columns=["O0", "O2"]).dropna()
    if not opt.empty:
        savings = (
            (opt.O0 - opt.O2)
            .unstack("language")
            .reindex(columns=["Go", "Rust", "Python"])
            .dropna()
        )
        contrasts = [
            signed(savings[l] - savings.Python, "greater") for l in ["Go", "Rust"]
        ]
        if all(contrasts):
            results[1].update(
                contrasts=contrasts,
                statistic=[v["statistic"] for v in contrasts],
                p_value=max(v["p_value"] for v in contrasts),
                n=len(savings),
            )
    c = pivot(med, ["concurrency"]).reindex(columns=[1, 2, 4, 8]).dropna()
    d = pivot(med, ["deployment"]).reindex(columns=["Native", "Docker"]).dropna()
    delta = (
        (d.Docker - d.Native)
        .unstack("workload")
        .reindex(columns=["File Processing", "Matrix Multiplication"])
        .dropna()
        if len(d)
        else None
    )
    for idx, contrasts in [
        (2, [signed(c[1] - c[2], "greater"), signed(c[8] - c[4], "greater")]),
        (
            3,
            [
                signed(delta.iloc[:, 0], "greater"),
                signed(delta.iloc[:, 0] - delta.iloc[:, 1], "greater"),
            ]
            if delta is not None
            else [],
        ),
    ]:
        if contrasts and all(contrasts):
            results[idx].update(
                contrasts=contrasts,
                statistic=[v["statistic"] for v in contrasts],
                p_value=max(v["p_value"] for v in contrasts),
                n=contrasts[0]["n"],
            )
    holm(results)
    for r in results:
        if r["adjusted_p"] is not None:
            support = r["adjusted_p"] < 0.05 and (
                r["id"] != "H1" or (r.get("kendall_w") or 0) >= 0.5
            )
            r["conclusion"] = (
                "Evidence supports the hypothesis"
                if support
                else "Evidence does not support the hypothesis"
            )
    return results
