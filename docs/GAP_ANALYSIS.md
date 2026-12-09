# Initial audit

Baseline commit 4cd9eab contains the React/Vite UI, FastAPI, two ORM tables, twenty entry points, per-language container definitions and a synthetic seed generator. No tracked DB, migration history, test suite, research CLI or lock for Python was present. No project dependencies were installed in this checkout. System Python lacked pytest. The existing frontend requires npm ci.

| Area | Baseline defect | Consequence |
|---|---|---|
| Execution | Process-local queue, timeout on parent only, mtime build cache, Docker reuse by mutable tag | No durable schedule or reliable provenance |
| Inputs | Runtime-specific generators, Rust token counting, Rust hashing ignores concurrency, partial checksums | Similar-looking results do not demonstrate equivalent work |
| Optimization | Go stripping and Node heap tuning called optimization | Confounded contrasts |
| Measurement | Missing initial read becomes zero, availability based on directory, no idle correction | Spurious or misleading energy |
| Analysis | Aggregated units, throughput divided by energy, nominal trial-level correlations | Incorrect efficiency and pseudoreplication |
| Prediction | Automatic training, mixed sources, experiment ID grouping, MAE band labeled interval | Leakage and unsupported uncertainty |
| UX and exports | Demo default, exports ignore filters, synthetic and real queries overlap | Data provenance lost |
| Environment | Four native runtimes present. Docker socket access denied. Package counter exists but read denied | Native performance and software logic can be verified locally |
