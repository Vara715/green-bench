import React, { useState, useEffect } from 'react';
import {
  Activity,
  Zap,
  TrendingUp,
  Percent,
  Sparkles,
  Info,
  Clock,
  Cpu,
  HardDrive
} from 'lucide-react';
import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ZAxis
} from 'recharts';
import { api } from '../services/api';
import type { StatisticsData } from '../types';
import { MetricCard } from '../components/MetricCard';

const WORKLOADS = ['Matrix Multiplication', 'Sorting', 'JSON Parsing', 'Cryptographic Hashing', 'File Processing'];

const describeR = (r: number | null) => {
  if (r === null) return 'undefined';
  const a = Math.abs(r);
  const size = a < 0.1 ? 'negligible' : a < 0.3 ? 'weak' : a < 0.5 ? 'moderate' : 'strong';
  return `${size} ${r >= 0 ? 'positive' : 'negative'}`;
};

export const EnergyAnalysisPage: React.FC = () => {
  const [workload, setWorkload] = useState('Matrix Multiplication');
  const [stats, setStats] = useState<StatisticsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      setLoading(true);
      try {
        const data = await api.getStatistics(workload);
        setStats(data);
      } catch (err) {
        console.error('Failed to fetch energy statistics:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, [workload]);

  if (loading || !stats) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-emerald-500/20 border-t-emerald-500 rounded-full animate-spin" />
          <p className="text-sm text-slate-400">Computing empirical energy distributions & correlations...</p>
        </div>
      </div>
    );
  }

  const { overall_energy, efficiency_by_language } = stats;

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Header */}
      <div className="border-b border-slate-800 pb-4">
        <h2 className="text-xl font-bold text-white tracking-tight">Statistical Energy Analysis</h2>
        <p className="text-xs text-slate-400 mt-1">
          Dispersion, energy efficiency, and Pearson linear correlation coefficients.
        </p>
        <div className="mt-3 flex items-center gap-2 text-xs">
          <label className="text-slate-400 font-semibold uppercase tracking-wider text-[10px]">Workload</label>
          <select
            value={workload}
            onChange={(e) => setWorkload(e.target.value)}
            className="bg-slate-850 border border-slate-700 rounded-lg px-3 py-1.5 text-slate-200"
          >
            {WORKLOADS.map((w) => (
              <option key={w} value={w}>{w}</option>
            ))}
          </select>
          <span className="text-slate-500">Statistics are computed within one workload so units are comparable.</span>
        </div>
      </div>

      {stats.sample_count === 0 && (
        <div className="bg-amber-950/30 border border-amber-800/60 rounded-xl p-5 text-sm text-amber-200">
          <span className="font-semibold block mb-1">No energy values in this view</span>
          Hardware energy measurement unavailable on this system (or no runs yet for this workload). Switch the data
          source in the header to <span className="font-mono">Demo data</span> to explore the seeded demonstration dataset.
        </div>
      )}

      {/* Energy Distribution Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Mean Energy"
          value={overall_energy.mean}
          unit="Joules"
          subtitle={`Across ${stats.sample_count} measured runs`}
          icon={<Zap className="w-5 h-5 text-emerald-400" />}
        />
        <MetricCard
          title="Minimum Energy"
          value={overall_energy.min}
          unit="Joules"
          subtitle="Optimal efficiency peak"
          icon={<TrendingUp className="w-5 h-5 text-cyan-400" />}
        />
        <MetricCard
          title="Maximum Energy"
          value={overall_energy.max}
          unit="Joules"
          subtitle="Highest workload demand"
          icon={<Zap className="w-5 h-5 text-amber-400" />}
        />
        <MetricCard
          title="Standard Deviation"
          value={overall_energy.std_dev}
          unit="σ (Joules)"
          subtitle="Dispersion across runs"
          icon={<Percent className="w-5 h-5 text-purple-400" />}
        />
      </div>

      {/* Pearson Correlations Panel */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-bold text-base text-white flex items-center gap-2">
              <Activity className="w-4 h-4 text-emerald-400" />
              Pearson Correlation Coefficients (r)
            </h3>
            <p className="text-xs text-slate-400">
              Evaluates linear association between Energy (J) and system performance metrics
            </p>
          </div>
          <span className="text-[10px] font-mono text-slate-400 bg-slate-800 px-2.5 py-1 rounded-lg border border-slate-700">
            Range: -1.0 to +1.0
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 pt-2">
          {[
            { key: 'energy_vs_execution_time', label: 'Energy vs. Execution Time', color: 'text-cyan-300' },
            { key: 'energy_vs_cpu_utilization', label: 'Energy vs. CPU Utilization', color: 'text-amber-300' },
            { key: 'energy_vs_memory_usage', label: 'Energy vs. Memory Usage', color: 'text-purple-300' },
            { key: 'energy_vs_throughput', label: 'Energy vs. Throughput', color: 'text-emerald-300' },
          ].map((c) => {
            const d = stats.correlation_details?.[c.key];
            const r = d?.r ?? null;
            return (
              <div key={c.key} className="bg-slate-850 p-4 rounded-xl border border-slate-800 space-y-1">
                <span className="text-[11px] text-slate-400 font-medium block">{c.label}</span>
                <div className="flex items-baseline gap-2">
                  <span className={`text-2xl font-bold font-mono ${c.color}`}>
                    {r === null ? 'n/a' : `${r > 0 ? '+' : ''}${r.toFixed(3)}`}
                  </span>
                  <span className="text-[10px] text-slate-400 font-medium">{describeR(r)}</span>
                </div>
                <p className="text-[10px] text-slate-500 mt-1 font-mono">
                  n = {d?.n ?? 0}{d?.p_value != null ? ` · p = ${d.p_value}` : ''}
                </p>
              </div>
            );
          })}
        </div>
        <p className="text-[10px] text-slate-500">
          r = Pearson linear correlation. p-values come from scipy.stats.pearsonr (H0: r = 0) and assume independent
          observations, which repeated runs are not, so treat them as exploratory. Correlation is not causation.
        </p>
      </div>

      {/* 4 Relationship Scatter Visualizations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 1. Energy vs Execution Time */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Clock className="w-4 h-4 text-cyan-400" />
                Energy vs. Execution Time
              </h3>
              <p className="text-xs text-slate-400">X: Execution Time (ms) | Y: Energy (J)</p>
            </div>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" dataKey="x" name="Time" unit="ms" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis type="number" dataKey="y" name="Energy" unit="J" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <ZAxis range={[40, 120]} />
                <Tooltip cursor={{ strokeDasharray: '3 3' }} contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }} />
                <Scatter name="Runs" data={stats.energy_vs_execution_time} fill="#06b6d4" opacity={0.8} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 2. CPU vs Energy */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Cpu className="w-4 h-4 text-amber-400" />
                CPU Utilization vs. Energy
              </h3>
              <p className="text-xs text-slate-400">X: CPU Load (%) | Y: Energy (J)</p>
            </div>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" dataKey="x" name="CPU" unit="%" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis type="number" dataKey="y" name="Energy" unit="J" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <ZAxis range={[40, 120]} />
                <Tooltip cursor={{ strokeDasharray: '3 3' }} contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }} />
                <Scatter name="Runs" data={stats.cpu_vs_energy} fill="#f59e0b" opacity={0.8} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 3. Memory vs Energy */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <HardDrive className="w-4 h-4 text-purple-400" />
                Memory Usage vs. Energy
              </h3>
              <p className="text-xs text-slate-400">X: Memory Footprint (MB) | Y: Energy (J)</p>
            </div>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" dataKey="x" name="Memory" unit="MB" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis type="number" dataKey="y" name="Energy" unit="J" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <ZAxis range={[40, 120]} />
                <Tooltip cursor={{ strokeDasharray: '3 3' }} contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }} />
                <Scatter name="Runs" data={stats.memory_vs_energy} fill="#a855f7" opacity={0.8} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 4. Throughput vs Energy */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-emerald-400" />
                Throughput vs. Energy
              </h3>
              <p className="text-xs text-slate-400">X: Throughput (Ops/s or MB/s) | Y: Energy (J)</p>
            </div>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 20, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" dataKey="x" name="Throughput" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <YAxis type="number" dataKey="y" name="Energy" unit="J" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <ZAxis range={[40, 120]} />
                <Tooltip cursor={{ strokeDasharray: '3 3' }} contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }} />
                <Scatter name="Runs" data={stats.throughput_vs_energy} fill="#10b981" opacity={0.8} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Energy Efficiency Summary Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="font-bold text-base text-white">
              Calculated Energy Efficiency (Throughput / Energy)
            </h3>
            <p className="text-xs text-slate-400">
              Throughput (MB/s or operations/s, depending on workload) per Joule, within the selected workload
            </p>
          </div>
          <span className="text-xs font-mono text-emerald-400 bg-emerald-950 px-2.5 py-1 rounded-lg border border-emerald-800">
            Efficiency = Throughput / Joule
          </span>
        </div>

        {stats.efficiency_note && <p className="text-xs text-amber-300 mb-3">{stats.efficiency_note}</p>}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-850 text-slate-400 uppercase font-semibold text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-4 py-3.5">Language</th>
                <th className="px-4 py-3.5">Average Energy</th>
                <th className="px-4 py-3.5">Average Execution Time</th>
                <th className="px-4 py-3.5">Average Throughput</th>
                <th className="px-4 py-3.5">Calculated Efficiency</th>
                <th className="px-4 py-3.5">Sample Size</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {efficiency_by_language.map((item) => (
                <tr key={item.language} className="hover:bg-slate-800/40 transition">
                  <td className="px-4 py-3.5 font-bold text-white flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-emerald-400" />
                    {item.language}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-emerald-400 font-bold">
                    {item.average_energy_joules.toFixed(3)} J
                  </td>
                  <td className="px-4 py-3.5 font-mono text-cyan-300">
                    {item.average_time_ms.toFixed(1)} ms
                  </td>
                  <td className="px-4 py-3.5 font-mono text-slate-200">
                    {item.average_throughput.toLocaleString()}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-emerald-300 font-bold">
                    {item.energy_efficiency.toLocaleString()} /J
                  </td>
                  <td className="px-4 py-3.5 font-mono text-slate-400">
                    {item.sample_count} runs
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Research Integrity & Correlation Notice */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 flex items-start gap-3 text-xs text-slate-400">
        <Info className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-slate-200 block mb-0.5">
            Statistical Rigor & Causation Disclaimer
          </span>
          <p>
            {stats.research_disclaimer} Basic Pearson correlations measure bivariate linear dependence only.
            GreenBench strictly avoids claiming causal mechanisms, universal runtime superiority, or generalizable
            statistical significance without rigorous multi-factor hypothesis testing and controlled hardware baselines.
          </p>
        </div>
      </div>
    </div>
  );
};
