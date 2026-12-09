# GREENBENCH — COMPLETE RESEARCH-GRADE PROJECT DEVELOPMENT

## 1. ROLE AND RESPONSIBILITY

Act as a senior full-stack software engineer, empirical software engineering researcher, machine learning engineer, Linux performance engineer, and software architect.

Your responsibility is to inspect, upgrade, correct, extend, test, and complete my existing university research project:

**GreenBench — An Automated Framework for Empirical Analysis and Prediction of Software Energy Consumption**

This is no longer an MVP development task.

The objective is to transform the existing functional MVP into a complete, reliable, reproducible, research-grade application suitable for:

- University project evaluation.
- Live project demonstrations.
- Empirical software engineering experiments.
- Research paper publication.
- Reusable benchmark dataset generation.
- Energy-aware software engineering decisions.

You have access to:

1. The existing GreenBench project repository.
2. The research paper `TY_sem1_paper.pdf`.
3. The existing frontend, backend, benchmarks, database, Docker infrastructure, and machine learning implementation.

Treat the research paper as the scientific specification and the existing repository as the implementation foundation.

Do not merely provide code snippets, recommendations, or an implementation plan.

Actually modify the existing project files, implement the missing functionality, install appropriate project dependencies, execute tests, resolve errors, and deliver the complete working application.

---

## 2. EXISTING PROJECT — PRESERVE AND IMPROVE

The existing project already contains:

- React and TypeScript frontend.
- FastAPI backend.
- SQLite database.
- SQLAlchemy models.
- Twenty benchmark programs.
- Native execution.
- Docker execution infrastructure.
- Intel RAPL energy monitoring.
- psutil performance monitoring.
- Background experiment execution.
- Experiment progress tracking.
- Demonstration dataset.
- Linear regression predictor.
- Dashboard, Results, Compare, Analysis, Prediction and Dataset pages.
- CSV and JSON exports.
- System information collection.

Do not unnecessarily rebuild the project from scratch.

Preserve working components and improve their architecture where required.

Before making changes:

1. Inspect the complete repository.
2. Read the research paper.
3. Understand the existing application workflow.
4. Identify incomplete implementations, bugs, scientific inconsistencies, and architectural weaknesses.
5. Create `docs/GAP_ANALYSIS.md`.
6. Create a requirement-to-implementation traceability matrix.
7. Record the initial state of the application and available tests.
8. Begin implementation immediately after the audit without waiting for further approval for ordinary project changes.

Do not delete existing user data or overwrite existing databases without a backup.

---

## 3. COMPLETE PROJECT OBJECTIVE

Implement the complete pipeline:

Experiment Configuration
→ Versioned Experiment Manifest
→ Factorial Configuration Generation
→ Host Capability Validation
→ Benchmark Preparation
→ Idle Energy Calibration
→ Warm-up
→ Randomized Trial Scheduling
→ Native or Docker Execution
→ Synchronized Energy and Performance Measurement
→ Output Correctness Verification
→ Research Dataset Persistence
→ Statistical Analysis
→ Machine Learning Training
→ Energy Prediction
→ Evidence-Based Recommendations
→ Research Report Generation

The system must work through both:

- A polished graphical web application.
- A command-line interface suitable for unattended research campaigns.

The CLI and web application must use the same backend execution and analysis services.

---

## 4. TECHNOLOGY STACK

Preserve the existing stack unless a change is necessary and justified.

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- Recharts
- Lucide React

### Backend

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Alembic
- Pydantic
- psutil

### Data science and machine learning

- NumPy
- Pandas
- SciPy
- Statsmodels
- scikit-learn
- Joblib
- Matplotlib
- Seaborn, if useful for research plots

### Execution environment

- Linux
- Python runtime
- Node.js runtime
- Go compiler
- Rust compiler and Cargo where required
- Docker
- Intel RAPL or another explicitly supported Linux powercap energy-counter interface

The primary development environment is Arch Linux.

Provide Arch Linux setup instructions and Ubuntu/Debian alternatives.

The complete core application must run locally without paid APIs, cloud subscriptions, or external AI services.

---

## 5. SCIENTIFIC EXPERIMENTAL DESIGN

Represent every benchmark configuration as:

`x = (language, workload, optimization, concurrency, deployment)`

### Languages

- Python
- Node.js
- Go
- Rust

### Workloads

- Matrix Multiplication
- Sorting
- JSON Parsing
- Cryptographic Hashing
- File Processing

### Optimization levels

Provide three nominal research optimization levels:

- O0
- O2
- O3

However, these are abstract experimental labels, not universally supported compiler flags.

Create a runtime-specific capability and optimization mapping.

For Rust, use genuine supported compiler optimization levels.

For Go, investigate supported compiler optimization controls. Do not pretend that binary stripping, trimpath, or unrelated linker options constitute O2 or O3 optimization.

For Python, distinguish normal execution, `-O`, and `-OO` accurately. Document that these primarily affect assertions, debug behavior, and docstrings rather than general numerical optimization.

For Node.js, use only meaningful, verified V8 runtime profiles. Do not invent equivalent compiler flags.

If an optimization level cannot be meaningfully represented:

- Mark it INAPPLICABLE.
- Explain the reason.
- Exclude it from unsupported statistical contrasts.
- Do not silently execute a default configuration under a different optimization label.

Store the actual flags, runtime profile, compiler version, and mapping rationale.

### Concurrency levels

- 1
- 2
- 4
- 8

Concurrency must represent actual worker behavior, not merely a configuration value.

### Deployment modes

- Native
- Docker

### Repetitions

Support:

- 1
- 3
- 5
- 10
- 20
- 30
- Validated custom repetition counts

The research profile must default to 30 repetitions.

The nominal maximum factorial design contains:

`4 × 5 × 3 × 4 × 2 = 480 configurations`

`480 × 30 = 14,400 trials`

Unsupported cells must be explicitly recorded.

Do not claim the full factorial was completed unless every applicable scheduled trial was actually attempted and its outcome recorded.

---

## 6. EXPERIMENT EXECUTION MODES

Implement four modes.

### A. Quick Benchmark

Execute a small number of selected configurations for live demonstrations.

Default repetitions: 3.

### B. Custom Experiment

Allow multiple selections across:

- Languages
- Workloads
- Optimization levels
- Concurrency levels
- Deployment modes
- Repetitions
- Workload size profiles

Automatically generate the Cartesian product of selected factors.

### C. Full Research Campaign

Generate the complete nominal factorial experiment.

Include:

