# Paper traceability

| Paper location and requirement | Implementation target | Verification target |
|---|---|---|
| III, V, Eq. 1, Eq. 4. Five factors, versioned manifest, 480 nominal cells | manifest and campaign controller | schedule, capability exclusions, restart |
| III objectives 1–3, VI B. Four ports of five workloads | benchmarks and independent oracle | checksums and work totals at 1/2/4/8 workers |
| IV, V measurement layer, Eq. 2 | powercap and idle calibration | wrap, failed read, signed correction, physical pilot |
| VI C, Eq. 3 | runner derived metrics | units per joule and throughput |
| V, Algorithm 1. Input through output layers | API/CLI, scheduler, persistence, analysis, reports | end-to-end pilot and export |
| VII, Eq. 5, H1–H4 | workload-specific factorial and matched contrasts | rank, assumptions, replication, missing cells |
| VII, IX C, Eq. 6, Fig. 3 | grouped models, persisted evaluation | disjoint groups, baseline comparison |
| IX A, Eq. 7, Table III | matched deployment deltas and reference-cell export | eligibility, empty cells |
| III objectives 4–8, VIII–IX | analysis, recommendations, dataset and report | local reproduction and selection provenance |

## Implementation evidence

| Objective | Source | Checks |
|---|---|---|
| III.1, III.5, algorithm 1 | backend/app/research/{design,controller,lease}.py, app/cli.py, routers/research.py | tests/test_controller.py, test_api.py, frontend/tests/workspace.spec.ts |
| III.2, VI.B | backend/app/benchmarks/{python,nodejs,go,rust}, app/research/workloads.py | tests/test_workloads.py covers 80 native port/worker combinations and a deliberately mismatched expected digest |
| III.3, equations 2–3 | backend/app/core/{energy_monitor,runner}.py | tests/test_controller.py, test_workloads.py; physical verification pending |
| III.4, III.6, equation 5, H1–H4 | backend/app/research/{statistics,visuals,recommend}.py | tests/test_science.py, test_positive_evidence.py |
| III.7, equation 6, Figure 3 | backend/app/ml/predictor.py | tests/test_ml.py, test_positive_evidence.py |
| III.8, equation 7, Table III | backend/app/research/{dataset,imports,reporting,print_report}.py | tests/test_api.py, test_positive_evidence.py, live browser report download |
| Table I, Table II, evaluation IX | docs/ARCHITECTURE.md, docs/EXPERIMENTAL_PROTOCOL.md, local report and optional scoped carbon calculation | actual pilot coverage plus isolated report fixtures; research collection pending |

The report can be generated on incomplete data. Missing measurements remain visible in coverage and in Table III. No repository test serves as evidence for an empirical H1–H4 conclusion.

## Acceptance workflow

| Acceptance steps | Evidence |
|---|---|
| 1–3. Launch, dashboard and capabilities | start.sh runs the loopback services. Browser acceptance exercises the actual API. CLI preflight records the installed runtimes and unavailable devices. |
| 4–9. Configure pilot, factors, deployment and preview | Quick/pilot/full JSON examples, checked imports, capability explanations and real preview counts. The full design was previewed only. |
| 10. Idle calibration | Real counter availability probe and window implementation. Positive physical calibration requires readable counters. |
| 11–14. Run, monitor, verify and persist | Final native pilot, independent oracle, slot constraints and API/browser checkpoint tests. Interrupted, failed and unavailable outcomes remain auditable. |
| 15. Matched comparison | Same-campaign treatment filters, accepted output checks, valid counts and ranges by metric. The native pilot supports performance comparison. |
| 16–17. Statistical and hypothesis evaluation | Fixture tests exercise numerical methods and matched H1–H4 contrasts. Real observations with missing energy return insufficient data. |
| 18–21. Train, evaluate and predict with or without runtime features | Complete-case test fixture exercises grouped selection, untouched holdout, model freshness, artifact loading and both inference modes. Physical validation pending. |
| 22. Recommendations | Measured summaries, compatible model fallback, resource constraints and Pareto set exercised using test-only observations. |
| 23–25. Export observations, paper outputs and reports | Native pilot package with data, verified fingerprint, 300 dpi PNG/SVG/PDF, CSV/Markdown/LaTeX tables and PDF/HTML/Markdown reports. Missing-energy figures are skipped. |
| 26. Replay | Exported manifest validation, new campaign UUID, identical fingerprint/repetition/order sequence in test_reproduce_exported_schedule. |
