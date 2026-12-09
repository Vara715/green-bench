import { useState } from "react";
import {
  BarChart,
  Bar,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
} from "recharts";
import { Select } from "./ResearchControls";
import { fields } from "../services/research";
import type { Row } from "../services/research";

function BoxPlots({ rows }: { rows: Row[] }) {
  const maximum = Math.max(...rows.map((r) => r.maximum), 0.001);
  const x = (v: number) => 150 + (v * 460) / maximum;
  return (
    <div className="table-wrap">
      <svg
        width="680"
        height={40 + rows.length * 34}
        role="img"
        aria-label="Energy distributions by treatment, whiskers show observed range"
      >
        <text x={150} y={15} fill="currentColor">
          0 J
        </text>
        <text x={590} y={15} fill="currentColor">
          {maximum.toPrecision(3)} J
        </text>
        {rows.map((r, i) => {
          const y = 36 + i * 34;
          return (
            <g key={r.label}>
              <title>
                {r.label} · n={r.n} · median {r.median} J
              </title>
              <text x={0} y={y + 4} fill="currentColor" fontSize={11}>
                {r.label}
              </text>
              <line
                x1={x(r.minimum)}
                x2={x(r.maximum)}
                y1={y}
                y2={y}
                stroke="#8db8c1"
              />
              <rect
                x={x(r.q1)}
                y={y - 7}
                width={Math.max(1, x(r.q3) - x(r.q1))}
                height={14}
                fill="#379e83"
              />
              <line
                x1={x(r.median)}
                x2={x(r.median)}
                y1={y - 10}
                y2={y + 10}
                stroke="white"
              />
            </g>
          );
        })}
      </svg>
    </div>
  );
}
export function SciencePlots({ data }: { data: Row }) {
  const [view, set] = useState("Energy distributions"),
    [workers, setWorkers] = useState("1"),
    [opt, setOpt] = useState("O2"),
    [deploy, setDeploy] = useState("Native");
  const type = view === "Language × deployment" ? "deployment" : "optimization";
  const rows = (data.cells ?? []).filter(
    (r: Row) =>
      String(r.concurrency) === workers &&
      (view === "Language × deployment"
        ? r.optimization === opt
        : r.deployment === deploy),
  );
  const lines: Row[] = Array.from(
    new Set<string>(rows.map((r: Row) => r[type])),
  )
    .sort()
    .map((t) =>
      Object.fromEntries([
        ["treatment", t],
        ...rows
          .filter((r: Row) => r[type] === t)
          .map((r: Row) => [r.language, r.median]),
      ]),
    );
  return (
    <div>
      <div className="form-grid">
        <Select
          label="Statistical figure"
          values={[
            "Energy distributions",
            "Factor effect sizes",
            "Language × optimization",
            "Language × deployment",
          ]}
          value={view}
          change={set}
        />
        {view.includes("×") && (
          <>
            <Select
              label="Matched workers"
              value={workers}
              values={fields.concurrencies}
              change={setWorkers}
            />
            {type === "deployment" ? (
              <Select
                label="Matched optimization"
                value={opt}
                values={fields.optimizations}
                change={setOpt}
              />
            ) : (
              <Select
                label="Matched deployment"
                value={deploy}
                values={fields.deployments}
                change={setDeploy}
              />
            )}
          </>
        )}
      </div>
      {view === "Energy distributions" ? (
        <BoxPlots rows={data.plots.distribution} />
      ) : view === "Factor effect sizes" ? (
        data.plots.effects.length ? (
          <div style={{ height: 220 }}>
            <ResponsiveContainer>
              <BarChart data={data.plots.effects}>
                <XAxis dataKey="label" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#46b595" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p>No estimable effect sizes.</p>
        )
      ) : lines.length > 1 ? (
        <div style={{ height: 220 }}>
          <ResponsiveContainer>
            <LineChart data={lines}>
              <CartesianGrid stroke="#36465b" />
              <XAxis dataKey="treatment" />
              <YAxis unit=" J" />
              <Tooltip />
              {fields.languages.map((lang: string, i: number) => (
                <Line
                  key={lang}
                  dataKey={lang}
                  stroke={["#43bfa4", "#efa24f", "#67a8dc", "#d391bf"][i]}
                  connectNulls={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <p>At least two matched treatment levels are required.</p>
      )}
    </div>
  );
}

export function ModelDiagnostics({ model }: { model: Row }) {
  const points = Object.entries(model.importance).map(([name, value]) => ({
    name,
    value,
  }));
  return (
    <>
      <p>
        {model.validation} · {model.groups} independent configurations.
        Importance can be affected by correlated features.
      </p>
      {points.length > 0 && (
        <div style={{ height: 230 }}>
          <ResponsiveContainer>
            <BarChart data={points}>
              <XAxis dataKey="name" />
              <YAxis unit=" J" />
              <Tooltip />
              <Bar
                name="Permutation increase in MAE"
                dataKey="value"
                fill="#42bd9a"
              />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
      <div style={{ height: 200 }}>
        <ResponsiveContainer>
          <LineChart
            data={model.residuals.map((r: number, i: number) => ({
              observation: i + 1,
              residual: r,
            }))}
          >
            <XAxis dataKey="observation" />
            <YAxis unit=" J" />
            <Tooltip />
            <Line
              name="Actual minus predicted"
              dataKey="residual"
              dot={false}
              stroke="#efa24f"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </>
  );
}