- Capability checks.
- Inapplicable configuration detection.
- Randomized execution order.
- Persistent scheduling.
- Idle calibration.
- Warm-up and cooldown.
- Thermal monitoring.
- Progress tracking.
- Checkpointing.
- Pause.
- Resume.
- Cancellation.
- Failed-trial retry.
- Campaign completion summary.

Do not automatically launch a 14,400-trial campaign during development or application startup.

Require explicit confirmation before starting a long research campaign.

### D. Demo Mode

Provide a separate, deterministic synthetic dataset for demonstrations.

Clearly label all synthetic data.

Demo mode must never contaminate the real research dataset or research-trained models.

---

## 7. VERSIONED EXPERIMENT MANIFEST

Implement JSON or YAML experiment manifests.

Each manifest must contain:

- Manifest schema version.
- Campaign identifier.
- Campaign name.
- Description.
- Selected languages.
- Selected workloads.
- Optimization profiles.
- Concurrency levels.
- Deployment modes.
- Repetition count.
- Workload parameters.
- Random seed.
- Warm-up policy.
- Cooldown policy.
- Idle calibration policy.
- Timeout policy.
- Host requirements.
- Measurement boundary.
- Dataset schema version.
- Git commit identifier.
- Creation timestamp.

Support:

- Importing manifests.
- Exporting manifests.
- Validating manifests.
- Previewing configurations.
- Calculating expected trial counts.
- Detecting unsupported configurations.
- Reproducing previous campaigns.

Provide example manifests for quick, pilot, and full research experiments.

---

## 8. BENCHMARK WORKLOAD CORRECTNESS

Audit and improve all twenty existing benchmark implementations.

Each language must perform equivalent computational work using deterministic inputs.

Define a shared workload specification for every benchmark.

Use common input fixtures or precisely specified deterministic generation algorithms.

Each benchmark must return structured JSON containing:

- Workload identifier.
- Input identifier.
- Input size.
- Seed.
- Requested worker count.
- Effective worker count.
- Completed work units.
- Work-unit type.
- Bytes processed where applicable.
- Output checksum.
- Success status.
- Relevant workload metadata.

Do not trust a benchmark merely because it returns valid JSON.

### Matrix multiplication

- Use equivalent deterministic matrices.
- Define the same matrix dimensions.
- Ensure equivalent mathematical results.
- Validate output using an independent reference implementation.
- Define floating-point tolerances where necessary.
- Partition work correctly across workers.

### Sorting

- Use identical deterministic integer inputs.
- Sort the complete dataset.
- Verify sorted order.
- Verify element preservation.
- Validate output checksum.
- If parallel sorting is used, include the required merging work.

### JSON parsing

- Use identical JSON documents.
- Define whether the workload measures parsing only or serialization plus parsing.
- Use the same iteration count.
- Validate parsed content.
- Count processed bytes consistently.

### Cryptographic hashing

- Use SHA-256.
- Use identical deterministic byte inputs.
- Validate complete digests against known reference outputs.
- Ensure concurrency does not change the defined computational task.
- Use independent hashing tasks if parallel execution is required.

### File processing

- Use deterministic file contents.
- Define identical read, transformation, and write operations.
- Verify resulting file contents.
- Use isolated temporary directories.
- Clean up generated files.
- Document filesystem and cache behavior.

Do not introduce different computational workloads merely to make one language faster.

Document whether implementations use standard-library functions, idiomatic implementations, or equivalent algorithms.

Provide small, standard, and large workload profiles.

Never combine results from different workload sizes without explicit normalization or filtering.

---

## 9. REAL CONCURRENCY IMPLEMENTATION

Audit concurrency behavior across all languages and workloads.

The existing Rust hashing benchmark does not implement the configured concurrency factor. Inspect all other benchmarks for similar issues.

Use appropriate mechanisms:

- Python threads or multiprocessing, with explicit GIL-related limitations.
- Node.js worker threads.
- Go goroutines.
- Rust threads or an appropriate parallel execution library.

Document differences in concurrency models.

For Python CPU-bound workloads, distinguish thread-based concurrency from process-based parallelism. Do not silently mix these experimental treatments.

Measure or verify the effective number of workers.

Ensure worker counts do not change the total completed work.

For unsupported concurrency combinations, return INAPPLICABLE rather than silently ignoring the worker count.

Do not execute multiple independent benchmark trials simultaneously on the same measured CPU package, because package-level energy attribution would become ambiguous.

---

## 10. EXPERIMENT CONTROLLER

Implement a robust experiment controller shared by the API and CLI.

The controller must:

1. Load and validate the manifest.
2. Detect host capabilities.
3. Enumerate configurations.
4. Identify inapplicable cells.
5. Prepare benchmark inputs.
6. Compile required binaries.
7. Prepare Docker images.
8. Calibrate idle energy.
9. Generate a reproducible randomized trial schedule.
10. Perform warm-up.
11. Apply cooldown policy.
12. Execute each trial.
13. Collect synchronized metrics.
14. Validate benchmark output.
15. Persist the trial outcome.
16. Update campaign progress.
17. Continue or recover according to the failure policy.
18. Generate campaign reports.

Compilation, dependency installation, and Docker image building must occur outside the measured workload interval.

Implement content-addressed build caching based on:

- Source content.
- Compiler version.
- Compiler flags.
- Dependencies.
- Target architecture.

Prevent stale cached binaries from being reused after source changes.

Use persistent campaign state.

On application restart, reconcile interrupted trials and allow safe resumption without duplicating completed trials.

---

## 11. ENERGY MEASUREMENT ENGINE

Upgrade the existing `EnergyMonitor`.

Discover available Linux powercap domains dynamically.

Support package energy and optional DRAM energy where exposed.

Avoid double-counting overlapping energy domains.

Store domain-level measurements separately.

Read energy counters in microjoules and convert to Joules correctly.

Handle:

- Missing energy counters.
- Permission errors.
- Counter wraparound.
- Counter resets.
- Failed initial readings.
- Failed final readings.
- Unsupported hardware.
- Multiple CPU packages.
- Long-running measurements requiring intermediate counter sampling.

Never substitute zero for a failed counter reading.

Never fabricate energy values.

### Idle energy calibration

Implement multiple idle measurement windows before a research campaign.

Calculate mean idle power in watts.

Store:

- Calibration identifier.
- Calibration duration.
- Individual idle samples.
- Mean idle power.
- Standard deviation.
- Timestamp.
- Host state.

Calculate:

`raw_energy_joules = measured_counter_delta_joules`

`idle_energy_joules = idle_power_watts × duration_seconds`

`adjusted_energy_joules = raw_energy_joules - idle_energy_joules`

