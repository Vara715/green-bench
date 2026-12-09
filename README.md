# GreenBench

GreenBench measures the time, resources and package energy required to complete deterministic workloads in Python, Node.js, Go and Rust. It implements the experimental protocol in the [project paper](references/TY_sem1_paper.pdf). The paper's reference-cell table is filled only from eligible measurements. Dashboard, CLI, exports, statistical tests and prediction models use the same versioned trial records.

## Quick start

Use an unprivileged Linux account, Python **3.12 or newer**, Node 20.19+ (20.x) or 22.12+, npm and Git. Go and Rust enable their native benchmark ports. The complete application works locally with unavailable energy or Docker reported explicitly. Research evidence and synthetic demo observations have separate views.

**Arch Linux.** If the system prerequisites are missing, the machine administrator can install them with the following package command. System installation and daemon configuration are separate from project setup.

```bash
sudo pacman -S --needed python python-pip nodejs npm go rust docker git
```

**Ubuntu/Debian.** On releases that provide the required Python and Node versions, the corresponding packages are:

```bash
sudo apt install python3 python3-venv python3-pip nodejs npm golang-go rustc cargo docker.io git
```

Older distribution releases may need newer user-installed runtimes. Set `GREENBENCH_PYTHON` to the appropriate interpreter. The verified environment used Python 3.14.10. Project installation creates only a local virtual environment and frontend dependencies.

```bash
./scripts/setup.sh
./scripts/doctor.sh
./start.sh
```

Open [the local dashboard](http://127.0.0.1:5173) and [interactive API documentation](http://127.0.0.1:8000/docs). Stop both servers with Ctrl+C. The servers bind to loopback. Local model artifacts and SQLite databases must be trusted. Example configuration variables are in [.env.example](.env.example).

## Native pilot and CLI

From the repository root:

```bash
source .venv/bin/activate
cd backend
python -m app.cli doctor
python -m app.cli benchmarks validate
python -m app.cli campaign preview --manifest ../manifests/pilot.json
python -m app.cli campaign run --manifest ../manifests/pilot.json
```

Validation covers five small workloads in all four languages at 1, 2, 4 and 8 workers. The pilot schedules forty native trials, one repetition in each selected cell. It prints its campaign ID on stderr and the final summary as JSON on stdout. Use `../manifests/quick.json` for three repetitions of one sorting treatment. The Run Experiment page can import either manifest, preview the factorial and save a campaign for explicit start. See the [user guide](docs/USER_GUIDE.md) for filters, pause/resume, prediction and reporting.

## Hardware and Docker

The measurement engine reads package and optional DRAM counters through Linux powercap. Package joules include background processes. Energy remains null when package readings fail. Idle calibration keeps individual windows, mean power, standard deviation and host conditions.

```bash
# From backend with the project environment active
python -m app.cli calibrate --windows 3 --seconds 2
```

For the Docker treatment, a local manager must provide an accessible Docker daemon. Select Docker in the configurator or set the manifest's `deployments` to `["Native","Docker"]`. Build and inspect run before measurement. Only the fixture file is mounted read-only. The workload runs as a nonroot user with networking disabled and dropped capabilities. Host RAPL and in-container cgroup metrics have different scopes. See [measurement details](docs/ENERGY_MEASUREMENT.md) and the [hardware verification procedure](docs/KNOWN_LIMITATIONS.md).

## Research campaign and exports

Run these commands from `backend` in the project environment. Preview is safe and performs no trials. **The command with `--confirm` starts the long campaign.** The shipped full manifest requires readable energy counters. Its nominal design has 480 cells and 14,400 slots. Eighty cells have unsupported optimization levels, leaving 12,000 applicable slots before host checks.

```bash
python -m app.cli campaign preview --manifest ../manifests/full_research.json
# Run only after approving the long measurement session on the intended host
python -m app.cli campaign run --manifest ../manifests/full_research.json --confirm
```

Set `CAMPAIGN_ID` to an ID printed by the runner or shown in Research campaigns.

```bash
python -m app.cli campaign status --id "$CAMPAIGN_ID"
python -m app.cli analyze --campaign "$CAMPAIGN_ID" --size standard
python -m app.cli train --campaign "$CAMPAIGN_ID"
python -m app.cli export --campaign "$CAMPAIGN_ID" --output "../exports/$CAMPAIGN_ID"
python -m app.cli report --campaign "$CAMPAIGN_ID" --size standard
```

For the small pilot, use `--size small`. The report command prints its archive path. The ZIP contains the manifest, public-profile records, host, calibration, fingerprint, data dictionary, reproduction instructions, Markdown, HTML and PDF reports, applicable PNG/SVG/PDF figures and CSV/Markdown/LaTeX tables. An unavailable Table III cell remains labeled unavailable. Optional Parquet requires a compatible `pyarrow` installation in the virtual environment. The Dataset page imports external JSON as a separate provenance class. Publication and licensing decisions stay with the dataset owner.

## Implementation

| Layer | Main files | Role |
|---|---|---|
| Interface | frontend/src, backend/app/cli.py, backend/app/routers/research.py | React/TypeScript, Vite, Tailwind, Recharts, FastAPI and a shared unattended CLI |
| Inputs and schedule | backend/app/research/design.py, controller.py, workloads.py | Versioned manifests, capability matrix, seeded fixtures, durable randomized slots |
| Execution and measurement | backend/app/core/runner.py, energy_monitor.py, backend/app/benchmarks, backend/app/docker | Twenty ports, native builds, container images, synchronized readings and output verification |
| Storage | backend/app/database, backend/migrations | SQLite, SQLAlchemy and Alembic. Campaigns contain configurations, scheduled trials point to attempts, with linked calibration and artifact metadata |
| Analysis | backend/app/research/statistics.py, recommend.py, reporting.py | Stratified statistics, assumptions, H1–H4, matched comparisons, recommendations and artifacts |
| Prediction | backend/app/ml/predictor.py | Configuration-only and runtime-assisted models, grouped folds, two baselines, linear and tree candidates, local model provenance |

Fresh installs default to research mode. The **Demo data** selector shows a deterministic synthetic dashboard and rows, labeled throughout. Historical MVP measurements remain available using the Legacy dataset source. The research training service reads exclusively from verified scheduled trials.

## Tests and verification

```bash
./scripts/test.sh
```

The suite creates temporary databases, exercises all available native toolchains and builds the frontend. Browser tests use a temporary local API and Vite server on ports 18631 and 5173. Stop the normal development server first. Set `GREENBENCH_BROWSER` to a compatible installed Chromium executable, or install Playwright Chromium with `cd frontend && npx playwright install chromium`. The default also detects Arch's Brave executable.

Read the [test report](docs/TEST_REPORT.md), [implementation checklist](docs/IMPLEMENTATION_STATUS.md), [paper mapping](docs/RESEARCH_PAPER_MAPPING.md) and [known limitations](docs/KNOWN_LIMITATIONS.md) for verification status. Additional protocol details cover [benchmark definitions](docs/BENCHMARK_SPECIFICATION.md), [statistical methods](docs/STATISTICAL_METHODOLOGY.md), [model validation](docs/ML_METHODOLOGY.md) and [reproduction](docs/REPRODUCIBILITY.md).
