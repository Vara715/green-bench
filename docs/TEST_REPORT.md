# GreenBench verification

## Local pilot

The final verification run used manifests/pilot.json, a fresh isolated database and the real CLI. Campaign a156a381-8596-449c-8432-d3112d97343e scheduled five workloads at one and two workers in Python, Node.js, Go and Rust, native deployment, O2, small inputs and one repetition per cell.

| Observation | Recorded value |
|---|---|
| Scheduled / attempted | 40 / 40 |
| Independently verified outputs | 40 |
| Verified trials per language | 10 each |
| Measured elapsed-time range | 2.917–72.742 ms |
| Valid package energy readings | 0 |
| Final outcomes | 40 PARTIAL, all with unavailable energy |
| Exported evidence | 21 performance/coverage figures and 15 tables |
| Exported records SHA-256 | 2d816b1c54693db6810711faf594419d646b2bf92e21bce2e2ef17ed1e352e3e |

The ZIP passed its integrity check and its records.json digest matched the recorded fingerprint. Table III marked every energy cell unavailable. Local evidence is in artifacts/verification/native-pilot-xtw2ys6q/. The run records use Python 3.14.10, Node v26.14.0, Go 1.27.4 and rustc 1.97.1. This timing range spans different workloads, so it does not estimate a language or deployment effect.

## Automated coverage

- Native oracle suite ran each of 20 language/workload ports at 1, 2, 4 and 8 workers. Full digests, worker counts, unit totals and input identity are checked. Separate cases cover the other nominal profiles and deliberate output corruption.
- Controller and persistence checks exercise capability exclusions, full preview, versioned manifest replay, database backup and migration, cancellation, pause/resume, interrupted observations and retries.
- Energy unit tests exercise package wrap, ambiguous resets, failed reads, signed idle correction and work-per-joule arithmetic. Device smoke tests have explicit prerequisite checks.
- Numerical fixture tests exercise factorial statistics, matched hypothesis contrasts, insufficiency, eligible rows, grouped model selection, both predictor modes, stale-model rejection, model-based and measured candidate handling, and public report formats. Fixtures exist only in temporary test databases.
- Browser tests cover navigation, form validation and errors, real progress, empty results, filtering, export URLs, training and prediction interactions. The end-to-end browser case starts a real native campaign against a temporary API, observes its verified result and downloads the dataset and report archive.
- The frontend uses a locked npm dependency tree. TypeScript and Vite produce the production build. The release script also runs frontend lint.
- Git exclusions were checked with git check-ignore and git ls-files. No tracked path matched the new exclusion rules. Local data, credentials, environment files, compilation caches, generated archives and browser test output are outside the release file set.

## Hardware and release scope

The powercap package file denied access to the ordinary user. The Docker server probe could not reach a daemon. These conditions prevent a physical energy pilot, Docker verification and inference about measured-energy hypotheses or model accuracy. The full research campaign was never launched. See KNOWN_LIMITATIONS.md for verification instructions.

The private DEVELOPMENT_PROMPT.md is ignored in the working tree. It exists in historical commit 4cd9eab and was removed from the branch tip by commit 58616bd. This work leaves published Git history intact.

## Release regression

The backend release run completed **42 passed, 2 hardware skips** in 52.47 seconds. The skips were the physical package pilot (missing or unreadable energy_uj) and Docker pilot (server unavailable). Starlette emitted one deprecation warning for its test-client httpx adapter. Frontend lint, TypeScript and the Vite production build passed. The development-server browser suite passed three tests, including the real API pilot and archive download.

The final browser gate ran against the **compiled production bundle** served by Vite preview. **4 Playwright tests passed** in 16.0 seconds, including an explicit loading-state check and the real API/native-pilot/report-download flow. The release candidate passed git diff --check, Python undefined-name/unused-import lint, shell syntax checks and a filename/content check for common private artifacts and credential patterns.