Retain both raw and adjusted energy.

Flag negative or otherwise invalid adjusted values as measurement-quality issues. Do not silently clamp them to zero.

Allow recalibration according to a documented policy.

### Measurement integrity

Explicitly state that RAPL measures energy for hardware domains, not exact individual-process energy.

Do not label package energy as total wall-socket electricity consumption.

Use synchronized measurement boundaries for energy and execution time.

Record whether startup, input preparation, process shutdown, and container startup are included.

Provide a consistent primary measurement boundary across all languages and deployment modes.

If energy measurement is unavailable:

- Store null energy values.
- Preserve valid performance measurements.
- Display an explanatory message.
- Exclude the record from measured-energy model training.

---

## 12. PERFORMANCE MEASUREMENT

Measure:

- Execution time in milliseconds and seconds.
- CPU time in seconds.
- Average CPU utilization.
- Peak resident memory.
- Completed work units.
- Throughput.
- Raw energy.
- Idle-adjusted energy.
- Average power.
- Energy efficiency.

Use monotonic high-resolution timing.

Measure the benchmark process and relevant child processes.

Avoid counting the same process twice.

For short-running workloads, document sampling limitations and use suitable operating-system counters where available.

For Docker workloads, obtain resource usage from appropriate container or cgroup counters rather than measuring only the Docker client process.

Unavailable metrics must be null with an explanatory status, not zero.

Store the units explicitly.

Define CPU utilization so that the user understands whether 100% represents one logical core or total machine capacity.

### Derived metrics

`average_power_watts = energy_joules / duration_seconds`

`throughput = completed_work_units / duration_seconds`

`energy_efficiency = completed_work_units / energy_joules`

Equivalently:

`energy_efficiency = throughput × duration_seconds / energy_joules`

`energy_per_work_unit = energy_joules / completed_work_units`

Only calculate derived metrics when their required inputs are valid.

Do not compare incompatible throughput units across different workload classes.

---

## 13. EXPERIMENTAL ENVIRONMENT CONTROL

Implement a research environment preflight check.

Collect:

- CPU model.
- CPU architecture.
- Physical cores.
- Logical cores.
- RAM.
- Operating system.
- Kernel version.
- CPU frequency governor.
- CPU frequency information.
- Turbo or boost state where available.
- CPU temperature where available.
- Background CPU load.
- Power source.
- Runtime versions.
- Docker version.
- Docker image identifiers.
- Filesystem information.
- Available disk space.

Implement configurable:

- Warm-up trials.
- Cooldown intervals.
- Thermal thresholds.
- Background-load warnings.
- CPU affinity where supported.
- Idle calibration.
- Randomized scheduling.

Record environmental deviations rather than hiding them.

Do not automatically modify privileged host settings, disable thermal protections, or globally drop operating-system caches.

Any optional privileged host configuration must be documented, explicitly authorized, reversible, and performed separately from the web application.

Do not run the FastAPI server as root.

---

## 14. NATIVE AND DOCKER EXECUTION

Complete and validate both execution paths.

### Native execution

- Execute predefined benchmark programs only.
- Use validated argument lists.
- Compile Go and Rust before measurement.
- Capture stdout and stderr.
- Enforce timeouts.
- Clean up child processes.
- Use isolated temporary directories.

### Docker execution

- Maintain Dockerfiles for all four languages.
- Pin runtime versions.
- Record actual image digests.
- Build images before measured trials.
- Apply consistent resource policies.
- Collect container resource metrics.
- Clean up containers after completion or cancellation.
- Disable unnecessary networking.
- Avoid privileged containers.
- Avoid mounting sensitive host directories.
- Never expose the Docker socket to benchmark containers.

Use the host measurement engine to collect package energy during container execution.

Document the difference between container resource accounting and host-level energy measurement.

Support meaningful unavailable statuses when Docker is not installed or accessible.

---

## 15. DATABASE AND RESEARCH DATASET

Preserve SQLite and introduce proper schema migrations.

Design or extend the following logical entities:

- Campaigns
- Experiment manifests
- Experiment configurations
- Scheduled trials
- Benchmark runs
- Host profiles
- Idle calibrations
- Runtime capabilities
- Model training runs
- Model artifacts
- Analysis reports

Avoid unnecessary database complexity, but retain full research provenance.

Every benchmark trial must retain:

- Unique run ID.
- Campaign ID.
- Configuration ID.
- Canonical configuration fingerprint.
- Repetition number.
- Scheduled execution order.
- Language.
- Runtime version.
- Workload.
- Workload size.
- Input seed.
- Input checksum.
- Output checksum.
- Checksum validation status.
- Optimization label.
- Actual compiler or runtime flags.
- Requested concurrency.
- Effective concurrency.
- Deployment mode.
- Docker image digest where applicable.
- Execution time.
- CPU time.
- CPU utilization.
- Peak memory.
- Completed work units.
- Work-unit type.
- Throughput.
- Throughput unit.
- Raw energy.
- Idle power.
- Idle energy.
- Adjusted energy.
- Energy domains.
- Average power.
- Energy efficiency.
- Host identifier.
- Temperature metadata.
- Calibration identifier.
- Measurement source.
- Measurement-quality flags.
- Git commit.
- Manifest version.
- Timestamp.
- Execution status.
- Error information.

Separate execution provenance from energy availability.

For example, a real benchmark may have valid CPU and timing measurements while energy is unavailable.

Use distinct states for:

- SUCCESS
- PARTIAL
- FAILED
- CANCELLED
- INTERRUPTED
- INAPPLICABLE
- UNAVAILABLE

Keep failed and invalid trials visible for auditing.

Do not include invalid trials in scientific analysis by default.

Use database constraints to prevent accidental duplicate trial records.

---

## 16. REAL DATA AND DEMO DATA SEPARATION

Maintain strict separation between:

- Real measured benchmark data.
- Real benchmark data with unavailable energy.
- Synthetic demonstration data.
- Imported datasets.

Use explicit provenance metadata.

Real-data analysis must be the default research mode.

Demo datasets must have a permanent visible label.

Do not train a scientific energy predictor on mixed real and synthetic data.

Do not calculate scientific p-values or present empirical findings from synthetic data as if they came from physical experiments.

If synthetic statistical analysis is offered, label it as an illustrative demonstration.

Do not generate fake measurements to fill missing factorial cells.

---

## 17. STATISTICAL ANALYSIS ENGINE

Replace the MVP's correlation-only analysis with a research-grade statistical analysis module.

Use SciPy and Statsmodels.

### Descriptive statistics

