import { useState } from "react";
import { request, useResource, fields, quick, url } from "../services/research";
import type { Row } from "../services/research";
import {
  Detail,
  Select,
  Table,
  Panel,
  Notice,
  NumberField,
} from "../components/ResearchControls";
import { useAction, saveJson, human } from "../services/research";

export function Configure({ created }: { created: (id: string) => void }) {
  const [m, set] = useState<Row>({ ...quick });
  const a = useAction();
  const [plan, setPlan] = useState<Row | null>(null);
  function replace(next: Row) {
    set(next);
    setPlan(null);
    a.clear();
  }
  function change(k: string, v: any) {
    replace({ ...m, [k]: v });
  }
  function mode(v: string) {
    replace(
      v === "full"
        ? {
            ...quick,
            ...fields,
            sizes: ["standard"],
            name: "Full research campaign",
            mode: v,
            repetitions: 30,
            require_energy: true,
            cooldown_seconds: 2,
          }
        : {
            ...quick,
            name: v === "quick" ? "Quick benchmark" : "Custom experiment",
            mode: v,
          },
    );
  }
  const valid = Object.keys(fields).every(
    (k) => Array.isArray(m[k]) && m[k].length > 0,
  );
  return (
    <>
      <Panel title="Experiment manifest">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            a.run(async () => {
              setPlan(await request("campaigns/preview", m));
            });
          }}
        >
          <div className="form-grid">
            <label>
              Campaign name
              <input
                required
                maxLength={120}
                value={m.name}
                onChange={(e) => change("name", e.target.value)}
              />
            </label>
            <Select
              label="Mode"
              value={m.mode}
              values={["quick", "custom", "pilot", "full"]}
              change={mode}
            />
          </div>
          {Object.entries(fields).map(([key, options]) => (
            <fieldset key={key}>
              <legend>{human(key)}</legend>
              <div className="choices">
                {options.map((v: any) => (
                  <label key={v}>
                    <input
                      type="checkbox"
                      checked={m[key]?.includes(v) ?? false}
                      onChange={(e) =>
                        change(
                          key,
                          e.target.checked
                            ? [...(m[key] ?? []), v]
                            : m[key].filter((x: any) => x !== v),
                        )
                      }
                    />
                    {v}
                  </label>
                ))}
              </div>
            </fieldset>
          ))}
          <div className="form-grid">
            {[
              ["repetitions", 1, 100],
              ["seed", 0, 2147483647],
              ["warmups", 0, 10],
              ["cooldown_seconds", 0, 300],
              ["idle_windows", 2, 30],
              ["idle_seconds", 0.05, 60],
              ["timeout_seconds", 1, 900],
            ].map(([k, min, max]) => (
              <NumberField
                key={k}
                label={human(String(k))}
                value={m[k]}
                min={Number(min)}
                max={Number(max)}
                step={
                  String(k).includes("seconds") && k !== "timeout_seconds"
                    ? "any"
                    : 1
                }
                change={(v) => change(String(k), v)}
              />
            ))}
          </div>
          <details>
            <summary>Host and measurement policies</summary>
            <div className="form-grid">
              <NumberField
                label="Maximum CPU temperature (°C)"
                value={m.max_temperature_c ?? 85}
                min={30}
                max={110}
                change={(v) => change("max_temperature_c", v)}
              />
              <NumberField
                label="Background CPU warning (%)"
                value={m.background_warning_percent ?? 25}
                min={0}
                max={100}
                change={(v) => change("background_warning_percent", v)}
              />
              <NumberField
                label="Minimum free disk (MiB)"
                value={m.min_disk_mb ?? 100}
                min={1}
                max={100000}
                change={(v) => change("min_disk_mb", v)}
              />
              <label>
                CPU affinity (comma-separated IDs)
                <input
                  defaultValue={(m.affinity ?? []).join(",")}
                  pattern="[0-9]+(,[0-9]+)*"
                  onBlur={(e) =>
                    change(
                      "affinity",
                      e.target.value
                        ? e.target.value.split(",").map(Number)
                        : [],
                    )
                  }
                />
              </label>
              <label className="inline">
                <input
                  type="checkbox"
                  checked={m.require_energy ?? false}
                  onChange={(e) => change("require_energy", e.target.checked)}
                />
                Require readable package energy
              </label>
            </div>
          </details>
          <div className="actions">
            <button className="primary" disabled={!valid || a.busy}>
              Preview configurations
            </button>
            <button
              type="button"
              onClick={() => saveJson(plan?.manifest ?? m, "manifest.json")}
            >
              Export manifest
            </button>
            <label>
              Import JSON
              <input
                type="file"
                accept=".json"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f)
                    a.run(async () => {
                      const imported = JSON.parse(await f.text());
                      delete imported.campaign_id;
                      delete imported.created_at;
                      const p = await request("campaigns/preview", imported);
                      set({ ...p.manifest });
                      setPlan(p);
                    });
                }}
              />
            </label>
          </div>
        </form>
      </Panel>
      <Notice error={a.error} loading={a.busy} />
      {plan && (
        <Panel title="Configuration preview">
          <div className="cards">
            {["nominal", "applicable", "inapplicable", "planned_trials"].map(
              (k) => (
                <div key={k}>
                  <span>{human(k)}</span>
                  <strong>{plan[k]}</strong>
                </div>
              ),
            )}
          </div>
          <p>
            {plan.estimated_execution_seconds != null
              ? "Estimated workload, warm-up and cooldown time " +
                Math.round(plan.estimated_execution_seconds) +
                " s. "
              : "No matching pilot duration estimate. "}
            {plan.host.energy_status_message} · Docker{" "}
            {plan.host.docker_available ? "available" : "unavailable"}
          </p>
          <Detail
            title="Factorial cells and runtime flags"
            data={plan.configurations}
          />
          <button
            className="primary"
            disabled={a.busy}
            onClick={() =>
              a.run(async () => {
                const c = await request("campaigns", plan.manifest);
                created(c.id);
              })
            }
          >
            Save campaign
          </button>
        </Panel>
      )}
    </>
  );
}

