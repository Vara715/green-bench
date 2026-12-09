# Research dataset schema 1

| Field(s) | Meaning |
|---|---|
| campaign_id, configuration_id, fingerprint, trial_id, repetition, scheduled_order, run_id | Manifest UUID, configuration row and canonical treatment digest, durable trial slot, 1-based repetition and order, latest attempt ID |
| language, workload, optimization, concurrency, deployment, size, seed | Experimental factors, input profile and generator seed |
| flags, rationale, runtime_version, build_key, image_digest | Actual runtime/compiler treatment, version, source/build digest and Docker image ID |
| input_identifier, input_size, output_checksum, checksum_valid, effective_workers | SHA-256 input digest, workload dimension, complete output digest, oracle verification and completed workers |
| completed_work_units, work_unit_type, bytes_processed | Completed task-specific units and fixture byte count |
| duration_seconds, execution_time_ms, cpu_seconds, cpu_percent, memory_mb | Monotonic duration in s and ms, process CPU seconds, single-core-relative CPU percent, peak MiB |
| throughput, throughput_unit | Completed units / elapsed seconds |
| raw_energy_joules, energy_domains, measurement_source | Measured package energy J, individual domain J and powercap availability |
| calibration_id, idle_power_watts, idle_energy_joules, adjusted_energy_joules | Linked idle windows, mean W, estimated idle J and signed subtraction J |
| average_power_watts, energy_efficiency, energy_per_work_unit | Raw J / seconds, units / valid adjusted J, adjusted J / unit |
| host_id, temperature_c, git_commit, manifest_version, timestamp | Local host scope, pretrial °C when available, executing Git revision, protocol version and attempt time (UTC) |
| source, status, quality, error | Execution provenance, slot state, measurement qualifications and failure reason |

Timing can be valid with null energy. PARTIAL includes verified runs lacking usable adjusted energy. Use source, checksum validity and the selected target jointly. FAILED, UNAVAILABLE, INAPPLICABLE, INTERRUPTED and CANCELLED have distinct meanings. READY/PENDING and RUNNING are scheduling states. CSV blanks and JSON nulls mean missing. Public exports omit the local host identifier and diagnostic error text; the associated host profile records nonpersonal hardware/software characteristics. The complete local inspection view retains audit details.