Calculate:

- Sample count.
- Valid trial count.
- Missing trial count.
- Mean.
- Median.
- Minimum.
- Maximum.
- Standard deviation.
- Variance.
- Interquartile range.
- Coefficient of variation.
- Confidence intervals where justified.

### Factorial analysis

For each workload, analyze energy as a function of:

- Language.
- Optimization.
- Concurrency.
- Deployment.
- Pre-specified interactions.

Use factorial ANOVA when its assumptions and design requirements are satisfied.

Include:

- Language × optimization.
- Language × deployment.
- Language × concurrency.
- Concurrency × deployment where estimable.

Use appropriate treatment of incomplete and unbalanced designs.

Do not force a statistical model onto rank-deficient or insufficient datasets.

### Assumption testing

Implement:

- Residual normality assessment.
- Shapiro–Wilk testing where appropriate.
- Residual diagnostic plots.
- Levene or Brown–Forsythe variance testing.
- Design completeness checks.

If assumptions fail, select a defensible alternative.

Support:

- Kruskal–Wallis for suitable one-factor comparisons.
- Valid permutation-based factorial analysis or another justified nonparametric factorial method.

Do not present Kruskal–Wallis as a replacement for factorial interaction testing.

### Effect sizes

Report appropriate effect sizes, including:

- Eta squared.
- Partial eta squared where appropriate.
- Epsilon squared for suitable nonparametric comparisons.

Report p-values alongside effect sizes.

Apply documented multiple-comparison corrections such as Holm correction.

### Correlation analysis

Calculate Spearman correlation between energy and execution time.

Also support exploratory correlations involving CPU, memory, and throughput.

Explain that correlation does not establish causation.

Account for repeated trials and configuration-level dependence when making inferential claims.

Use configuration-level summaries, appropriate blocking, or justified hierarchical methods where necessary.

Never claim significance from insufficient data.

---

## 18. RESEARCH HYPOTHESIS TESTING

Implement the four hypotheses defined in the research paper.

### H1 — Language effect

Programming language has a substantial effect on energy consumption for compute-bound workloads, especially matrix multiplication and hashing.

### H2 — Optimization effect

Optimization reduces energy more for Go and Rust than for Python on compute-bound workloads.

Only test contrasts that have meaningful, supported optimization mappings.

If Go's available optimization profiles do not permit the proposed contrast, mark that part of H2 as not testable under the implemented design.

### H3 — Concurrency effect

Energy consumption may have a non-monotonic relationship with concurrency.

Test the relationship across 1, 2, 4, and 8 workers.

Do not assume that increasing concurrency always improves energy efficiency.

### H4 — Docker effect

Docker may increase energy relative to native execution, with a larger effect on file processing than matrix multiplication.

Calculate matched configuration differences:

`Docker energy delta = median Docker energy - median native energy`

Use matched workload, language, optimization, concurrency, input size, and compatible host conditions.

### Hypothesis reporting

For each hypothesis display:

- Hypothesis description.
- Required data.
- Available data.
- Statistical method.
- Test statistic.
- P-value.
- Adjusted p-value where applicable.
- Effect size.
- Confidence interval where appropriate.
- Assumptions.
- Interpretation.
- Limitations.

Possible conclusions:

- Evidence supports the hypothesis.
- Evidence does not support the hypothesis.
- Insufficient data.
- Not testable under the available design.

Never hardcode expected conclusions from the literature.

---

## 19. MACHINE LEARNING ENGINE

Build a complete supervised energy prediction pipeline.

Target:

`energy_joules`

Use idle-adjusted energy as the primary research target where valid, while retaining support for clearly identified raw-energy models.

Do not mix energy target definitions within a training run.

### Model A — Configuration-only prediction

Predict energy before executing the benchmark.

Features:

- Language.
- Workload.
- Optimization.
- Concurrency.
- Deployment.
- Workload size or profile where applicable.

### Model B — Runtime-assisted prediction

Predict energy when inexpensive performance metrics are available but hardware energy counters are not.

Features:

- Language.
- Workload.
- Optimization.
- Concurrency.
- Deployment.
- Workload size.
- Execution time.
- CPU utilization.
- Memory usage.
- Throughput.

Do not use energy-derived features that leak the prediction target.

### Candidate models

Implement:

1. Mean-energy baseline.
2. Language-mean baseline.
3. Linear Regression.
4. Random Forest Regressor.
5. Gradient Boosting Regressor.

Use scikit-learn pipelines.

Properly encode categorical features.

Fit preprocessing exclusively on training folds.

Handle missing values according to documented rules.

Exclude invalid, failed, unverified, and incompatible trials.

Do not combine measurements from incompatible hosts unless host effects are explicitly modeled and validated.

---

## 20. MACHINE LEARNING VALIDATION

Correct the existing experiment-ID grouping weakness.

Generate a canonical configuration fingerprint using relevant factors, including workload size and experimental treatment.

Repeated executions of the same configuration must remain in the same validation group even when experiment IDs differ.

Implement:

- Grouped train/test splitting.
- GroupKFold.
- Nested grouped cross-validation.
- Inner-fold hyperparameter selection.
- Outer-fold generalization evaluation.
- An untouched grouped test set where sufficient data exists.

Never tune hyperparameters using the final held-out test set.

For small datasets, use a reduced defensible evaluation strategy and clearly label its limitations.

Do not train or evaluate when there are insufficient independent configuration groups.

Calculate:

- MAE.
- RMSE.
- R².
- Median absolute error.
- Sample count.
- Unique configuration count.
- Training and inference time.

Report per-workload performance where sufficient data exists.

Compare configuration-only and runtime-assisted models using the same held-out configurations.

Determine whether the configuration-only model improves upon the language-mean baseline.

Determine whether runtime features improve predictive accuracy.

Do not invent accuracy targets or guarantee high R².

Select the best model using documented validation criteria.

---

## 21. MODEL EXPLAINABILITY AND PERSISTENCE

Implement:

- Permutation feature importance.
- Suitable model-specific feature importance.
- Partial dependence plots.
- Actual versus predicted energy plots.
- Residual plots.
- Error distribution plots.
- Per-workload error summaries.
- Model comparison tables.

Explain that correlated or dependent features can complicate importance interpretation.

Persist trained models with Joblib or an appropriate local artifact format.

Store:

- Model identifier.
- Model type.
- Feature schema.
- Hyperparameters.
- Training timestamp.
- Dataset fingerprint.
- Data source.
- Energy target definition.
- Host scope.
- Validation method.
- Evaluation metrics.
- Library versions.

