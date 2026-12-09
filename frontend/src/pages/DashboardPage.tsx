import React from 'react';
import {
  Layers,
  Code2,
  Clock,
  Zap,
  Cpu,
  PlayCircle,
  Activity,
  ArrowRight
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ScatterChart,
  Scatter,
  ZAxis
} from 'recharts';
import type { DashboardData } from '../types';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';

interface DashboardPageProps {
  data: DashboardData | null;
  loading: boolean;
  onNavigateToRun: () => void;
  onNavigateToResults: () => void;
}

export const DashboardPage: React.FC<DashboardPageProps> = ({
  data,
  loading,
  onNavigateToRun,
  onNavigateToResults
}) => {
  if (loading || !data) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-emerald-500/20 border-t-emerald-500 rounded-full animate-spin" />
          <p className="text-sm text-slate-400">Loading GreenBench empirical telemetry...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Hero / Quick Action Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-850 to-emerald-950/40 border border-slate-800 rounded-2xl p-6 relative overflow-hidden flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="space-y-1 z-10 max-w-2xl">
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded-full bg-emerald-500/20 border border-emerald-500/30 text-emerald-400 text-xs font-semibold uppercase tracking-wider">
              Empirical Benchmarking
            </span>
          </div>
          <h2 className="text-xl font-bold text-white tracking-tight">
            Software Energy Consumption Analysis & Prediction
          </h2>
          <p className="text-xs text-slate-400">
            Systematic evaluation of programming language efficiency across deterministic computational workloads, compiler optimizations, and concurrency levels.
          </p>
        </div>
        <div className="z-10 shrink-0">
          <button
            onClick={onNavigateToRun}
            className="flex items-center gap-2 px-5 py-3 bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-sm rounded-xl shadow-lg shadow-emerald-900/50 hover:scale-[1.02] active:scale-[0.98] transition"
          >
            <PlayCircle className="w-5 h-5" />
            <span>Run New Experiment</span>
          </button>
        </div>
      </div>

      {data.average_energy_joules === null && data.total_runs > 0 && (
        <div className="bg-amber-950/30 border border-amber-800/60 rounded-xl px-4 py-3 text-xs text-amber-200">
          Hardware energy measurement unavailable on this system. Execution time, CPU, memory and throughput are real measurements; energy values are not shown.
        </div>
      )}

      {/* KPI Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <MetricCard
          title="Total Experiments"
          value={data.total_experiments}
          subtitle={`${data.total_runs} benchmark runs`}
          icon={<Layers className="w-5 h-5" />}
        />
        <MetricCard
          title="Workloads Tested"
          value={data.workloads_tested}
          subtitle="Out of 5 core workloads"
          icon={<Activity className="w-5 h-5" />}
        />
        <MetricCard
          title="Languages Tested"
          value={data.languages_tested}
          subtitle="Python, Node, Go, Rust"
          icon={<Code2 className="w-5 h-5" />}
        />
        <MetricCard
          title="Average Energy"
          value={data.average_energy_joules !== null ? data.average_energy_joules : 'N/A'}
          unit={data.average_energy_joules !== null ? 'Joules' : undefined}
          subtitle="Per benchmark run"
          icon={<Zap className="w-5 h-5" />}
        />
        <MetricCard
          title="Avg Execution Time"
          value={data.average_execution_time_ms}
          unit="ms"
          subtitle="Per benchmark run"
          icon={<Clock className="w-5 h-5" />}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Chart 1: Energy Consumption by Language */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Zap className="w-4 h-4 text-emerald-400" />
                Energy Consumption by Language
              </h3>
              <p className="text-xs text-slate-400">Synthetic sorting reference · native, default profile, one worker</p>
            </div>
            <span className="text-[10px] font-mono text-emerald-400 bg-emerald-950 px-2 py-0.5 rounded border border-emerald-800">
              Lower is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.energy_by_language} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [`${val} Joules`, 'Energy']}
                />
                <Bar dataKey="energy_joules" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2: Execution Time by Language */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Clock className="w-4 h-4 text-cyan-400" />
                Execution Time by Language
              </h3>
              <p className="text-xs text-slate-400">Average duration in milliseconds</p>
            </div>
            <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
              Lower is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.execution_time_by_language} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [`${val} ms`, 'Time']}
                />
                <Bar dataKey="execution_time_ms" fill="#06b6d4" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 3: Energy vs Execution Time (Scatter) */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Activity className="w-4 h-4 text-emerald-400" />
                Energy vs. Execution Time Distribution
              </h3>
              <p className="text-xs text-slate-400">Correlation across benchmark runs (Time [ms] vs Energy [J])</p>
            </div>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis
                  type="number"
                  dataKey="execution_time_ms"
                  name="Time"
                  unit="ms"
                  stroke="#64748b"
                  tick={{ fill: '#94a3b8', fontSize: 11 }}
                />
                <YAxis
                  type="number"
                  dataKey="energy_joules"
                  name="Energy"
                  unit="J"
                  stroke="#64748b"
                  tick={{ fill: '#94a3b8', fontSize: 11 }}
                />
                <ZAxis range={[40, 160]} />
                <Tooltip
                  cursor={{ strokeDasharray: '3 3' }}
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any, name: any) => [val, name]}
                />
                <Scatter name="Runs" data={data.energy_vs_time} fill="#34d399" opacity={0.8} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 4 & 5: CPU Utilization and Memory Usage */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Cpu className="w-4 h-4 text-amber-400" />
                Resource Utilization by Language
              </h3>
              <p className="text-xs text-slate-400">Average CPU % and Resident Set Memory (MB)</p>
            </div>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.resource_utilization} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                />
                <Bar dataKey="cpu_percent" name="CPU %" fill="#f59e0b" radius={[4, 4, 0, 0]} />
                <Bar dataKey="memory_mb" name="Memory (MB)" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Recent Experiments Table */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h3 className="font-bold text-base text-white">Recent Experiments</h3>
            <p className="text-xs text-slate-400">Latest benchmark configurations and measured metrics</p>
          </div>
          <button
            onClick={onNavigateToResults}
            className="flex items-center gap-1.5 text-xs font-semibold text-emerald-400 hover:text-emerald-300 transition"
          >
            <span>View All Results</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-800/60 text-slate-400 uppercase font-semibold text-[10px] tracking-wider">
              <tr>
                <th className="px-4 py-3 rounded-l-lg">ID</th>
                <th className="px-4 py-3">Workload</th>
                <th className="px-4 py-3">Language</th>
                <th className="px-4 py-3">Deployment</th>
                <th className="px-4 py-3">Config</th>
                <th className="px-4 py-3">Avg Time</th>
                <th className="px-4 py-3">Avg Energy</th>
                <th className="px-4 py-3">Runs</th>
                <th className="px-4 py-3 rounded-r-lg">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {data.recent_experiments.map((exp) => (
                <tr key={exp.id} className="hover:bg-slate-800/40 transition">
                  <td className="px-4 py-3.5 font-mono text-slate-400">#{exp.id}</td>
                  <td className="px-4 py-3.5 font-medium text-white">{exp.workload}</td>
                  <td className="px-4 py-3.5">
                    <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-200 font-medium">
                      {exp.language}
                    </span>
                  </td>
                  <td className="px-4 py-3.5 text-slate-400">{exp.deployment}</td>
                  <td className="px-4 py-3.5 text-slate-400">
                    {exp.optimization} | C={exp.concurrency}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-slate-200">
                    {exp.avg_time_ms.toFixed(1)} ms
                  </td>
                  <td className="px-4 py-3.5 font-mono text-emerald-400">
                    {exp.avg_energy_joules !== null ? `${exp.avg_energy_joules.toFixed(2)} J` : 'N/A'}
                  </td>
                  <td className="px-4 py-3.5 text-slate-400">{exp.runs_count}</td>
                  <td className="px-4 py-3.5">
                    <StatusBadge status={exp.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
