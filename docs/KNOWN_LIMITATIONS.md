# Known limitations and outstanding empirical work

| Verification item | Observed limitation | How to verify on the research host |
|---|---|---|
| Physical powercap energy | Package energy_uj existed on the development host and was unreadable to the unprivileged process. The native pilot therefore had null energy on every row. | Arrange narrowly scoped counter read access through the host administrator. Run scripts/doctor.sh, calibrate, and repeat the small pilot. Inspect per-domain deltas, raw/idle/adjusted values and quality flags. An external meter is needed for physical accuracy claims. |
| Docker | Docker CLI was present. Inside the sandbox the socket was inaccessible, and an independent unprivileged daemon check outside reported no daemon socket. | On a host with accessible Docker, preview and execute a small native/Docker manifest. Check actual image IDs, matching output checksums, cgroup metrics, cancellation cleanup and host counters. |
| Full factorial and Table III | No full campaign or measured-energy reference table was collected during development. | Run an approved pilot, then the confirmed full manifest after conditions are stable. Generate the report with a single size and review missing cells. |
| Empirical prediction and inference | Numerical software paths were tested with isolated fixtures. Actual generalization, significance, language rankings and energy savings require independent measured configurations. | Use a measured dataset, inspect exclusion counts and host scope, paired comparisons, held-out groups and residuals before interpretation. |

RAPL wrap and reset discrimination is heuristic near counter boundaries. CPU sampling can miss individual worker peaks. Mem-peak and native RSS have different accounting semantics. File processing uses buffered I/O. Use one measurement account per host, keep unrelated workloads idle and avoid overlapping model training or plotting with trials. The OS lock serializes GreenBench measurement processes for one local account, including different data directories.

The locked software stack targets Linux. Runtime profiles are nominal and implementation-specific. Model importance can reflect correlated features. Small-group CV lacks an untouched holdout. H3's directional trough contrast tests a prespecified subset of nonmonotonic shapes. Rank-deficient factorial models and missing matched cells yield explicit limitations.

Report archives and generated models are local by default. Free-text manifest descriptions and supplied carbon-intensity source labels are user-authored; review them before sharing. The repository's ignore rules exclude private prompts, credentials, databases, backups, caches, models, browser artifacts and default export directories.