Only load trusted locally generated model artifacts.

Detect stale models when the underlying dataset changes.

Allow manual retraining.

Do not describe an arbitrary prediction ± MAE range as a statistical confidence interval.

Only provide calibrated prediction intervals when an appropriate validated method is implemented.

Otherwise, display held-out error metrics and a clear uncertainty disclaimer.

---

## 22. ENERGY RECOMMENDATION ENGINE

Implement evidence-based recommendations.

Allow the user to specify:

- Workload.
- Workload size.
- Allowed languages.
- Allowed deployment modes.
- Allowed optimization profiles.
- Allowed concurrency levels.
- Optional latency constraint.
- Optional memory constraint.

Compare eligible configurations using:

- Verified empirical measurements where available.
- Validated model predictions where measurements are unavailable.

Return:

- Lowest-energy eligible configuration.
- Fastest eligible configuration.
- Most memory-efficient eligible configuration.
- Highest work-per-Joule configuration.
- Energy-performance Pareto frontier.

For every recommendation display:

- Configuration.
- Energy estimate or measured summary.
- Execution time where available.
- Memory usage where available.
- Evidence source.
- Number of supporting trials.
- Uncertainty or limitations.
- Whether the configuration was measured or predicted.

Do not claim that one language is universally greener.

Recommendations must remain specific to workload, hardware, input size, and experimental conditions.

Do not fabricate latency or memory estimates for unmeasured configurations when the available model predicts only energy.

---

## 23. COMPLETE FRONTEND APPLICATION

Preserve the existing design and upgrade it into a polished scientific application.

Use a professional visual identity with:

- Sustainability-oriented green accents.
- Consistent typography.
- Clear scientific units.
- Responsive layouts.
- Accessible controls.
- Light and dark themes where practical.
- Useful loading, empty, and error states.

Organize the sidebar into logical groups.

### Overview

- Dashboard
- System Information

### Experiments

- Run Experiment
- Research Campaigns
- Benchmarks
- Results

### Research Analysis

- Compare
- Energy Analysis
- Hypothesis Testing

### Machine Learning

- Model Training
- Energy Prediction
- Recommendations

### Data and Reporting

- Dataset
- Research Reports

All pages must communicate with the actual backend.

Do not hardcode scientific chart values.

Do not create nonfunctional buttons or placeholder features.

---

## 24. DASHBOARD

Display:

- Total campaigns.
- Total configurations.
- Total attempted trials.
- Successful trials.
- Valid energy measurements.
- Failed and inapplicable trials.
- Languages tested.
- Workloads tested.
- Research coverage.
- Recent experiments.
- Active campaign progress.
- Hardware energy availability.
- Current model status.

Charts:

- Energy consumption by language.
- Execution time by language.
- Energy versus execution time.
- Energy efficiency by workload.
- Native versus Docker.
- Campaign completion.
- Dataset coverage.

Use matched configurations or explicit filters for meaningful comparisons.

Avoid misleading aggregate language rankings across incompatible workloads.

---

## 25. RUN EXPERIMENT PAGE

Provide a complete experiment configuration interface.

Allow:

- Multiple languages.
- Multiple workloads.
- Multiple optimization profiles.
- Multiple concurrency levels.
- Multiple deployment modes.
- Repetition count.
- Workload size.
- Random seed.
- Warm-up settings.
- Cooldown settings.
- Calibration settings.
- Timeout settings.

Show:

- Total nominal configurations.
- Applicable configurations.
- Inapplicable configurations.
- Total planned trials.
- Estimated duration based on measured pilot data when available.
- Runtime capability warnings.
- Hardware measurement status.

Support saving, importing, and exporting experiment manifests.

Provide a preview before execution.

---

## 26. RESEARCH CAMPAIGNS PAGE

Implement a persistent campaign management interface.

Display:

- Campaign name.
- Manifest.
- Creation time.
- Start time.
- Current state.
- Total scheduled trials.
- Completed trials.
- Successful trials.
- Failed trials.
- Inapplicable trials.
- Current configuration.
- Current execution stage.
- Elapsed time.
- Estimated remaining time where defensible.

Provide:

- Start.
- Pause.
- Resume.
- Cancel.
- Retry failed trials.
- View logs.
- View partial results.
- Export campaign.

Progress must come from real backend state.

Do not simulate progress for real experiments.

---

## 27. BENCHMARKS PAGE

Display all five workload classes and their implementations.

For each workload show:

- Description.
- Computational purpose.
- Input specification.
- Output specification.
- Work-unit definition.
- Supported languages.
- Supported optimization profiles.
- Supported concurrency levels.
- Native availability.
- Docker availability.
- Validation status.

Provide a benchmark correctness test action.

Display actual verification results.

---

## 28. RESULTS AND COMPARISON PAGES

Implement:

- Search.
- Filtering.
- Sorting.
- Pagination.
- Trial-level results.
- Configuration-level summaries.
- Campaign-level summaries.
- Detailed run inspection.

Allow filtering by:

- Campaign.
- Language.
- Workload.
- Workload size.
- Optimization.
- Concurrency.
- Deployment.
- Host.
- Data source.
- Execution status.
- Measurement validity.

Display:

- Raw energy.
- Adjusted energy.
- Execution time.
- CPU utilization.
- Memory.
- Throughput.
- Average power.
- Energy efficiency.
- Checksum status.

Support side-by-side matched configuration comparisons.

Include variability and sample counts.

Clearly warn when configurations are not directly comparable.

---

## 29. ENERGY ANALYSIS AND HYPOTHESIS PAGES

Provide interactive access to:

- Descriptive statistics.
- Energy distributions.
- Box plots.
- Violin plots where useful.
- Correlation matrices.
- Factorial ANOVA tables.
- Effect-size plots.
- Interaction plots.
- Assumption diagnostics.
- Hypothesis test results.

Allow selection of workload, campaign, host, and measurement target.

Show insufficient-data states rather than invented statistics.

Provide plain-language explanations alongside technical results.

---

## 30. MODEL TRAINING PAGE

Allow the user to choose:

- Configuration-only or runtime-assisted model.
- Eligible research dataset.
- Energy target.
- Candidate model.
- Validation settings.
- Random seed.

Show:

- Training status.
- Dataset size.
- Independent configuration count.
- Validation strategy.
- Model comparison.
- MAE.
- RMSE.
- R².
- Feature importance.
- Residual analysis.
- Training timestamp.
- Model freshness.

Allow retraining and selecting a validated model for inference.

---

## 31. ENERGY PREDICTION PAGE

Provide two prediction modes.

### Predict before execution

