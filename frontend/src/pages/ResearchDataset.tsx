import { useState } from "react";
import { fields, request, url, useResource } from "../services/research";
import type { Row } from "../services/research";
import {
  Table,
  Panel,
  Select,
  Notice,
  Detail,
} from "../components/ResearchControls";
import { useAction, human } from "../services/research";
const columns = [
  "scheduled_order",
  "language",
  "workload",
  "size",
  "optimization",
  "deployment",
  "concurrency",
  "status",
  "execution_time_ms",
  "raw_energy_joules",
  "adjusted_energy_joules",
  "cpu_percent",
  "memory_mb",
  "throughput",
  "average_power_watts",
  "energy_efficiency",
  "checksum_valid",
  "source",
  "quality",
  "error",
];
export function ResearchDataset({
  id,
  source,
}: {
  id: string;
  source: string;
}) {
  const [filters, setFilters] = useState<Row>({}),
    [offset, setOffset] = useState(0),
    [shown, setShown] = useState(columns.slice(0, 11)),
    a = useAction();
  function change(k: string, v: string) {
    setFilters({ ...filters, [k]: v });
    setOffset(0);
    a.clear();
  }
  const [recordSource, setRecordSource] = useState(source),
    [refresh, setRefresh] = useState(0);
  const params = {
    ...filters,
    campaign_id: recordSource === "LIVE" ? id : undefined,
    data_source: recordSource,
    limit: 25,
    offset,
  };
  const s = useResource("dataset", params, refresh),
    rows = s.data?.items ?? [];
  return (
    <>
      <Panel title="Trial records">
        {source === "LIVE" && (
          <div className="form-grid">
            <Select
              label="Record source"
              value={recordSource}
              values={["LIVE", "LEGACY", "IMPORTED"]}
              change={(v) => {
                setRecordSource(v);
                setOffset(0);
                a.clear();
              }}
            />
            <label>
              Import external records (JSON)
              <input
                type="file"
                accept=".json"
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  if (file)
                    a.run(async () => {
                      if (file.size > 32 * 1024 * 1024)
                        throw new Error("File exceeds 32 MiB");
                      const result = await request("dataset/import", {
                        name: file.name,
                        records: JSON.parse(await file.text()),
                      });
                      setRecordSource("IMPORTED");
                      setOffset(0);
                      setRefresh((n) => n + 1);
                      return result;
                    });
                }}
              />
            </label>
          </div>
        )}
        {recordSource !== "LIVE" && (
          <p>
            {recordSource} · These observations are excluded from research
            models.
          </p>
        )}
        <div className="form-grid">
          <label>
            Search
            <input
              type="search"
              value={filters.search ?? ""}
              onChange={(e) => change("search", e.target.value)}
            />
          </label>
          {Object.entries({
            language: fields.languages,
            workload: fields.workloads,
            size: fields.sizes,
            optimization: fields.optimizations,
            concurrency: fields.concurrencies,
            deployment: fields.deployments,
            status: [
              "PENDING",
              "RUNNING",
              "SUCCESS",
              "PARTIAL",
              "FAILED",
              "INTERRUPTED",
              "CANCELLED",
              "INAPPLICABLE",
              "UNAVAILABLE",
            ],
            valid: ["true", "false"],
          }).map(([k, v]) => (
            <Select
              key={k}
              label={human(k)}
              value={filters[k] ?? ""}
              values={v}
              change={(val) => change(k, val)}
              all
            />
          ))}
          <Select
            label="Sort by"
            value={filters.sort_by ?? "scheduled_order"}
            values={[
              "scheduled_order",
              "execution_time_ms",
              "adjusted_energy_joules",
              "memory_mb",
              "language",
              "created_at",
              "status",
            ]}
            change={(v) => change("sort_by", v)}
          />
          <Select
            label="Order"
            value={filters.sort_order ?? "asc"}
            values={["asc", "desc"]}
            change={(v) => change("sort_order", v)}
          />
        </div>
        <details>
          <summary>Visible columns</summary>
          <div className="choices">
            {columns.map((k) => (
              <label key={k}>
                <input
                  type="checkbox"
                  checked={shown.includes(k)}
                  onChange={(e) =>
                    setShown(
                      e.target.checked
                        ? [...shown, k]
                        : shown.filter((v) => v !== k),
                    )
                  }
                />
                {human(k)}
              </label>
            ))}
          </div>
        </details>
        <div className="actions">
          {["csv", "json"].map((k) => (
            <a key={k} href={url("dataset/export/" + k, params)}>
              Export {k.toUpperCase()}
            </a>
          ))}
          {id && recordSource === "LIVE" && (
            <button
              onClick={() =>
                a.run(() =>
                  request("analysis/coverage", undefined, { campaign_id: id }),
                )
              }
            >
              Validate dataset
            </button>
          )}
        </div>
        <Notice error={s.error || a.error} loading={!s.data || a.busy} />
        {a.result && (
          <Detail title="Completeness and missing metrics" data={a.result} />
        )}
        {s.data && (
          <>
            <Table rows={rows} columns={shown} />
            <div className="actions">
              <button disabled={!offset} onClick={() => setOffset(offset - 25)}>
                Previous
              </button>
              <span>
                {s.data.total ? offset + 1 : 0}–
                {Math.min(offset + 25, s.data.total)} of {s.data.total}
              </span>
              <button
                disabled={offset + 25 >= s.data.total}
                onClick={() => setOffset(offset + 25)}
              >
                Next
              </button>
            </div>
            {rows.length > 0 && (
              <details>
                <summary>Inspect full records</summary>
                {rows.map((r: Row) => (
                  <Detail
                    key={r.trial_id ?? r.run_id}
                    title={
                      "Trial " +
                      (r.trial_id ?? r.run_id) +
                      " · " +
                      r.language +
                      " · " +
                      r.workload
                    }
                    data={r}
                  />
                ))}
              </details>
            )}
          </>
        )}
      </Panel>
    </>
  );
}
