import React, { useState, useEffect } from 'react';
import {
  Zap,
  Clock,
  Cpu,
  HardDrive,
  Activity,
  Sparkles,
  Info,
  Loader2
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from 'recharts';
import { api } from '../services/api';
import type { ComparisonItem } from '../types';

const ALL_LANGUAGES = ['Python', 'Node.js', 'Go', 'Rust'];
const WORKLOAD_OPTIONS = [
  'Matrix Multiplication',
  'Sorting',
  'JSON Parsing',
  'Cryptographic Hashing',
  'File Processing'
];

export const ComparePage: React.FC = () => {
  const [selectedWorkload, setSelectedWorkload] = useState('Matrix Multiplication');
  const [selectedLanguages, setSelectedLanguages] = useState<string[]>(['Python', 'Node.js', 'Go', 'Rust']);
  const [deployment, setDeployment] = useState('Native');
  const [optimization, setOptimization] = useState('Default');
  const [concurrency, setConcurrency] = useState(1);

  const [comparisonData, setComparisonData] = useState<ComparisonItem[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchComparison = async () => {
    setLoading(true);
    try {
      const params: any = {
        deployment,
        optimization,
        concurrency,
      };
      if (selectedWorkload !== 'All Workloads') {
        params.workload = selectedWorkload;
      }
      if (selectedLanguages.length > 0) {
        params.languages = selectedLanguages;
      }

      const res = await api.compareLanguages(params);
      setComparisonData(res.comparison);
    } catch (err) {
      console.error('Failed to fetch comparison:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchComparison();
  }, [selectedWorkload, selectedLanguages, deployment, optimization, concurrency]);

  const toggleLanguage = (lang: string) => {
    if (selectedLanguages.includes(lang)) {
      if (selectedLanguages.length > 1) {
        setSelectedLanguages(selectedLanguages.filter((l) => l !== lang));
      }
    } else {
      setSelectedLanguages([...selectedLanguages, lang]);
    }
  };

  return (
    <div className="space-y-8 animate-in fade-in duration-300">
      {/* Header */}
      <div className="border-b border-slate-800 pb-4">
        <h2 className="text-xl font-bold text-white tracking-tight">Multi-Language Comparative Analysis</h2>
        <p className="text-xs text-slate-400 mt-1">
          Direct side-by-side empirical comparison across energy, execution time, CPU, memory, and throughput.
        </p>
      </div>

      {comparisonData.length > 0 && comparisonData.every((d) => d.energy_joules === null) && (
        <div className="bg-amber-950/30 border border-amber-800/60 rounded-xl px-4 py-3 text-xs text-amber-200">
          Hardware energy measurement unavailable on this system. Energy and efficiency charts are empty; the other metrics are real measurements.
        </div>
      )}
      {!loading && comparisonData.length === 0 && (
        <div className="bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 text-xs text-slate-300">
          No successful runs match this configuration in the selected data source. Run an experiment with these settings, or change the filters / data source.
        </div>
      )}

      {/* Control Panel */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-xs">
          {/* Workload Select */}
          <div>
            <label className="text-slate-400 block mb-1.5 font-semibold uppercase tracking-wider text-[10px]">
              Workload Filter
            </label>
            <select
              value={selectedWorkload}
              onChange={(e) => setSelectedWorkload(e.target.value)}
              className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
            >
              {WORKLOAD_OPTIONS.map((w) => (
                <option key={w} value={w}>{w}</option>
              ))}
            </select>
          </div>

          {/* Deployment */}
          <div>
            <label className="text-slate-400 block mb-1.5 font-semibold uppercase tracking-wider text-[10px]">
              Deployment Mode
            </label>
            <select
              value={deployment}
              onChange={(e) => setDeployment(e.target.value)}
              className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
            >
              <option value="Native">Native Execution</option>
              <option value="Docker">Docker Container</option>
            </select>
          </div>

          {/* Optimization */}
          <div>
            <label className="text-slate-400 block mb-1.5 font-semibold uppercase tracking-wider text-[10px]">
              Optimization Level
            </label>
            <select
              value={optimization}
              onChange={(e) => setOptimization(e.target.value)}
              className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
            >
              <option value="Default">Default</option>
              <option value="Optimized">Optimized</option>
            </select>
          </div>

          {/* Concurrency */}
          <div>
            <label className="text-slate-400 block mb-1.5 font-semibold uppercase tracking-wider text-[10px]">
              Concurrency (Workers)
            </label>
            <select
              value={concurrency}
              onChange={(e) => setConcurrency(parseInt(e.target.value))}
              className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-mono"
            >
              <option value={1}>1 Worker (Sequential)</option>
              <option value={2}>2 Workers</option>
              <option value={4}>4 Workers</option>
              <option value={8}>8 Workers</option>
            </select>
          </div>
        </div>

        {/* Language Filter Pills */}
        <div className="pt-2 border-t border-slate-800 flex items-center justify-between flex-wrap gap-2">
          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-400 font-medium">Compare Languages:</span>
            <div className="flex items-center gap-1.5">
              {ALL_LANGUAGES.map((lang) => {
                const active = selectedLanguages.includes(lang);
                return (
                  <button
                    key={lang}
                    onClick={() => toggleLanguage(lang)}
                    className={`px-3 py-1 rounded-lg text-xs font-semibold border transition ${
                      active
                        ? 'bg-emerald-600 text-white border-emerald-500 shadow-sm shadow-emerald-900/40'
                        : 'bg-slate-850 text-slate-400 border-slate-800 hover:text-white'
                    }`}
                  >
                    {lang}
                  </button>
                );
              })}
            </div>
          </div>

          <span className="text-xs text-slate-400 font-mono flex items-center gap-1.5">
            {loading && <Loader2 className="w-3.5 h-3.5 animate-spin text-emerald-400" />}
            <span>{comparisonData.length} Languages Measured</span>
          </span>
        </div>
      </div>

      {/* Dynamic Comparative Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 1. Energy Consumption */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Zap className="w-4 h-4 text-emerald-400" />
                Energy Consumption (Joules)
              </h3>
              <p className="text-xs text-slate-400">Average energy consumed during workload execution</p>
            </div>
            <span className="text-[10px] font-mono text-emerald-400 bg-emerald-950 px-2 py-0.5 rounded border border-emerald-800">
              Lower is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [`${val} J`, 'Energy']}
                />
                <Bar dataKey="energy_joules" name="Energy (J)" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 2. Execution Time */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Clock className="w-4 h-4 text-cyan-400" />
                Execution Time (Milliseconds)
              </h3>
              <p className="text-xs text-slate-400">Mean elapsed execution duration</p>
            </div>
            <span className="text-[10px] font-mono text-cyan-400 bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
              Lower is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [`${val} ms`, 'Time']}
                />
                <Bar dataKey="execution_time_ms" name="Time (ms)" fill="#06b6d4" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 3. CPU Utilization */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Cpu className="w-4 h-4 text-amber-400" />
                CPU Utilization (%)
              </h3>
              <p className="text-xs text-slate-400">Mean processor core usage during workload</p>
            </div>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [`${val}%`, 'CPU']}
                />
                <Bar dataKey="cpu_percent" name="CPU %" fill="#f59e0b" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 4. Memory Usage */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <HardDrive className="w-4 h-4 text-purple-400" />
                Memory Usage (MB)
              </h3>
              <p className="text-xs text-slate-400">Peak resident set size memory footprint</p>
            </div>
            <span className="text-[10px] font-mono text-purple-400 bg-purple-950 px-2 py-0.5 rounded border border-purple-800">
              Lower is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [`${val} MB`, 'Memory']}
                />
                <Bar dataKey="memory_mb" name="Memory (MB)" fill="#a855f7" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 5. Throughput */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Activity className="w-4 h-4 text-blue-400" />
                Throughput (Ops/sec or MB/s)
              </h3>
              <p className="text-xs text-slate-400">Computational throughput rate</p>
            </div>
            <span className="text-[10px] font-mono text-blue-400 bg-blue-950 px-2 py-0.5 rounded border border-blue-800">
              Higher is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [val.toLocaleString(), 'Throughput']}
                />
                <Bar dataKey="throughput" name="Throughput" fill="#3b82f6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* 6. Energy Efficiency */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-sm text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-emerald-400" />
                Energy Efficiency (Throughput / Joule)
              </h3>
              <p className="text-xs text-slate-400">Total computational work accomplished per Joule of energy</p>
            </div>
            <span className="text-[10px] font-mono text-emerald-400 bg-emerald-950 px-2 py-0.5 rounded border border-emerald-800">
              Higher is Better
            </span>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="language" stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <YAxis stroke="#64748b" tick={{ fill: '#94a3b8', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  labelStyle={{ color: '#f8fafc', fontWeight: 'bold' }}
                  formatter={(val: any) => [val ? val.toLocaleString() : 'N/A', 'Efficiency']}
                />
                <Bar dataKey="energy_efficiency" name="Efficiency (Ops/J)" fill="#059669" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Comparison Summary Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
        <h3 className="font-bold text-base text-white mb-4">Empirical Comparison Table</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-850 text-slate-400 uppercase font-semibold text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-4 py-3.5">Language</th>
                <th className="px-4 py-3.5">Execution Time</th>
                <th className="px-4 py-3.5">Energy Consumed</th>
                <th className="px-4 py-3.5">CPU Utilization</th>
                <th className="px-4 py-3.5">Memory Usage</th>
                <th className="px-4 py-3.5">Throughput</th>
                <th className="px-4 py-3.5">Energy Efficiency</th>
                <th className="px-4 py-3.5">Sample Size</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {comparisonData.map((item) => (
                <tr key={item.language} className="hover:bg-slate-800/40 transition">
                  <td className="px-4 py-3.5 font-bold text-white flex items-center gap-2">
                    <span className="w-2 h-2 rounded-full bg-emerald-400" />
                    {item.language}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-cyan-300">
                    {item.execution_time_ms.toFixed(1)} ms
                  </td>
                  <td className="px-4 py-3.5 font-mono text-emerald-400 font-bold">
                    {item.energy_joules !== null ? `${item.energy_joules.toFixed(3)} J` : 'N/A'}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-amber-300">
                    {item.cpu_percent.toFixed(1)}%
                  </td>
                  <td className="px-4 py-3.5 font-mono text-purple-300">
                    {item.memory_mb.toFixed(1)} MB
                  </td>
                  <td className="px-4 py-3.5 font-mono text-slate-200">
                    {item.throughput.toLocaleString()}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-emerald-300 font-semibold">
                    {item.energy_efficiency ? `${item.energy_efficiency.toLocaleString()} ops/J` : 'N/A'}
                  </td>
                  <td className="px-4 py-3.5 font-mono text-slate-400">
                    {item.sample_size} runs
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Research Integrity Callout Box */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 flex items-start gap-3 text-xs text-slate-400">
        <Info className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-slate-200 block mb-0.5">
            Academic Research Integrity Notice
          </span>
          <p>
            Empirical efficiency findings reflect specific algorithm implementations, compiler optimizations,
            garbage collection policies, and host architecture characteristics. GreenBench does not assert
            that any programming language is universally superior in energy consumption across unmeasured workloads.
          </p>
        </div>
      </div>
    </div>
  );
};