Require only configuration features.

### Predict using runtime metrics

Require configuration and measured performance features.

Provide:

- Predicted energy in Joules.
- Selected model.
- Model validation metrics.
- Data source.
- Energy target definition.
- Relevant host scope.
- Known limitations.
- Out-of-distribution warnings.

Allow comparing multiple candidate configurations.

Warn when the requested configuration falls outside supported training coverage.

Display:

“Prediction is an estimate based on the available benchmark dataset and its experimental conditions.”

Do not present predictions as physical measurements.

---

## 32. DATASET PAGE

Provide:

- Trial-level records.
- Filtering.
- Pagination.
- Column selection.
- Dataset summary.
- Missing-value summary.
- Data provenance.
- Measurement-quality flags.
- Dataset validation.

Export:

- CSV.
- JSON.
- Parquet where supported.

Provide a research dataset package containing:

- Benchmark records.
- Experiment manifest.
- Host metadata.
- Calibration records.
- Data dictionary.
- Schema version.
- Dataset fingerprint.
- License information or documented licensing requirements.
- Reproduction instructions.

Do not publish datasets externally without explicit user authorization.

Exclude unnecessary personal information, usernames, sensitive paths, and machine identifiers from public-export profiles.

---

## 33. PUBLICATION-READY RESEARCH GRAPHS

Generate research figures from actual selected datasets.

Required figures:

1. Median energy consumption by language and workload.
2. Execution time by language and workload.
3. CPU utilization comparison.
4. Peak memory comparison.
5. Throughput comparison.
6. Energy versus execution time scatter plot.
7. Energy efficiency comparison.
8. Energy consumption versus concurrency.
9. Optimization impact by language.
10. Native versus Docker energy comparison.
11. Matched Docker energy overhead.
12. Energy distribution box plots.
13. Language × optimization interaction plot.
14. Language × deployment interaction plot.
15. Correlation heatmap.
16. Statistical effect-size plot.
17. Actual versus predicted energy.
18. ML model MAE comparison.
19. ML model RMSE comparison.
20. ML model R² comparison.
21. Feature importance.
22. Partial dependence plots.
23. Prediction residual distribution.
24. Energy-performance Pareto frontier.
25. Factorial dataset coverage heatmap.

Generate plots only when the required data exists.

Export figures in:

- PNG at publication-quality resolution.
- SVG.
- PDF.

Use readable labels, consistent units, legends, accessible colors, and meaningful uncertainty indicators.

Every exported figure must retain its data source, filtering criteria, and relevant sample counts through metadata or accompanying captions.

---

## 34. RESEARCH PAPER TABLE GENERATION

Generate publication-ready tables.

Required tables:

1. Experimental factors and levels.
2. Hardware and software environment.
3. Runtime capability matrix.
4. Benchmark workload specifications.
5. Dataset completeness.
6. Median energy by language and workload.
7. Execution time comparison.
8. CPU and memory comparison.
9. Native versus Docker differences.
10. Optimization effects.
11. Concurrency effects.
12. Factorial ANOVA results.
13. Statistical effect sizes.
14. Hypothesis testing summary.
15. ML model performance.
16. Configuration-only versus runtime-assisted model comparison.
17. Failed and excluded trial summary.

Reproduce the reference-cell energy table from the research paper using:

- O2 or a justified runtime equivalent.
- Concurrency = 1.
- Native deployment.
- Median measured energy.

If no valid equivalent exists, mark the corresponding cell unavailable or inapplicable.

Do not fill missing table cells with fabricated values.

Export tables in CSV, Markdown, and LaTeX.

---

## 35. RESEARCH REPORT GENERATOR

Implement an automated report generator.

Generate a report containing:

- Experiment objective.
- Experimental methodology.
- Manifest summary.
- Hardware and software environment.
- Measurement protocol.
- Dataset completeness.
- Excluded trials and reasons.
- Descriptive statistics.
- Comparative analysis.
- Statistical test results.
- Hypothesis interpretations.
- ML methodology.
- Model evaluation.
- Energy recommendations.
- Threats to validity.
- Reproducibility information.
- Sustainability discussion.

Support HTML and Markdown reports, and PDF where a reliable local export dependency is available.

Generate all numerical statements from actual analysis outputs.

Do not generate unsupported scientific conclusions.

Distinguish measured findings from expected findings and illustrative demo results.

Do not automatically rewrite the original research paper or invent references.

---

## 36. SUSTAINABILITY ANALYSIS

Align the project with:

- SDG 7 — Affordable and Clean Energy.
- SDG 9 — Industry, Innovation and Infrastructure.
- SDG 12 — Responsible Consumption and Production.
- SDG 13 — Climate Action.

Optionally provide operational carbon estimates when the user supplies an explicit electricity carbon-intensity factor.

Calculate:

`energy_kWh = energy_joules / 3,600,000`

`operational_carbon_gCO2e = energy_kWh × carbon_intensity_gCO2e_per_kWh`

Clearly label the carbon-intensity source and assumption.

Do not claim a complete Software Carbon Intensity score unless all required components, including embodied emissions and functional-unit normalization, are available.

Do not equate RAPL package energy with whole-system carbon emissions.

---

## 37. API REQUIREMENTS

Preserve existing API endpoints where practical.

Extend the API to support:

### System

- `GET /api/health`
- `GET /api/system-info`
- `GET /api/system/capabilities`
- `GET /api/system/preflight`

### Campaigns

- `POST /api/campaigns`
- `GET /api/campaigns`
- `GET /api/campaigns/{id}`
- `POST /api/campaigns/{id}/start`
- `POST /api/campaigns/{id}/pause`
- `POST /api/campaigns/{id}/resume`
- `POST /api/campaigns/{id}/cancel`
- `POST /api/campaigns/{id}/retry`
- `GET /api/campaigns/{id}/progress`
- `GET /api/campaigns/{id}/manifest`

### Experiments and benchmarks

- `POST /api/experiments`
- `GET /api/experiments`
- `GET /api/experiments/{id}`
- `POST /api/experiments/{id}/run`
- `GET /api/benchmarks`
- `POST /api/benchmarks/validate`

### Measurement

- `POST /api/calibrations`
- `GET /api/calibrations`
- `GET /api/measurement/status`

### Results and analysis

- `GET /api/dashboard`
- `GET /api/results`
- `GET /api/results/compare`
- `GET /api/statistics`
- `POST /api/analysis/factorial`
- `POST /api/analysis/hypotheses`
- `GET /api/analysis/coverage`

### Machine learning

