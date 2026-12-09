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
