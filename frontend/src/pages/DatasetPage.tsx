import React, { useState, useEffect } from 'react';
import {
  FileSpreadsheet,
  FileCode,
  Filter,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';
import { api } from '../services/api';
import { EnergyBadge } from '../components/EnergyBadge';

export const DatasetPage: React.FC = () => {
  const [items, setItems] = useState<any[]>([]);
  const [totalCount, setTotalCount] = useState(0);
  const [loading, setLoading] = useState(false);

  // Filters
  const [selectedLanguage, setSelectedLanguage] = useState('');
  const [selectedWorkload, setSelectedWorkload] = useState('');
  const [selectedDeployment, setSelectedDeployment] = useState('');
  const [selectedDataSource, setSelectedDataSource] = useState('');

  const [page, setPage] = useState(0);
  const pageSize = 25;

  const fetchDataset = async () => {
    setLoading(true);
    try {
      const params: any = {
        limit: pageSize,
        offset: page * pageSize,
      };
      if (selectedLanguage) params.language = selectedLanguage;
      if (selectedWorkload) params.workload = selectedWorkload;
      if (selectedDeployment) params.deployment = selectedDeployment;
      if (selectedDataSource) params.data_source = selectedDataSource;

      const data = await api.getDataset(params);
      setItems(data.items);
      setTotalCount(data.total);
    } catch (err) {
      console.error('Failed to fetch dataset:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDataset();
  }, [page, selectedLanguage, selectedWorkload, selectedDeployment, selectedDataSource]);

  return (
    <div className="space-y-6 animate-in fade-in duration-300">
      {/* Header and Export Controls */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Benchmark Dataset</h2>
          <p className="text-xs text-slate-400 mt-1">
            Complete structured corpus of empirical energy and performance benchmark observations.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <a
            href={api.getExportCsvUrl()}
            download="greenbench_dataset.csv"
            className="flex items-center gap-1.5 px-3.5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white rounded-xl text-xs font-semibold border border-slate-700 transition"
          >
            <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-400" />
            <span>Export CSV</span>
          </a>

          <a
            href={api.getExportJsonUrl()}
            download="greenbench_dataset.json"
            className="flex items-center gap-1.5 px-3.5 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-emerald-900/40 transition"
          >
            <FileCode className="w-3.5 h-3.5" />
            <span>Export JSON</span>
          </a>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-4 shadow-lg space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
            <Filter className="w-3.5 h-3.5 text-emerald-400" />
            Dataset Query Filters
          </span>
          <span className="text-xs font-mono text-slate-400">
            {totalCount} Total Records Stored
          </span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <select
            value={selectedLanguage}
            onChange={(e) => { setSelectedLanguage(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Languages</option>
            <option value="Python">Python</option>
            <option value="Node.js">Node.js</option>
            <option value="Go">Go</option>
            <option value="Rust">Rust</option>
          </select>

          <select
            value={selectedWorkload}
            onChange={(e) => { setSelectedWorkload(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Workloads</option>
            <option value="Matrix Multiplication">Matrix Multiplication</option>
            <option value="Sorting">Sorting</option>
            <option value="JSON Parsing">JSON Parsing</option>
            <option value="Cryptographic Hashing">Cryptographic Hashing</option>
            <option value="File Processing">File Processing</option>
          </select>

          <select
            value={selectedDeployment}
            onChange={(e) => { setSelectedDeployment(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Deployments</option>
            <option value="Native">Native</option>
            <option value="Docker">Docker</option>
          </select>

          <select
            value={selectedDataSource}
            onChange={(e) => { setSelectedDataSource(e.target.value); setPage(0); }}
            className="bg-slate-850 border border-slate-700/80 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500"
          >
            <option value="">All Data Sources</option>
            <option value="REAL MEASUREMENT">REAL MEASUREMENT</option>
            <option value="DEMO DATA">DEMO DATA</option>
            <option value="UNAVAILABLE">UNAVAILABLE</option>
          </select>
        </div>
      </div>

      {/* Dataset Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-850 text-slate-400 uppercase font-semibold text-[10px] tracking-wider border-b border-slate-800">
              <tr>
                <th className="px-4 py-3.5">ID</th>
                <th className="px-4 py-3.5">Timestamp</th>
                <th className="px-4 py-3.5">Workload</th>
                <th className="px-4 py-3.5">Language</th>
                <th className="px-4 py-3.5">Deployment</th>
                <th className="px-4 py-3.5">Optimization</th>
                <th className="px-4 py-3.5">Concurrency</th>
                <th className="px-4 py-3.5">Execution Time</th>
                <th className="px-4 py-3.5">Energy</th>
                <th className="px-4 py-3.5">CPU %</th>
                <th className="px-4 py-3.5">Memory</th>
                <th className="px-4 py-3.5">Throughput</th>
                <th className="px-4 py-3.5">Source</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {loading ? (
                <tr>
                  <td colSpan={13} className="py-12 text-center text-slate-500">
                    <div className="flex items-center justify-center gap-2">
                      <div className="w-5 h-5 border-2 border-emerald-500/20 border-t-emerald-500 rounded-full animate-spin" />
                      <span>Loading dataset rows...</span>
                    </div>
                  </td>
                </tr>
              ) : items.length === 0 ? (
                <tr>
                  <td colSpan={13} className="py-12 text-center text-slate-500">
                    No benchmark records found.
                  </td>
                </tr>
              ) : (
                items.map((row) => (
                  <tr key={row.id} className="hover:bg-slate-800/40 transition">
                    <td className="px-4 py-3 font-mono text-slate-400">#{row.id}</td>
                    <td className="px-4 py-3 font-mono text-slate-400 text-[11px]">
                      {row.timestamp ? row.timestamp.replace('T', ' ').substring(0, 19) : ''}
                    </td>
                    <td className="px-4 py-3 font-medium text-white">{row.workload}</td>
                    <td className="px-4 py-3 font-semibold text-slate-200">{row.language}</td>
                    <td className="px-4 py-3 text-slate-400">{row.deployment}</td>
                    <td className="px-4 py-3 text-slate-400">{row.optimization}</td>
                    <td className="px-4 py-3 font-mono text-slate-300">C={row.concurrency}</td>
                    <td className="px-4 py-3 font-mono text-cyan-300 font-medium">
                      {row.execution_time_ms.toFixed(1)} ms
                    </td>
                    <td className="px-4 py-3 font-mono text-emerald-400 font-bold">
                      {row.energy_joules !== null ? `${row.energy_joules.toFixed(3)} J` : 'N/A'}
                    </td>
                    <td className="px-4 py-3 font-mono text-amber-300">{row.cpu_percent.toFixed(1)}%</td>
                    <td className="px-4 py-3 font-mono text-purple-300">{row.memory_mb.toFixed(1)} MB</td>
                    <td className="px-4 py-3 font-mono text-slate-200">
                      {row.throughput.toLocaleString()}
                    </td>
                    <td className="px-4 py-3">
                      <EnergyBadge source={row.data_source} />
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination Controls */}
        <div className="px-6 py-4 border-t border-slate-800 bg-slate-850 flex items-center justify-between text-xs text-slate-400">
          <div>
            Showing <span className="font-semibold text-white">{items.length}</span> of{' '}
            <span className="font-semibold text-white">{totalCount}</span> observations
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setPage(Math.max(0, page - 1))}
              disabled={page === 0}
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 disabled:opacity-40 transition flex items-center gap-1"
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
              className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 disabled:opacity-40 transition flex items-center gap-1"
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
