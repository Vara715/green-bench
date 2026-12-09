import { format, human } from "../services/research";
import type { ReactNode } from "react";
import type { Row } from "../services/research";
export function Select({
  label,
  value,
  values,
  change,
  all = false,
}: {
  label: string;
  value: string;
  values: (string | number)[];
  change: (v: string) => void;
  all?: boolean;
}) {
  return (
    <label>
      {label}
      <select value={value} onChange={(e) => change(e.target.value)}>
        {all && <option value="">All</option>}
        {values.map((v) => (
          <option key={v}>{v}</option>
        ))}
      </select>
    </label>
  );
}
export function NumberField({
  label,
  value,
  change,
  min,
  max,
  step = 1,
}: {
  label: string;
  value: any;
  change: (v: number | string) => void;
  min?: number;
  max?: number;
  step?: number | string;
}) {
  return (
    <label>
      {label}
      <input
        type="number"
        step={step}
        min={min}
        max={max}
        value={value ?? ""}
        onChange={(e) =>
          change(e.target.value === "" ? "" : Number(e.target.value))
        }
      />
    </label>
  );
}
export function Table({
  rows,
  columns,
  caption,
}: {
  rows: Row[];
  columns?: string[];
  caption?: string;
}) {
  if (!rows.length)
    return <p className="empty">No records match this selection.</p>;
  const keys = columns ?? Object.keys(rows[0]);
  return (
    <div className="table-wrap">
      <table>
        {caption && <caption>{caption}</caption>}
        <thead>
          <tr>
            {keys.map((k) => (
              <th key={k}>{human(k)}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {keys.map((k) => (
                <td key={k}>
                  {typeof r[k] === "object" && r[k] !== null ? (
                    <details>
                      <summary>Details</summary>
                      <pre>{JSON.stringify(r[k], null, 2)}</pre>
                    </details>
                  ) : (
                    format(r[k])
                  )}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export function Detail({ title, data }: { title: string; data: unknown }) {
  return (
    <details>
      <summary>{title}</summary>
      <pre>{JSON.stringify(data, null, 2)}</pre>
    </details>
  );
}
export function Panel({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="research-panel">
      <h3>{title}</h3>
      {children}
    </section>
  );
}
export function Notice({
  error,
  loading,
}: {
  error?: string;
  loading?: boolean;
}) {
  return error ? (
    <p role="alert" className="error">
      {error}
    </p>
  ) : loading ? (
    <p role="status">Loading…</p>
  ) : null;
}
