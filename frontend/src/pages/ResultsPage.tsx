import React, { useState, useEffect } from 'react';
import {
  Search,
  Filter,
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  RefreshCw
} from 'lucide-react';
import { api } from '../services/api';
import type { FlatResult } from '../types';
import { StatusBadge } from '../components/StatusBadge';
import { EnergyBadge } from '../components/EnergyBadge';

export const ResultsPage: React.FC = () => {
  const [results, setResults] = useState<FlatResult[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [loading, setLoading] = useState(false);

  // Filters
  const [selectedLanguage, setSelectedLanguage] = useState<string>('');
  const [selectedWorkload, setSelectedWorkload] = useState<string>('');
  const [selectedDeployment, setSelectedDeployment] = useState<string>('');
  const [selectedOptimization, setSelectedOptimization] = useState<string>('');
  const [selectedConcurrency, setSelectedConcurrency] = useState<string>('');
  const [selectedDataSource, setSelectedDataSource] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState('');

  // Sorting & Pagination
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [page, setPage] = useState(0);
  const pageSize = 20;

  const fetchResults = async () => {
    setLoading(true);
    try {
      const params: Record<string, any> = {
        limit: pageSize,
        offset: page * pageSize,
        sort_by: sortBy,
        sort_order: sortOrder,
      };
      if (selectedLanguage) params.language = selectedLanguage;
      if (selectedWorkload) params.workload = selectedWorkload;
      if (selectedDeployment) params.deployment = selectedDeployment;
      if (selectedOptimization) params.optimization = selectedOptimization;
      if (selectedConcurrency) params.concurrency = parseInt(selectedConcurrency);
      if (selectedDataSource) params.data_source = selectedDataSource;
      if (searchQuery) params.search = searchQuery;

      const data = await api.getResults(params);
      setResults(data.items);
      setTotalCount(data.total);
    } catch (err) {
      console.error('Failed to fetch benchmark results:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchResults();
  }, [
    page,
    sortBy,
    sortOrder,
    selectedLanguage,
    selectedWorkload,
    selectedDeployment,
    selectedOptimization,
    selectedConcurrency,
    selectedDataSource,
  ]);

  const handleSort = (column: string) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
    setPage(0);
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(0);
    fetchResults();
  };

  const resetFilters = () => {
    setSelectedLanguage('');
    setSelectedWorkload('');
    setSelectedDeployment('');
    setSelectedOptimization('');
    setSelectedConcurrency('');
    setSelectedDataSource('');
    setSearchQuery('');
    setPage(0);
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Header and Controls */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Benchmark Results</h2>
          <p className="text-xs text-slate-400 mt-1">
            Empirical measurements of execution time, energy, CPU, memory, and throughput.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <form onSubmit={handleSearchSubmit} className="relative">
            <Search className="w-4 h-4 absolute left-3 top-2.5 text-slate-500" />
            <input
              type="text"
              placeholder="Search results..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9 pr-4 py-2 bg-slate-900 border border-slate-800 rounded-xl text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500 w-56 transition"
            />
          </form>

          <button
            onClick={fetchResults}
            disabled={loading}
            className="p-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 hover:text-white hover:border-slate-700 transition"
            title="Refresh"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin text-emerald-400' : ''}`} />
          </button>
        </div>
      </div>

      {/* Filter Badges Bar */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-4 shadow-lg space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
            <Filter className="w-3.5 h-3.5 text-emerald-400" />
            Filter By Parameters
          </span>
          <button
            onClick={resetFilters}
            className="text-xs text-slate-400 hover:text-emerald-400 font-medium transition"
          >
            Reset Filters
          </button>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 text-xs">
          {/* Language */}
          <select
            value={selectedLanguage}
            onChange={(e) => { setSelectedLanguage(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Languages</option>
            <option value="Python">Python</option>
            <option value="Node.js">Node.js</option>
            <option value="Go">Go</option>
            <option value="Rust">Rust</option>
          </select>

          {/* Workload */}
          <select
            value={selectedWorkload}
            onChange={(e) => { setSelectedWorkload(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Workloads</option>
            <option value="Matrix Multiplication">Matrix Multiplication</option>
            <option value="Sorting">Sorting</option>
            <option value="JSON Parsing">JSON Parsing</option>
            <option value="Cryptographic Hashing">Cryptographic Hashing</option>
            <option value="File Processing">File Processing</option>
          </select>

          {/* Deployment */}
          <select
            value={selectedDeployment}
            onChange={(e) => { setSelectedDeployment(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Deployments</option>
            <option value="Native">Native</option>
            <option value="Docker">Docker</option>
          </select>

          {/* Optimization */}
          <select
            value={selectedOptimization}
            onChange={(e) => { setSelectedOptimization(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Optimizations</option>
            <option value="Default">Default</option>
            <option value="Optimized">Optimized</option>
          </select>

          {/* Concurrency */}
          <select
            value={selectedConcurrency}
            onChange={(e) => { setSelectedConcurrency(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Concurrencies</option>
            <option value="1">Concurrency 1</option>
            <option value="2">Concurrency 2</option>
            <option value="4">Concurrency 4</option>
            <option value="8">Concurrency 8</option>
          </select>

          {/* Data Source */}
          <select
            value={selectedDataSource}
            onChange={(e) => { setSelectedDataSource(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Data Sources</option>
            <option value="REAL MEASUREMENT">REAL MEASUREMENT</option>
            <option value="DEMO DATA">DEMO DATA</option>
            <option value="UNAVAILABLE">UNAVAILABLE</option>
          </select>
        </div>
      </div>

      {/* Main Results Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-850 text-slate-400 uppercase font-semibold text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-4 py-3.5">Run #</th>
                <th className="px-4 py-3.5">Workload</th>
                <th className="px-4 py-3.5">Language</th>
                <th className="px-4 py-3.5">Env</th>
                <th
                  onClick={() => handleSort('execution_time_ms')}
                  className="px-4 py-3.5 cursor-pointer hover:text-white transition"
                >
                  <div className="flex items-center gap-1">
                    <span>Time (ms)</span>
                    <ArrowUpDown className="w-3 h-3 text-slate-500" />
                  </div>
                </th>
                <th
                  onClick={() => handleSort('energy_joules')}
                  className="px-4 py-3.5 cursor-pointer hover:text-white transition"
                >
                  <div className="flex items-center gap-1">
                    <span>Energy (J)</span>
                    <ArrowUpDown className="w-3 h-3 text-slate-500" />
                  </div>
                </th>
                <th className="px-4 py-3.5">Energy Source</th>
                <th
                  onClick={() => handleSort('cpu_percent')}
                  className="px-4 py-3.5 cursor-pointer hover:text-white transition"
                >
                  <div className="flex items-center gap-1">
                    <span>CPU %</span>
                    <ArrowUpDown className="w-3 h-3 text-slate-500" />
                  </div>
                </th>
                <th
                  onClick={() => handleSort('memory_mb')}
                  className="px-4 py-3.5 cursor-pointer hover:text-white transition"
                >
                  <div className="flex items-center gap-1">
                    <span>Memory</span>
                    <ArrowUpDown className="w-3 h-3 text-slate-500" />
                  </div>
                </th>
                <th
                  onClick={() => handleSort('throughput')}
                  className="px-4 py-3.5 cursor-pointer hover:text-white transition"
                >
                  <div className="flex items-center gap-1">
                    <span>Throughput</span>
                    <ArrowUpDown className="w-3 h-3 text-slate-500" />
                  </div>
                </th>
                <th className="px-4 py-3.5">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {loading ? (
                <tr>
                  <td colSpan={11} className="py-12 text-center text-slate-500">
                    <div className="flex items-center justify-center gap-2">
                      <div className="w-5 h-5 border-2 border-emerald-500/20 border-t-emerald-500 rounded-full animate-spin" />
                      <span>Loading records...</span>
                    </div>
                  </td>
                </tr>
              ) : results.length === 0 ? (
                <tr>
                  <td colSpan={11} className="py-12 text-center text-slate-500">
                    No benchmark records match the selected filters.
                  </td>
                </tr>
              ) : (
                results.map((r) => (
                  <tr key={r.run_id} className="hover:bg-slate-800/40 transition">
                    <td className="px-4 py-3 font-mono text-slate-400">
                      #{r.experiment_id}.{r.run_number}
                    </td>
                    <td className="px-4 py-3 font-medium text-white">{r.workload}</td>
                    <td className="px-4 py-3">
                      <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-200 font-semibold">
                        {r.language}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-slate-400">
                      {r.deployment} | {r.optimization} | C={r.concurrency}
                    </td>
                    <td className="px-4 py-3 font-mono text-cyan-300 font-medium">
                      {r.execution_time_ms.toFixed(1)}
                    </td>
                    <td className="px-4 py-3 font-mono text-emerald-400 font-bold">
                      {r.energy_joules !== null ? `${r.energy_joules.toFixed(3)} J` : 'N/A'}
                    </td>
                    <td className="px-4 py-3">
                      <EnergyBadge source={r.data_source} />
                    </td>
                    <td className="px-4 py-3 font-mono text-amber-300">
                      {r.cpu_percent.toFixed(1)}%
                    </td>
                    <td className="px-4 py-3 font-mono text-purple-300">
                      {r.memory_mb.toFixed(1)} MB
                    </td>
                    <td className="px-4 py-3 font-mono text-slate-200 font-medium">
                      {r.throughput.toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge status={r.status} />
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Footer */}
        <div className="px-6 py-4 border-t border-slate-800 bg-slate-850 flex items-center justify-between text-xs text-slate-400">
          <div>
            Showing <span className="font-semibold text-white">{results.length}</span> of{' '}
            <span className="font-semibold text-white">{totalCount}</span> benchmark records
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setPage(Math.max(0, page - 1))}
              disabled={page === 0}
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 disabled:opacity-40 disabled:hover:bg-slate-800 transition flex items-center gap-1"
            >
              <ChevronLeft className="w-3.5 h-3.5" />
              <span>Previous</span>
            </button>
            <span className="px-2 font-mono">
              Page {page + 1} of {Math.max(1, Math.ceil(totalCount / pageSize))}
            </span>
            <button
              onClick={() => setPage(page + 1)}
              disabled={(page + 1) * pageSize >= totalCount}
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 disabled:opacity-40 disabled:hover:bg-slate-800 transition flex items-center gap-1"
            >
              <span>Next</span>
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