- `POST /api/predictions/train`
- `POST /api/predictions/predict`
- `GET /api/models`
- `GET /api/models/{id}`
- `GET /api/models/{id}/evaluation`
- `GET /api/models/{id}/importance`

### Recommendations

- `POST /api/recommendations`

### Dataset and reporting

- `GET /api/dataset`
- `GET /api/dataset/export/csv`
- `GET /api/dataset/export/json`
- `POST /api/reports/generate`
- `GET /api/reports`
- `GET /api/reports/{id}`

Adapt endpoint details where necessary to maintain a coherent API.

Document any deviations.

Use validated Pydantic request and response schemas.

Enable Swagger documentation at `/docs`.

Ensure the frontend API client matches the backend contract.

---

## 38. COMMAND-LINE INTERFACE

Provide a unified CLI for researchers.

Support commands equivalent to:

```bash
python -m app.cli doctor
python -m app.cli benchmarks validate
python -m app.cli calibrate
python -m app.cli campaign preview --manifest manifests/pilot.yaml
python -m app.cli campaign run --manifest manifests/pilot.yaml
python -m app.cli campaign status --id CAMPAIGN_ID
python -m app.cli campaign resume --id CAMPAIGN_ID
python -m app.cli analyze --campaign CAMPAIGN_ID
python -m app.cli train --campaign CAMPAIGN_ID
python -m app.cli export --campaign CAMPAIGN_ID
python -m app.cli report --campaign CAMPAIGN_ID
```

These commands must invoke real backend services.

Do not implement a second independent execution pipeline.

Provide useful exit codes, logs, and error messages.

---

## 39. RECOMMENDED PROJECT STRUCTURE

Extend the existing monorepo toward the following organization:

```text
greenbench/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── utils/
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── cli.py
│   │   ├── core/
│   │   ├── database/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── campaigns/
│   │   ├── measurement/
│   │   ├── benchmarks/
│   │   │   ├── python/
│   │   │   ├── nodejs/
│   │   │   ├── go/
│   │   │   └── rust/
│   │   ├── docker/
│   │   ├── statistics/
│   │   ├── ml/
│   │   ├── reporting/
│   │   └── seeds/
│   ├── migrations/
│   ├── tests/
│   └── requirements.txt
├── manifests/
│   ├── quick.yaml
│   ├── pilot.yaml
│   └── full_research.yaml
├── scripts/
├── docs/
├── artifacts/
│   ├── figures/
│   ├── tables/
│   ├── reports/
│   └── models/
├── start.sh
├── .env.example
├── .gitignore
└── README.md
```

Do not reorganize working code merely to match this proposed tree.

Prefer coherent incremental refactoring over unnecessary rewrites.

---

## 40. SECURITY AND RELIABILITY

Implement:

- Strict configuration validation.
- Whitelisted benchmark commands.
- Safe subprocess argument handling.
- No arbitrary shell command execution.
- No user-uploaded executable benchmark code.
- Bounded workload sizes.
- Configurable execution timeouts.
- Safe temporary directories.
- Process-tree cleanup.
- Container cleanup.
- Disk-space checks.
- Database transaction handling.
- Duplicate-trial prevention.
- Persistent job recovery.
- Controlled experiment concurrency.
- Local-only server binding by default.
- Restricted CORS configuration.
- Meaningful error reporting.

Do not expose the benchmark execution API publicly without appropriate authentication and access controls.

Do not introduce hardcoded secrets.

Do not perform destructive system changes.

---

## 41. TESTING REQUIREMENTS

Create automated tests using pytest and appropriate frontend testing tools.

### Unit tests

Test:

- Manifest validation.
- Factorial generation.
- Configuration fingerprints.
- Runtime capability mapping.
- Counter wraparound.
- Failed RAPL readings.
- Idle-energy subtraction.
- Derived metrics.
- Unit conversion.
- Checksum validation.
- Dataset filtering.
- Data-source isolation.
- Statistical calculations.
- Grouped ML splitting.
- Model feature validation.

### Integration tests

Test:

- Database migrations.
- Experiment creation.
- Native benchmark execution.
- Campaign scheduling.
- Progress tracking.
- Cancellation.
- Resume behavior.
- Failure recovery.
- Dataset export.
- Analysis endpoints.
- ML training.
- Prediction endpoints.
- Report generation.

### Benchmark correctness tests

Verify all twenty workload implementations.

Test supported worker counts.

Confirm equivalent outputs across languages.

Confirm that worker count does not alter the completed computational task.

### Scientific integrity tests

Verify:

- Demo data never enters real-data training.
- Missing energy is not replaced by zero.
- Failed checksum trials are excluded.
- Repeated configurations cannot leak across validation folds.
- Unsupported optimization levels are not silently executed.
- Incompatible workload units are not aggregated.
- Statistical analysis refuses insufficient datasets.

### Frontend tests

Verify:

- Navigation.
- Form validation.
- Loading states.
- Empty states.
- Error states.
- Campaign progress.
- Filtering.
- Export actions.
- Model training.
- Prediction.

Run the frontend production build.

Fix TypeScript, build, runtime, and API integration errors.

Hardware-dependent tests may be skipped only with explicit reasons.

Mocked RAPL tests validate software logic, not physical measurement accuracy.

---

## 42. SETUP AND DEVELOPER EXPERIENCE

Provide straightforward setup and startup scripts.

Support Arch Linux as the primary environment.

Document installation of:

- Python.
- Node.js.
- Go.
- Rust.
- Docker.
- Required Python dependencies.
- Required frontend dependencies.

Use a Python virtual environment.

Do not install project Python packages into the system Python environment.

Provide:

- `scripts/setup.sh`
- `scripts/doctor.sh`
- `scripts/test.sh`
- `start.sh`

The setup script must check dependencies and explain missing prerequisites.

System package installation or privileged configuration must require explicit authorization.

The startup script should launch the backend and frontend cleanly and handle shutdown.

Use pinned or reproducibly resolved dependencies.

Provide an `.env.example` with documented configuration options.

---

## 43. DOCUMENTATION

Create or update:

### README.md

Include:

- Project overview.
- Research objectives.
- Architecture.
- Features.
- Technology stack.
- Arch Linux setup.
- Ubuntu/Debian setup.
- Quick-start instructions.
- Native benchmark instructions.
- Docker instructions.
- Research campaign instructions.
- Demo mode.
- Energy measurement requirements.
- API documentation.
- Database structure.
- Machine learning methodology.
- Testing instructions.
- Known limitations.

### Additional documentation

Create:

