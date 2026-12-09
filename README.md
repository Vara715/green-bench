# GreenBench — Automated Framework for Empirical Analysis and Prediction of Software Energy Consumption

MVP: Configure → Execute → Measure → Store → Analyze → Compare → Predict.

## Architecture
```
frontend/ (React + TS + Vite + Tailwind + Recharts)  --HTTP/JSON-->  backend/ (FastAPI)
                                                                      ├─ app/core/runner.py      predefined benchmark execution (subprocess)
                                                                      ├─ app/core/energy_monitor.py  Intel RAPL abstraction
                                                                      ├─ app/core/jobs.py       background execution + real progress
                                                                      ├─ app/ml/predictor.py    scikit-learn baseline
                                                                      ├─ app/benchmarks/{python,nodejs,go,rust}/  5 workloads each
                                                                      ├─ app/docker/            Dockerfiles for Docker deployment mode
                                                                      └─ SQLite (app/data/greenbench.db)
```
Only the predefined programs can be executed; workload, language, deployment, optimization and concurrency are validated against whitelists and commands are argument lists (no shell).

## Setup
```
# backend (Python 3.10+)
cd backend && pip install -r requirements.txt
python -m uvicorn app.main:app --port 8000        # Swagger UI: http://127.0.0.1:8000/docs

# frontend (Node 18+)
cd frontend && npm install && npm run dev          # http://localhost:5173
```
Optional runtimes: Node.js, Go (`go`), Rust (`rustc`), Docker. Missing ones produce status UNAVAILABLE, never a crash.

## Running benchmarks
Use **Run Experiment** in the UI (or `POST /api/experiments` then `POST /api/experiments/{id}/run`). Experiments run one at a time in a background thread; `GET /api/experiments/{id}` reports the real `stage` (PREPARING, EXECUTING, COLLECTING, SAVING, ANALYZING, DONE) and `completed_runs`.
Go and Rust are compiled once (cached in `app/data/bin_*`), so compile time is not measured.

Optimization profiles: Default = plain toolchain defaults (`rustc` without -O, `go build`, `python`, `node`). Optimized = `rustc -C opt-level=3`, `go build -trimpath -ldflags "-s -w"`, `python -O`, `node --max-semi-space-size=64`. Go's compiler optimizes by default and `python -O` only strips asserts, so differences there are small.
Concurrency: threads (Python: GIL-limited), worker threads/goroutines elsewhere.

## Measurement
- Time: `time.perf_counter()` around the whole process (includes process start-up).
- CPU: psutil process CPU time / wall time × 100 (100% = one core). Sampled every 10 ms, so very short runs can be slightly under-reported.
- Memory: peak resident set size (VmHWM on Linux via psutil sampling).
- Throughput: MB/s for byte-oriented workloads (JSON, hashing, file), operations/s otherwise (matrix, sorting). Units differ between workloads, so compare throughput only within one workload.
- Docker: CPU/memory are read from the container's cgroup v2 counters; if unavailable they are stored as 0 with a note.

## Energy measurement requirements
Real energy needs Linux with Intel RAPL readable (`/sys/class/powercap/intel-rapl*/energy_uj`; usually needs root or `chmod a+r`). Values are socket-wide package energy, so background activity is included. Without RAPL the value is NULL and the UI says "Hardware energy measurement unavailable on this system." Nothing is estimated.
Data labels: **REAL MEASUREMENT**, **DEMO DATA**, **UNAVAILABLE**.

## Demo mode
On first start ~300 seeded runs are generated (all languages, workloads, several configurations) and labelled **DEMO DATA**. They come from a synthetic generator, not from hardware. The header switch selects Live / Demo data / All (mixed) for the dashboard, comparison, analysis and prediction pages; the Results and Dataset pages show everything with per-row labels.

## API
`GET /api/health, /api/dashboard, /api/experiments, /api/experiments/{id}, /api/results, /api/results/compare, /api/statistics, /api/dataset, /api/dataset/export/csv, /api/dataset/export/json, /api/system-info`
`POST /api/experiments, /api/experiments/{id}/run, /api/predictions/train, /api/predictions/predict`
Aggregating endpoints accept `data_source` = ALL | LIVE | DEMO DATA. Swagger: `/docs`.

## Database
- `experiments`: id, workload, language, deployment, optimization, concurrency, repetitions, status, created_at, system_info_snapshot, stage, completed_runs, error_message
- `benchmark_runs`: id, experiment_id, run_number, execution_time_ms, energy_joules, energy_available, data_source, cpu_percent, memory_mb, throughput, status, error_message, created_at

## ML pipeline
One-hot categorical features (language, workload, deployment, optimization) + numeric (concurrency, time, CPU, memory, throughput) → StandardScaler → LinearRegression; target `energy_joules`. Reported MAE/RMSE/R² are 5-fold GroupKFold cross-validation (grouped by experiment, so repetitions never leak between folds). With fewer than 10 samples with energy the model is not trained; fewer than 100 is flagged as a prototype. Models trained on demo data only describe the synthetic generator. Note that execution time and throughput are strong predictors of energy but are only known after running a benchmark.

## Statistics
Pearson r with scipy's two-sided p-value (n shown). Runs of one configuration are not independent and workloads have different scales, so p-values are exploratory; correlation is not causation, and nothing here shows any language is generally more energy efficient.

## Known limitations
- Energy is only real on RAPL-capable Linux; RAPL is not per-process.
- Docker mode is implemented but was not tested in the development sandbox (no Docker there).
- Results depend on the machine, load and toolchain versions; 3 repetitions give only a rough spread.
- Benchmarks are small MVP-sized workloads; Rust "Default" is unoptimized by design.

## Future scope
More workloads/languages, idle-baseline subtraction, per-process energy attribution, proper statistical tests across configurations, richer models.