export function CampaignDetail({
  id,
  changed,
}: {
  id: string;
  changed: () => void;
}) {
  const a = useAction(),
    s = useResource("campaigns/" + id + "/progress", {}, 0, 1200),
    m = useResource("campaigns/" + id + "/manifest");
  const [confirm, setConfirm] = useState(false);
  const c = s.data;
  const events = useResource(
    "dataset",
    { campaign_id: id, limit: 10, sort_by: "created_at", sort_order: "desc" },
    0,
    3000,
  );
  if (!c) return <Notice error={s.error} loading />;
  const allowed: Record<string, string[]> = {
    READY: ["start", "cancel"],
    RUNNING: ["pause", "cancel"],
    PAUSING: ["cancel"],
    PAUSED: ["resume", "cancel"],
    INTERRUPTED: ["resume", "cancel"],
    FAILED: ["retry"],
    PARTIAL: ["retry"],
  };
  const long = c.total > 100 || m.data?.mode === "full";
  return (
    <>
      <Panel title={c.name}>
        <div className="cards">
          {Object.entries(c.counts).map(([k, v]) => (
            <div key={k}>
              <span>{k}</span>
              <strong>{String(v)}</strong>
            </div>
          ))}
        </div>
        <p>
          <b>{c.state}</b> · {c.stage} · {c.total} scheduled trials ·{" "}
          {Math.round(c.elapsed_seconds ?? 0)} s elapsed
        </p>
        <progress
          aria-label="Campaign completion"
          max={c.total}
          value={c.total - (c.counts.PENDING ?? 0) - (c.counts.RUNNING ?? 0)}
        />
        <p>
          Created {c.created_at} · Started {c.started ?? "—"} · Finished{" "}
          {c.finished ?? "—"}
        </p>
        {c.estimated_remaining_workload_seconds != null && (
          <p>
            Estimated remaining workload and cooldown time:{" "}
            {Math.ceil(c.estimated_remaining_workload_seconds)} s
          </p>
        )}
        {c.error && <p role="alert">{c.error}</p>}
        {c.current_configuration && (
          <Detail
            title="Current configuration"
            data={c.current_configuration}
          />
        )}
        {long && (
          <label className="inline">
            <input
              type="checkbox"
              checked={confirm}
              onChange={(e) => setConfirm(e.target.checked)}
            />
            Confirm execution of this long campaign
          </label>
        )}
        <div className="actions">
          {(allowed[c.state] ?? [])
            .filter(
              (v) =>
                v !== "retry" ||
                ["FAILED", "UNAVAILABLE", "INTERRUPTED"].some(
                  (k) => c.counts[k],
                ),
            )
            .map((op) => (
              <button
                key={op}
                disabled={
                  a.busy ||
                  (long &&
                    !confirm &&
                    ["start", "resume", "retry"].includes(op))
                }
                onClick={() =>
                  a.run(async () => {
                    await request(
                      "campaigns/" + id + "/" + op,
                      {},
                      { confirm },
                    );
                    changed();
                  })
                }
              >
                {op}
              </button>
            ))}
          {m.data && (
            <button onClick={() => saveJson(m.data, "manifest.json")}>
              Export manifest
            </button>
          )}
          <a href={url("dataset/export/json", { campaign_id: id })}>
            Export campaign records
          </a>
        </div>
        <Notice error={a.error} loading={a.busy} />
        {m.data && <Detail title="Versioned manifest" data={m.data} />}
      </Panel>
      <Panel title="Trial log and partial results">
        <Table
          rows={events.data?.items ?? []}
          columns={[
            "scheduled_order",
            "language",
            "workload",
            "status",
            "error",
            "quality",
          ]}
        />
      </Panel>
    </>
  );
}