- `docs/GAP_ANALYSIS.md`
- `docs/ARCHITECTURE.md`
- `docs/EXPERIMENTAL_PROTOCOL.md`
- `docs/BENCHMARK_SPECIFICATION.md`
- `docs/ENERGY_MEASUREMENT.md`
- `docs/STATISTICAL_METHODOLOGY.md`
- `docs/ML_METHODOLOGY.md`
- `docs/DATA_DICTIONARY.md`
- `docs/REPRODUCIBILITY.md`
- `docs/RESEARCH_PAPER_MAPPING.md`
- `docs/USER_GUIDE.md`
- `docs/TEST_REPORT.md`
- `docs/KNOWN_LIMITATIONS.md`

The research paper mapping must connect each paper objective, architectural layer, experimental factor, hypothesis, equation, and evaluation requirement to the implemented files and tests.

---

## 44. RESEARCH INTEGRITY — NON-NEGOTIABLE

Never fabricate:

- Energy measurements.
- Benchmark results.
- Hardware capabilities.
- Statistical significance.
- P-values.
- Effect sizes.
- ML accuracy.
- Confidence intervals.
- Dataset completeness.
- Test results.
- Research conclusions.

Never present synthetic data as measured data.

Never claim that the full research campaign has completed unless it actually has.

Never claim Docker execution works unless tested or explicitly identify it as unverified.

Never claim RAPL measurement is physically validated based solely on mocked tests.

Never force results to agree with the research hypotheses or previous publications.

Never claim publication readiness merely because the application builds.

The research paper currently specifies an evaluation protocol and an unfilled comparative energy table.

The software must generate the real evidence needed to complete that table.

---

## 45. IMPLEMENTATION PRIORITIES

Complete the project in the following order.

### Phase 1 — Audit and correctness

- Repository inspection.
- Research paper mapping.
- Existing bug fixes.
- Dependency validation.
- Benchmark correctness.
- Optimization mapping.
- Concurrency verification.
- Database migrations.

### Phase 2 — Research execution engine

- Experiment manifests.
- Factorial scheduling.
- Campaign persistence.
- Native execution.
- Docker execution.
- Calibration.
- Synchronized measurements.
- Output validation.
- Reproducibility metadata.

### Phase 3 — Scientific analysis

- Dataset quality checks.
- Descriptive statistics.
- Factorial analysis.
- Effect sizes.
- Hypothesis testing.
- Research graphs and tables.

### Phase 4 — Machine learning

- Configuration-only predictor.
- Runtime-assisted predictor.
- Baseline models.
- Random Forest.
- Gradient Boosting.
- Nested grouped validation.
- Explainability.
- Model persistence.

### Phase 5 — Complete application

- Frontend integration.
- Campaign management.
- Analysis interfaces.
- Model training.
- Prediction.
- Recommendations.
- Research reporting.

### Phase 6 — Verification and delivery

- Automated tests.
- Native smoke tests.
- Docker smoke tests where available.
- Physical RAPL pilot where available.
- Frontend production build.
- End-to-end testing.
- Documentation.
- Final implementation report.

Do not stop after producing a plan.

Implement each phase and continue until the complete software scope is delivered or a genuine external blocker prevents further progress.

---

## 46. ACCEPTANCE CRITERIA

The final project must demonstrate the following workflow.

1. Launch GreenBench.
2. Open the dashboard.
3. Inspect host capabilities.
4. Configure a pilot campaign.
5. Select all four languages.
6. Select supported workloads and optimization profiles.
7. Select concurrency levels.
8. Select native and Docker deployment where available.
9. Preview the factorial configurations.
10. Calibrate idle energy where supported.
11. Execute the campaign.
12. Display actual progress.
13. Verify benchmark outputs.
14. Persist successful and failed trial outcomes.
15. Compare measured configurations.
16. Perform statistical analysis when sufficient data exists.
17. Evaluate the research hypotheses.
18. Train eligible prediction models.
19. Compare model evaluation results.
20. Predict energy before execution.
21. Predict energy using runtime metrics.
22. Generate evidence-based recommendations.
23. Export the research dataset.
24. Generate publication-ready figures and tables.
25. Generate a research report.
26. Reproduce the campaign using its exported manifest.

The application must also remain usable on systems without Docker or RAPL.

Unavailable hardware features must produce clear limitations rather than fabricated results.

---

## 47. OUT OF SCOPE

Do not spend development time implementing the research paper's future extensions unless all core requirements are completed.

Exclude:

- Additional programming languages.
- Cloud benchmarking.
- Distributed multi-machine benchmarking.
- ARM versus x86 comparative studies.
- IDE plugins.
- Kubernetes deployment.
- CI/CD energy-budget enforcement.
- Online learning.
- External paid AI APIs.

Maintain architectural extensibility without implementing unnecessary features.

---

## 48. AUTONOMOUS DEVELOPMENT INSTRUCTIONS

Work directly in the existing workspace.

Use available terminal and file-editing capabilities.

Inspect existing files before modifying them.

Make incremental changes.

Run tests after meaningful changes.

Resolve errors instead of merely documenting avoidable implementation problems.

Do not ask for approval for ordinary local source-code modifications.

Ask for approval before privileged system changes, destructive operations, external publication, or expensive long-running research campaigns.

If a dependency or hardware capability is unavailable:

1. Record the blocker.
2. Implement the supported software path.
3. Test with appropriate fixtures or mocks.
4. Provide exact instructions for real-environment verification.
5. Continue completing unrelated features.

Do not mark unverified functionality as tested.

Keep a development checklist in `docs/IMPLEMENTATION_STATUS.md`.

---

## 49. FINAL DELIVERY

At the end, provide:

1. Summary of the completed project.
2. List of major files created or modified.
3. Research paper requirement coverage.
4. Implemented features.
5. Bugs corrected.
6. Benchmark correctness test results.
7. Backend test results.
8. Frontend test and build results.
9. Actual native execution results.
10. Docker verification status.
11. RAPL verification status.
12. Statistical analysis verification.
13. Machine learning validation verification.
14. Remaining hardware or environmental blockers.
15. Exact setup commands.
16. Exact application startup commands.
17. Exact pilot campaign commands.
18. Exact full research campaign commands.
19. Instructions for generating the final research dataset.
20. Instructions for generating research paper figures and tables.

Clearly distinguish:

- Implemented and tested.
- Implemented but hardware verification pending.
- Blocked by unavailable prerequisites.
- Research data collection pending.

The final deliverable must be a working research-grade GreenBench application, not merely a design document, prototype interface, or collection of disconnected scripts.

Begin by inspecting the existing repository and research paper, then immediately proceed with implementation.
