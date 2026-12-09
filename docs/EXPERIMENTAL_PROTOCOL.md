# Experimental protocol

Use version 1 JSON manifests. Preview before starting. Default quick experiments have three repetitions. Full mode expands the five nominal factors and defaults to 30 repetitions. The research manifest contains 480 nominal cells. Go and Node lack a third distinct O3 treatment, giving 400 applicable cells per size before host checks. Each nominal cell/repetition has a durable SQLite slot including inapplicable cells.

| Runtime | O0 | O2 | O3 |
|---|---|---|---|
| Rust | -C opt-level=0 | -C opt-level=2 | -C opt-level=3 |
| Go | -gcflags=-N -l for benchmark package | ordinary optimizing compiler | inapplicable |
| Node.js | --jitless (probed before native execution) | ordinary V8 JIT | inapplicable |
| Python | ordinary CPython | -O | -OO |

CPython removes assertions and debug branches at -O and also docstrings at -OO. It does not apply general arithmetic optimization. Go disables inlining and optimizations for the benchmark package at O0. Its standard library retains its standard build policy. These runtime-specific contrasts are nominal experimental treatments. Enabling default JIT and compiler optimization has different semantics.

Preflight records host model, topology, memory, governor, boost, runtime versions, filesystem, load, thermal and power availability. Host policies are read-only. Use the same machine, work directory, software revision, storage, power supply and thermal conditions. Restrict unrelated background activity. Pin affinity only to allowed CPU IDs. The trial order is a reproducible seed-shuffled permutation. Each distinct cell is warmed during each active controller session. Cooldown, thermal thresholds and process timeouts are configurable. The temperature threshold rejects a trial with an audit reason. Warm-up launches fresh processes, so it warms caches but does not retain in-process JIT state across trials.

Pause checkpoints between trials. Cancellation signals an active trial and records remaining slots. Restart requires explicit resume after interrupted slots are reconciled. Retry retains previous attempts. Same-host exclusive locking covers CLI and API workers sharing the configured storage. Use one measurement account per host. The per-user OS lock spans data directories. Confirm long campaigns explicitly. Never interpret nominal or planned coverage as completed trials.
