import { useState } from "react";
import { SciencePlots, ModelDiagnostics } from "../components/SciencePlots";
import {
  BarChart,
  Bar,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  ScatterChart,
  Scatter,
} from "recharts";
import { fields, request, url, useResource } from "../services/research";
import type { Row } from "../services/research";
import {
  Select,
  Table,
  Panel,
  Notice,
  Detail,
  NumberField,
} from "../components/ResearchControls";
import { format, human, useAction } from "../services/research";

export function ResearchAnalysis({ tab, id }: { tab: string; id: string }) {
  const [filter, set] = useState<Row>({
    workload: "Sorting",
    size: "small",
    target: "adjusted_energy_joules",
    language: "Python",
    optimization: "O2",
    concurrency: 1,
    deployment: "Native",
    candidate: "all",
    mode: "both",
    seed: 42,
    folds: 3,
  });
  const [allow, setAllow] = useState<Row>({
    languages: fields.languages,
    concurrencies: fields.concurrencies,
    optimizations: fields.optimizations,
    deployments: fields.deployments,
  });
  const [modelId, choose] = useState(""),
    [tick, refresh] = useState(0),
    [predictions, setPredictions] = useState<Row[]>([]);
  const models = useResource("models", { campaign_id: id }, tick);
  const reports = useResource("reports", { campaign_id: id }, tick);
  const a = useAction();
  const model = models.data?.find((m: Row) => m.id === modelId);
  const selection = {
    campaign_id: id,
    workload: filter.workload,
    size: filter.size,
    target: filter.target,
  };
  function change(k: string, v: any) {
    set({ ...filter, [k]: v });
    a.clear();
  }
  async function submit() {
    if (tab === "compare")
      return request("results/compare", undefined, {
        campaign_id: id,
        workload: filter.workload,
        size: filter.size,
        deployment: filter.deployment,
        optimization: filter.optimization,
        concurrency: filter.concurrency,
      });
    if (tab === "analysis" || tab === "hypotheses")
      return request(
        "analysis/" + (tab === "analysis" ? "factorial" : "hypotheses"),
        tab === "hypotheses" ? { ...selection, workload: null } : selection,
      );
    if (tab === "training") {
      const result = await request("predictions/train", {
        ...selection,
        workload:
          filter.training_scope === "selection" ? filter.workload : null,
        size: filter.training_scope === "selection" ? filter.size : null,
        mode: filter.mode,
        candidate: filter.candidate,
        folds: filter.folds,
        seed: filter.seed,
      });
      refresh(tick + 1);
      return result;
    }
    if (tab === "prediction") {
      const config = Object.fromEntries(
        [
          "language",
          "workload",
          "optimization",
          "concurrency",
          "deployment",
          "size",
        ].map((k) => [k, filter[k]]),
      );
      const runtime =
        model?.mode === "runtime"
          ? Object.fromEntries(
              [
                "execution_time_ms",
                "cpu_percent",
                "memory_mb",
                "throughput",
              ].map((k) => [k, filter[k]]),
            )
          : {};
      const p = await request("predictions/predict", {
        ...config,
        ...runtime,
        model_id: modelId,
      });
      setPredictions((old) => [...old, { ...config, ...p }]);
      return p;
    }
    if (tab === "recommendations")
      return request("recommendations", {
        ...selection,
        ...allow,
        max_latency_ms: filter.max_latency_ms || null,
        max_memory_mb: filter.max_memory_mb || null,
        model_id: modelId || null,
      });
    if (tab === "reports") {
      const result = await request("reports/generate", {
        ...selection,
        workload: filter.report_scope === "selection" ? filter.workload : null,
        size: filter.report_scope === "selection" ? filter.size : null,
        carbon_intensity: filter.carbon_intensity ?? null,
        intensity_source: filter.intensity_source || null,
      });
      refresh(tick + 1);
      return result;
    }
  }
  const button: Row = {
    compare: "Compare matched cells",
    analysis: "Analyze data",
    hypotheses: "Evaluate hypotheses",
    training: "Train and evaluate",
    prediction: "Predict energy",
    recommendations: "Find configurations",
    reports: "Generate report",
  };
  const r = a.result;
  return (
    <>
      <Panel title="Research selection">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            a.run(submit);
          }}
        >
          <div className="form-grid">
            {(tab === "training" || tab === "reports") && (
              <Select
                label="Dataset scope"
                value={
                  filter[
                    tab === "training" ? "training_scope" : "report_scope"
                  ] ?? "campaign"
                }
                values={["campaign", "selection"]}
                change={(v) =>
                  change(
                    tab === "training" ? "training_scope" : "report_scope",
                    v,
                  )
                }
              />
            )}
            {tab !== "hypotheses" && (
              <Select
                label="Workload"
                value={filter.workload}
                values={fields.workloads}
                change={(v) => change("workload", v)}
              />
            )}
            <Select
              label="Input size"
              value={filter.size}
              values={fields.sizes}
              change={(v) => change("size", v)}
            />
            {tab !== "prediction" && tab !== "compare" && (
              <Select
                label="Energy target"
                value={filter.target}
                values={["adjusted_energy_joules", "raw_energy_joules"]}
                change={(v) => change("target", v)}
              />
            )}
            {["prediction", "compare"].includes(tab) &&
              Object.entries({
                ...(tab === "prediction" ? { language: fields.languages } : {}),
                optimization: fields.optimizations,
                concurrency: fields.concurrencies,
                deployment: fields.deployments,
              }).map(([k, v]) => (
                <Select
                  key={k}
                  label={human(k)}
                  value={String(filter[k])}
                  values={v}
                  change={(x) => change(k, k === "concurrency" ? Number(x) : x)}
                />
              ))}
            {tab === "training" && (
              <>
                <Select
                  label="Model inputs"
                  value={filter.mode}
                  values={["both", "configuration", "runtime"]}
                  change={(v) => change("mode", v)}
                />
                <Select
                  label="Candidate"
                  value={filter.candidate}
                  values={["all", "linear", "forest", "boost"]}
                  change={(v) => change("candidate", v)}
                />
                <NumberField
                  label="Grouped folds"
                  value={filter.folds}
                  min={2}
                  max={5}
                  change={(v) => change("folds", v)}
                />
                <NumberField
                  label="Split seed"
                  value={filter.seed}
                  min={0}
                  max={2147483647}
                  change={(v) => change("seed", v)}
                />
              </>
            )}
            {["prediction", "recommendations"].includes(tab) && (
              <label>
                Validated model
                <select
                  value={modelId}
                  onChange={(e) => {
                    choose(e.target.value);
                    a.clear();
                  }}
                >
                  <option value="">
                    {tab === "prediction"
                      ? "Select a model"
                      : "Measurements only"}
                  </option>
                  {models.data
                    ?.filter(
                      (m: Row) =>
                        !m.stale &&
                        (tab === "prediction" || m.mode === "configuration"),
                    )
                    .map((m: Row) => (
                      <option key={m.id} value={m.id}>
                        {m.mode} · {m.winner} · {m.target} · {m.id.slice(0, 8)}
                      </option>
                    ))}
                </select>
              </label>
            )}
            {tab === "prediction" &&
              model?.mode === "runtime" &&
              [
                "execution_time_ms",
                "cpu_percent",
                "memory_mb",
                "throughput",
              ].map((k) => (
                <NumberField
                  key={k}
                  label={human(k)}
                  value={filter[k]}
                  min={0}
                  step="any"
                  change={(v) => change(k, v)}
                />
              ))}
            {tab === "recommendations" &&
              ["max_latency_ms", "max_memory_mb"].map((k) => (
                <NumberField
                  key={k}
                  label={human(k)}
                  value={filter[k]}
                  min={0}
                  step="any"
                  change={(v) => change(k, v)}
                />
              ))}
            {tab === "reports" && (
              <>
                <NumberField
                  label="Optional carbon intensity (gCO₂e/kWh)"
                  value={filter.carbon_intensity}
                  min={0}
                  step="any"
                  change={(v) => change("carbon_intensity", v)}
                />
                <label>
                  Intensity source
                  <input
                    value={filter.intensity_source ?? ""}
                    required={
                      filter.carbon_intensity != null &&
                      filter.carbon_intensity !== ""
                    }
                    onChange={(e) => change("intensity_source", e.target.value)}
                  />
                </label>
              </>
            )}
          </div>
          {tab === "recommendations" &&
            Object.keys(allow).map((k) => (
              <fieldset key={k}>
                <legend>Allowed {k}</legend>
                <div className="choices">
                  {fields[k].map((v: any) => (
                    <label key={v}>
                      <input
                        type="checkbox"
                        checked={allow[k].includes(v)}
                        onChange={(e) => {
                          setAllow({
                            ...allow,
                            [k]: e.target.checked
                              ? [...allow[k], v]
                              : allow[k].filter((x: any) => x !== v),
                          });
                          a.clear();
                        }}
                      />
                      {v}
                    </label>
                  ))}
                </div>
              </fieldset>
            ))}
          <button
            className="primary"
            disabled={a.busy || (tab === "prediction" && !model)}
          >
            {button[tab]}
          </button>
        </form>
        <Notice
          error={a.error || models.error || reports.error}
          loading={a.busy}
        />
      </Panel>
      {tab === "prediction" && (
        <Panel title="Predicted configurations">
          <p>
            Prediction is an estimate based on the available benchmark dataset
            and its experimental conditions.
          </p>
          {!models.data?.length && (
            <p>
              Train a model on eligible energy measurements to enable
              prediction.
            </p>
          )}
          <Table
            rows={predictions}
            columns={[
              "language",
              "workload",
              "concurrency",
              "predicted_energy_joules",
              "target",
              "evaluation",
              "warnings",
              "host_id",
            ]}
          />
        </Panel>
      )}
      {tab === "reports" && (
        <Panel title="Report archive">
          {reports.data?.length ? (
            reports.data.map((v: Row) => (
              <div className="actions" key={v.id}>
                <span>{v.timestamp}</span>
                {["zip", "html", "md", "pdf"].map((fmt) => (
                  <a key={fmt} href={url("reports/" + v.id, { format: fmt })}>
                    Download {fmt.toUpperCase()}
                  </a>
                ))}
              </div>
            ))
          ) : (
            <p>No reports generated for this campaign.</p>
          )}
        </Panel>
      )}
      {tab === "training" && (
        <Panel title="Model registry">
          {models.data?.length > 0 && (
            <label>
              Inspect evaluation
              <select value={modelId} onChange={(e) => choose(e.target.value)}>
                <option value="">Select an artifact</option>
                {models.data.map((m: Row) => (
                  <option key={m.id} value={m.id}>
                    {m.mode} · {m.winner} · {m.id.slice(0, 8)}
                  </option>
                ))}
              </select>
            </label>
          )}
          {modelId && <SavedEvaluation id={modelId} />}
          <Table
            rows={models.data ?? []}
            columns={[
              "mode",
              "winner",
              "target",
              "groups",
              "samples",
              "evaluation",
              "stale",
              "timestamp",
            ]}
          />
        </Panel>
      )}
      {r && (
        <Panel title={tab === "prediction" ? "Prediction details" : "Results"}>
          {r.status === "INSUFFICIENT_DATA" && (
            <p role="status">
              Insufficient data.{" "}
              {r.reason ??
                "No eligible energy measurements for this selection."}
            </p>
          )}
          {tab === "compare" && (
            <>
              <p>
                Cell medians with observed ranges and valid sample counts.
                Runtime profiles differ by language.
              </p>
              <Table rows={r.comparison} />
            </>
          )}
          {tab === "hypotheses" && (
            <Table
              rows={r}
              columns={[
                "id",
                "description",
                "required",
                "available",
                "method",
                "statistic",
                "p_value",
                "adjusted_p",
                "conclusion",
                "assumptions",
                "limitations",
                "contrasts",
              ]}
            />
          )}
          {tab === "analysis" && (
            <>
              <Table rows={[r.coverage]} />
              {r.strata?.map((v: Row) => (
                <section key={v.host_id + v.size + v.workload}>
                  <h4>
                    {v.workload} · {v.size}
                  </h4>
                  <Table rows={[v.descriptive]} />
                  <p>
                    {v.factorial.status} {v.factorial.reason}
                  </p>
                  {v.plots && <SciencePlots data={v} />}
                  {v.factorial.results && <Table rows={v.factorial.results} />}
                  <Detail
                    title="Spearman correlations by configuration"
                    data={v.correlations}
                  />
                  {v.factorial.diagnostics && (
                    <Diagnostic data={v.factorial.diagnostics} />
                  )}
                </section>
              ))}
            </>
          )}
          {tab === "recommendations" && (
            <Table
              rows={[
                "lowest_energy",
                "fastest",
                "lowest_memory",
                "highest_efficiency",
              ]
                .filter((k) => r[k])
                .map((k) => ({ criterion: human(k), ...r[k] }))}
            />
          )}
          {tab === "training" && r.models && (
            <Table
              rows={r.models.map((m: Row) => ({
                mode: m.mode,
                winner: m.winner,
                validation: m.validation,
                ...m.evaluation,
                improves_language_mean: m.improves_language_mean,
              }))}
            />
          )}
          <Detail title="Full evidence and provenance" data={r} />
        </Panel>
      )}
    </>
  );
}
function SavedEvaluation({ id }: { id: string }) {
  const s = useResource("models/" + id);
  return s.data ? (
    <>
      <ModelDiagnostics model={s.data} />
      <Detail title="Stored evaluation and provenance" data={s.data} />
    </>
  ) : (
    <Notice loading error={s.error} />
  );
}
function Diagnostic({ data }: { data: Row }) {
  return (
    <>
      <Detail
        title="Assumption tests"
        data={{
          shapiro_p: data.shapiro_p,
          brown_forsythe_p: data.brown_forsythe_p,
          observed_cells: data.observed_cells,
          cartesian_cells: data.cartesian_cells,
        }}
      />
      <div style={{ height: 240 }}>
        <ResponsiveContainer>
          <ScatterChart>
            <CartesianGrid stroke="#334155" />
            <XAxis dataKey="fitted" type="number" name="Fitted" unit=" J" />
            <YAxis dataKey="residual" type="number" name="Residual" unit=" J" />
            <Tooltip />
            <Scatter
              fill="#42c5a1"
              data={data.fitted.map((v: number, i: number) => ({
                fitted: v,
                residual: data.residuals[i],
              }))}
            />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    </>
  );
}
export function ResearchDashboard({
  version,
  open,
}: {
  version: number;
  open: (id: string) => void;
}) {
  const [filters, setFilters] = useState<Row>({
    workload: "Sorting",
    size: "small",
    optimization: "O2",
    concurrency: 1,
  });
  const [metric, setMetric] = useState("execution_time_ms");
  const s = useResource("dashboard", filters, version, 5000),
    d = s.data;
  if (!d) return <Notice error={s.error} loading />;
  return (
    <>
      <Panel title="Research coverage">
        <div className="cards">
          {[
            ["Campaigns", d.campaigns],
            ["Configurations", d.configurations],
            ["Attempted trials", d.attempted],
            ["Verified outputs", d.verified],
            ["Valid adjusted energy", d.adjusted],
            ["Trained models", d.models],
          ].map(([k, v]) => (
            <div key={k}>
              <span>{k}</span>
              <strong>{format(v)}</strong>
            </div>
          ))}
        </div>
        <p>
          {d.languages.join(", ") || "No verified native or Docker trials yet."}{" "}
          {d.workloads.length > 0 && " · " + d.workloads.join(", ")}
        </p>
      </Panel>
      <Panel title="Campaign activity">
        {d.recent.length ? (
          d.recent.map((r: Row) => (
            <div className="campaign-line" key={r.id}>
              <button onClick={() => open(r.id)}>{r.name}</button>
              <span>
                {r.state} · {r.stage}
              </span>
              <span>{r.total} trials</span>
            </div>
          ))
        ) : (
          <p>
            Configure a quick benchmark or import a pilot manifest to collect
            the first records.
          </p>
        )}
      </Panel>
      {d.campaigns > 0 && (
        <Panel title="Matched performance and energy">
          <div className="form-grid">
            <label>
              Chart campaign
              <select
                value={filters.campaign_id ?? d.recent[0]?.id ?? ""}
                onChange={(e) =>
                  setFilters({ ...filters, campaign_id: e.target.value })
                }
              >
                {d.recent.map((c: Row) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
            {Object.entries({
              workload: fields.workloads,
              size: fields.sizes,
              optimization: fields.optimizations,
              concurrency: fields.concurrencies,
            }).map(([k, v]) => (
              <Select
                key={k}
                label={human(k)}
                value={String(filters[k])}
                values={v}
                change={(v) => setFilters({ ...filters, [k]: v })}
              />
            ))}
            <Select
              label="Chart metric"
              value={metric}
              values={[
                "execution_time_ms",
                "adjusted_energy_joules",
                "energy_efficiency",
                "energy_vs_time",
              ]}
              change={setMetric}
            />
          </div>
          {metric === "energy_vs_time" ? (
            d.plots.scatter.length ? (
              <div style={{ height: 240 }}>
                <ResponsiveContainer>
                  <ScatterChart>
                    <XAxis
                      type="number"
                      dataKey="execution_time_ms"
                      unit=" ms"
                    />
                    <YAxis
                      type="number"
                      dataKey="adjusted_energy_joules"
                      unit=" J"
                    />
                    <Tooltip />
                    <Scatter data={d.plots.scatter} fill="#42bd9a" />
                  </ScatterChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p>No verified paired time and energy readings.</p>
            )
          ) : d.plots.cells.some((r: Row) => r[metric] != null) ? (
            <div style={{ height: 240 }}>
              <ResponsiveContainer>
                <BarChart data={d.plots.cells}>
                  <XAxis dataKey="label" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey={metric} fill="#42bd9a" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p>No eligible measurements for this metric and treatment.</p>
          )}
        </Panel>
      )}
      {d.scheduled > 0 && (
        <Panel title="Trial outcomes">
          <div style={{ height: 220 }}>
            <ResponsiveContainer>
              <BarChart
                data={Object.entries(d.outcomes).map(([name, count]) => ({
                  name,
                  count,
                }))}
              >
                <XAxis dataKey="name" />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#35b893" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      )}
    </>
  );
}