export function Benchmarks() {
  const s = useResource("benchmarks"),
    a = useAction();
  if (!s.data) return <Notice error={s.error} loading />;
  return (
    <>
      <Panel title="Workload specifications">
        <Table rows={s.data.workloads} />
        <Detail
          title="Runtime profiles and actual flags"
          data={s.data.profiles}
        />
        <p>
          Supported workers · {s.data.workers.join(", ")}. Native toolchain and
          Docker availability are listed under Host Environment.
        </p>
      </Panel>
      <Panel title="Idle power calibration">
        <p>Collect three one-second idle windows on the current host.</p>
        <button
          disabled={a.busy}
          onClick={() =>
            a.run(() => request("calibrations", { windows: 3, seconds: 1 }))
          }
        >
          Calibrate idle power
        </button>
        {a.result && !Array.isArray(a.result) && (
          <Detail title="Calibration samples and host state" data={a.result} />
        )}
      </Panel>
      <Panel title="Cross-language correctness">
        <p>
          Check the five small fixtures in all four native runtimes using 1, 2,
          4 and 8 workers.
        </p>
        <button
          disabled={a.busy}
          onClick={() =>
            a.run(() =>
              request("benchmarks/validate", {
                ...quick,
                languages: fields.languages,
                workloads: fields.workloads,
                concurrencies: [1, 2, 4, 8],
              }),
            )
          }
        >
          Validate implementations
        </button>
        <Notice error={a.error} loading={a.busy} />
        {Array.isArray(a.result) && (
          <Table
            rows={a.result.map((r: Row) => ({
              ...r.configuration,
              status: r.status,
              checksum: r.checksum,
              reason: r.reason,
            }))}
            columns={[
              "language",
              "workload",
              "concurrency",
              "status",
              "checksum",
              "reason",
            ]}
          />
        )}
      </Panel>
    </>
  );
}
