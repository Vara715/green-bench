import { useEffect, useState } from "react";

export const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
export type Row = Record<string, any>;
export function url(path: string, params: Row = {}) {
  const u = new URL(BASE + "/api/" + path);
  Object.entries(params).forEach(([k, v]) => {
    if (v !== "" && v != null) u.searchParams.set(k, String(v));
  });
  return u.toString();
}
export async function request(path: string, body?: unknown, params?: Row) {
  const response = await fetch(
    url(path, params),
    body === undefined
      ? {}
      : {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        },
  );
  const result = await response.json();
  if (!response.ok)
    throw new Error(
      typeof result.detail === "string"
        ? result.detail
        : JSON.stringify(result.detail),
    );
  return result;
}
export function useResource(
  path: string,
  params: Row = {},
  token = 0,
  poll = 0,
) {
  const target = url(path, params);
  const [state, set] = useState<{ target: string; data: any; error: string }>({
    target: "",
    data: null,
    error: "",
  });
  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;
    async function load() {
      try {
        const r = await fetch(target);
        const v = await r.json();
        if (!r.ok)
          throw new Error(
            typeof v.detail === "string" ? v.detail : JSON.stringify(v.detail),
          );
        if (active) set({ target, data: v, error: "" });
      } catch (e) {
        if (active) set({ target, data: null, error: String(e) });
      }
      if (active && poll) timer = setTimeout(load, poll);
    }
    load();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [target, token, poll]);
  return state.target === target ? state : { target, data: null, error: "" };
}
export const languages = ["Python", "Node.js", "Go", "Rust"];
export const workloads = [
  "Matrix Multiplication",
  "Sorting",
  "JSON Parsing",
  "Cryptographic Hashing",
  "File Processing",
];
export const levels = ["O0", "O2", "O3"],
  deployments = ["Native", "Docker"],
  sizes = ["small", "standard", "large"];
export const fields: Row = {
  languages,
  workloads,
  optimizations: levels,
  concurrencies: [1, 2, 4, 8],
  deployments,
  sizes,
};
export const quick: Row = {
  mode: "quick",
  name: "Quick benchmark",
  languages: ["Python"],
  workloads: ["Sorting"],
  optimizations: ["O2"],
  concurrencies: [1],
  deployments: ["Native"],
  sizes: ["small"],
  repetitions: 3,
  seed: 42,
  warmups: 1,
  cooldown_seconds: 0,
  idle_seconds: 1,
  idle_windows: 3,
  timeout_seconds: 120,
};

export function human(s: string) {
  return s.replaceAll("_", " ");
}
export function format(v: any): string {
  if (v === null || v === undefined) return "—";
  if (typeof v === "number")
    return Number.isInteger(v)
      ? String(v)
      : v.toLocaleString(undefined, { maximumSignificantDigits: 5 });
  if (typeof v === "object") return JSON.stringify(v);
  return String(v);
}
export function useAction() {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [result, setResult] = useState<any>(null);
  async function run(fn: () => Promise<any>) {
    setBusy(true);
    setError("");
    setResult(null);
    try {
      const value = await fn();
      setResult(value);
      return value;
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }
  return {
    busy,
    error,
    result,
    run,
    clear: () => {
      setResult(null);
      setError("");
    },
  };
}
export function saveJson(value: unknown, name: string) {
  const href = URL.createObjectURL(
    new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
  );
  const a = document.createElement("a");
  a.href = href;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(href), 1000);
}
