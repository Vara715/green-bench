import React from "react";
import {
  LayoutDashboard,
  PlayCircle,
  Cpu,
  FileSpreadsheet,
  BarChart3,
  Activity,
  Sparkles,
  Database,
  Leaf,
  Info,
} from "lucide-react";

interface SidebarProps {
  currentTab: string;
  setCurrentTab: (tab: string) => void;
  onOpenSystemInfo: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  currentTab,
  setCurrentTab,
  onOpenSystemInfo,
}) => {
  const navItems = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "run", label: "Run Experiment", icon: PlayCircle },
    { id: "campaigns", label: "Research campaigns", icon: PlayCircle },
    { id: "benchmarks", label: "Benchmarks", icon: Cpu },
    { id: "results", label: "Results", icon: FileSpreadsheet },
    { id: "compare", label: "Compare", icon: BarChart3 },
    { id: "analysis", label: "Energy Analysis", icon: Activity },
    { id: "hypotheses", label: "Hypothesis testing", icon: Activity },
    { id: "training", label: "Model training", icon: Cpu },
    { id: "prediction", label: "Prediction", icon: Sparkles },
    { id: "recommendations", label: "Recommendations", icon: Sparkles },
    { id: "reports", label: "Research reports", icon: FileSpreadsheet },
    { id: "dataset", label: "Dataset", icon: Database },
  ];

  return (
    <aside className="w-16 lg:w-60 bg-slate-900 border-r border-slate-800 flex flex-col h-screen select-none shrink-0">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-800 flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-emerald-500 to-emerald-700 flex items-center justify-center shadow-lg shadow-emerald-500/20 text-white font-bold">
          <Leaf className="w-5 h-5" />
        </div>
        <div className="hidden lg:block">
          <h1 className="font-bold text-lg text-white tracking-tight flex items-center gap-1.5">
            GreenBench
            <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800/80 font-mono">
              Lab
            </span>
          </h1>
          <p className="text-[11px] text-slate-400 font-medium">
            Software Energy Framework
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentTab === item.id;
          return (
            <div key={item.id}>
              {(
                {
                  dashboard: "Overview",
                  run: "Experiments",
                  compare: "Research analysis",
                  training: "Machine learning",
                  reports: "Data and reporting",
                } as Record<string, string>
              )[item.id] && (
                <p className="hidden lg:block text-xs text-slate-400 px-3 pt-3 pb-1">
                  {
                    (
                      {
                        dashboard: "Overview",
                        run: "Experiments",
                        compare: "Research analysis",
                        training: "Machine learning",
                        reports: "Data and reporting",
                      } as Record<string, string>
                    )[item.id]
                  }
                </p>
              )}
              <button
                aria-label={item.label}
                title={item.label}
                onClick={() => setCurrentTab(item.id)}
                className={`w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? "bg-emerald-600 text-white shadow-md shadow-emerald-900/30"
                    : "text-slate-400 hover:text-white hover:bg-slate-800/60"
                }`}
              >
                <Icon
                  className={`w-4 h-4 ${isActive ? "text-white" : "text-slate-400"}`}
                />
                <span className="hidden lg:inline">{item.label}</span>
              </button>
            </div>
          );
        })}
      </nav>

      {/* Footer System Telemetry Button */}
      <div className="p-3 border-t border-slate-800">
        <button
          onClick={onOpenSystemInfo}
          className="w-full flex items-center justify-between p-3 rounded-xl bg-slate-850 hover:bg-slate-800 border border-slate-800 transition text-left group"
        >
          <div className="flex items-center gap-2.5">
            <div className="relative">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 block animate-pulse" />
            </div>
            <div>
              <span className="text-xs font-semibold text-slate-200 block group-hover:text-emerald-400 transition">
                Host Environment
              </span>
              <span className="text-[11px] text-slate-400">
                View Runtimes & RAPL
              </span>
            </div>
          </div>
          <Info className="w-4 h-4 text-slate-500 group-hover:text-slate-300 transition" />
        </button>
      </div>
    </aside>
  );
};
