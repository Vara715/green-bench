# Implementation checkpoint

This checkout extends the MVP at 4cd9eab. The repository later recorded the documentation and removed the private development prompt in 58616bd. Keep the local prompt available for maintainers while excluding it from new commits.

| Phase | Master-prompt sections | Current evidence |
|---|---|---|
| Baseline audit | 1–4 | Complete. GAP_ANALYSIS.md records the starting state. |
| Deterministic native suite and profiles | 5, 8–9, 14 | 20 native ports × 4 worker counts passed independent-oracle checks. Nominal full preview counted 480 configurations, 80 inapplicable. |
| Controller and measurement | 6–7, 10–16, 37–40 | Migration, backup, checkpoint, cancellation, resume, retry and counter-logic tests passed. The 40-trial native pilot verified all outputs. All 40 energy readings were unavailable. Docker daemon inaccessible. |
| Scientific analysis | 17–18, 33–36 | Descriptive, factorial, alternatives, H1–H4 and report generation implemented. Software tests use fixtures. No empirical significance claims. |
| Prediction and recommendations | 19–22 | Baselines, nested grouped CV, two feature modes, stale-artifact checks and scoped recommendations implemented. Group-disjoint fixture evaluation passed. No physical training set. |
| Graphical application | 23–32 | Live backend screens and campaign archive implemented. Initial production build and two browser interaction tests passed. |
| Delivery | 39–49 | Native end-to-end, release regression, documentation, public exports and Git hygiene verified. See TEST_REPORT.md for the final gate and hardware exclusions. |

## Earlier handoff

The four-language pilot was an isolated verification campaign, not a user dataset. Its run ID was 51131fdc-1213-401f-be0a-ba53c8ce3f48. Later source changes added a global per-user measurement lock, source fingerprint, matched dashboard plots and a live browser test. The subsequent regression exercised these changes. No full research campaign has been launched.

## Resumed verification milestone

The first full resumed regression passed 29 backend tests, the production build and three Playwright tests, including a real browser → API → native process → dataset → report archive workflow. Added isolated JSON imports, a printable PDF report, multi-campaign grouped training with compatibility checks, matched dashboard and analysis plots, and retention of observed metrics when a checksum fails. The positive-evidence fixture exercised the model, recommendation, statistical and report paths in a temporary database. Git ignore checks cover the private prompt, local credentials, environments, dependency trees, SQLite files, backups and generated outputs. A final integrated run follows these changes.

## Native delivery pilot and artifact audit

A fresh CLI pilot completed all 40 scheduled native trials in campaign a156a381-8596-449c-8432-d3112d97343e. All 40 matched the reference checksum. All 40 have usable timings and unavailable package energy. The local archive contained 21 figures from available performance/coverage data and 15 tables, including an explicitly unavailable Table III. Its ZIP integrity and record SHA-256 were checked. The isolated storage, model fixtures and generated evidence remain outside Git. The final regression also exercises profile mappings, manifest replay, interruption history and the four matched hypothesis contrasts.

## Final handoff

Software regression is complete on this checkout. Backend: 42 passed, two hardware-specific skips. Frontend: lint and production build passed, four production-bundle browser tests passed. TEST_REPORT.md records exact outcomes and sample counts. README.md and USER_GUIDE.md cover setup, startup, pilot, explicit full-campaign confirmation, export and paper outputs. The paper mapping includes a 26-step acceptance crosswalk.

The remaining empirical work needs an accessible Docker daemon and readable powercap package counters on the intended research host. Validate those paths with backend/tests/test_hardware.py and a small pilot before authorizing any long campaign. The measured-energy dataset, empirical H1–H4 conclusions, physical model validation and completed reference-cell energy table remain pending. Local verification artifacts are ignored by Git. No release commit or push was made during this work.
