import { useState } from "react";
import { Sidebar } from "./components/Sidebar";
import { Header } from "./components/Header";
import { SystemInfoModal } from "./components/SystemInfoModal";
import { DashboardPage } from "./pages/DashboardPage";
import { Configure, CampaignDetail, Benchmarks } from "./pages/CampaignPages";
import { ResearchAnalysis, ResearchDashboard } from "./pages/ResearchAnalysis";
import { ResearchDataset } from "./pages/ResearchDataset";
import { useResource } from "./services/research";
import type { Row } from "./services/research";
import type { DataSourceView } from "./services/api";
import { Notice, Panel } from "./components/ResearchControls";

const titles: Record<string, string> = {
  dashboard: "Dashboard",
  run: "Run experiment",
  campaigns: "Research campaigns",
  benchmarks: "Benchmarks",
  results: "Trial results",
  compare: "Matched comparison",
  analysis: "Energy analysis",
  hypotheses: "Hypothesis testing",
  training: "Model training",
  prediction: "Energy prediction",
  recommendations: "Recommendations",
  dataset: "Research dataset",
  reports: "Research reports",
};
export function App() {
  const [tab, go] = useState("dashboard"),
    [source, setSource] = useState<DataSourceView>("LIVE"),
    [modal, show] = useState(false),
    [version, refresh] = useState(0),
    [selected, select] = useState("");
  const sys = useResource("system-info", {}, version),
    c = useResource("campaigns", {}, version, 5000);
  const demo = source === "DEMO DATA";
  const id = c.data?.some((r: Row) => r.id === selected)
    ? selected
    : (c.data?.[0]?.id ?? "");
  const dataset = ["dataset", "results"].includes(tab);
  function open(id: string) {
    setSource("LIVE");
    select(id);
    go("campaigns");
    refresh((v) => v + 1);
  }
  function navigate(tab: string) {
    if (!["dashboard", "results", "dataset"].includes(tab)) setSource("LIVE");
    go(tab);
  }
  const scoped = !["dashboard", "run", "benchmarks"].includes(tab) && !demo;
  return (
    <div className="flex h-screen bg-[#0b0f19] text-slate-100 overflow-hidden">
      <Sidebar
        currentTab={tab}
        setCurrentTab={navigate}
        onOpenSystemInfo={() => show(true)}
      />
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header
          title={titles[tab]}
          subtitle="GreenBench research workspace"
          systemInfo={sys.data}
          source={source}
          onSourceChange={(s) => {
            setSource(s);
            if (s === "DEMO DATA") go("dashboard");
          }}
          onRunNewClick={tab === "run" ? undefined : () => navigate("run")}
          onRefresh={() => refresh((v) => v + 1)}
        />
        <div className={"provenance " + (demo ? "synthetic" : "")}>
          {demo
            ? "DEMO DATA · Deterministic synthetic observations for demonstration."
            : "Research data · Verified workloads and recorded trial outcomes."}
        </div>
        <main className="research flex-1 overflow-auto" key={source + tab}>
          <Notice error={sys.error || c.error} />
          {scoped && (
            <Panel title="Campaign">
              <label>
                Selected campaign
                <select value={id} onChange={(e) => select(e.target.value)}>
                  {!c.data?.length && <option value="">No campaigns</option>}
                  {c.data?.map((r: Row) => (
                    <option key={r.id} value={r.id}>
                      {r.name} · {r.id.slice(0, 8)}
                    </option>
                  ))}
                </select>
              </label>
              {!id && (
                <button onClick={() => navigate("run")}>
                  Configure an experiment
                </button>
              )}
            </Panel>
          )}
          {tab === "dashboard" &&
            (demo ? (
              <Demo version={version} navigate={navigate} />
            ) : (
              <ResearchDashboard version={version} open={open} />
            ))}
          {tab === "run" && <Configure created={open} />}
          {tab === "benchmarks" && <Benchmarks />}
          {tab === "campaigns" && id && (
            <CampaignDetail
              id={id}
              key={id}
              changed={() => refresh((v) => v + 1)}
            />
          )}
          {dataset && (
            <ResearchDataset
              key={id + source}
              id={demo ? "" : id}
              source={source}
            />
          )}
          {scoped && id && !dataset && tab !== "campaigns" && (
            <ResearchAnalysis key={id + tab} tab={tab} id={id} />
          )}
        </main>
      </div>
      <SystemInfoModal
        isOpen={modal}
        onClose={() => show(false)}
        info={sys.data}
      />
    </div>
  );
}
function Demo({
  version,
  navigate,
}: {
  version: number;
  navigate: (s: string) => void;
}) {
  const s = useResource("dashboard", { data_source: "DEMO DATA" }, version);
  return s.error ? (
    <Notice error={s.error} />
  ) : (
    <DashboardPage
      data={s.data}
      loading={!s.data}
      onNavigateToRun={() => navigate("run")}
      onNavigateToResults={() => navigate("results")}
    />
  );
}
export default App;
