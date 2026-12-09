import React, { useState, useEffect } from 'react';
import {
  Sparkles,
  Zap,
  RefreshCw,
  Info
} from 'lucide-react';
import { api } from '../services/api';
import type { PredictionResult } from '../types';

const WORKLOADS = [
  'Matrix Multiplication',
  'Sorting',
  'JSON Parsing',
  'Cryptographic Hashing',
  'File Processing'
];

const LANGUAGES = ['Python', 'Node.js', 'Go', 'Rust'];
const DEPLOYMENTS = ['Native', 'Docker'];
const OPTIMIZATIONS = ['Default', 'Optimized'];
const CONCURRENCIES = [1, 2, 4, 8];

export const PredictionPage: React.FC = () => {
  // Form State
  const [workload, setWorkload] = useState('Matrix Multiplication');
  const [language, setLanguage] = useState('Python');
  const [deployment, setDeployment] = useState('Native');
  const [optimization, setOptimization] = useState('Default');
  const [concurrency, setConcurrency] = useState(1);
  const [executionTimeMs, setExecutionTimeMs] = useState(2500);
  const [cpuPercent, setCpuPercent] = useState(95.0);
  const [memoryMb, setMemoryMb] = useState(65.0);
  const [throughput, setThroughput] = useState(21600);

  // Model & Prediction State
  const [modelMetrics, setModelMetrics] = useState<any>(null);
  const [prediction, setPrediction] = useState<PredictionResult | null>(null);
  const [isPredicting, setIsPredicting] = useState(false);
  const [isRetraining, setIsRetraining] = useState(false);

  const fetchModelMetrics = async () => {
    try {
      const res = await api.trainModel();
      setModelMetrics(res);
    } catch (err) {
      console.error('Failed to train/fetch model:', err);
    }
  };

  useEffect(() => {
    fetchModelMetrics();
  }, []);

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsPredicting(true);
    try {
      const res = await api.predictEnergy({
        workload,
        language,
        deployment,
        optimization,
        concurrency,
        execution_time_ms: Number(executionTimeMs),
        cpu_percent: Number(cpuPercent),
        memory_mb: Number(memoryMb),
        throughput: Number(throughput)
      });
      setPrediction(res);
    } catch (err) {
      console.error('Failed to predict energy:', err);
    } finally {
      setIsPredicting(false);
    }
  };

  const handleRetrain = async () => {
    setIsRetraining(true);
    try {
      const res = await api.trainModel();
      setModelMetrics(res);
    } catch (err) {
      console.error('Failed to retrain model:', err);
    } finally {
      setIsRetraining(false);
    }
  };

  // Quick Presets
  const applyPreset = (preset: 'python_mm' | 'rust_mm' | 'node_json' | 'go_sort') => {
    if (preset === 'python_mm') {
      setWorkload('Matrix Multiplication');
      setLanguage('Python');
      setDeployment('Native');
      setOptimization('Default');
      setConcurrency(1);
      setExecutionTimeMs(3200);
      setCpuPercent(98.2);
      setMemoryMb(62.4);
      setThroughput(16875);
    } else if (preset === 'rust_mm') {
      setWorkload('Matrix Multiplication');
      setLanguage('Rust');
      setDeployment('Native');
      setOptimization('Optimized');
      setConcurrency(1);
      setExecutionTimeMs(190);
      setCpuPercent(99.0);
      setMemoryMb(22.0);
      setThroughput(284000);
    } else if (preset === 'node_json') {
      setWorkload('JSON Parsing');
      setLanguage('Node.js');
      setDeployment('Native');
      setOptimization('Default');
      setConcurrency(1);
      setExecutionTimeMs(520);
      setCpuPercent(88.5);
      setMemoryMb(85.0);
      setThroughput(144230);
    } else if (preset === 'go_sort') {
      setWorkload('Sorting');
      setLanguage('Go');
      setDeployment('Native');
      setOptimization('Default');
      setConcurrency(2);
      setExecutionTimeMs(280);
      setCpuPercent(95.0);
      setMemoryMb(48.0);
      setThroughput(3571428);
    }
  };

  return (
    <div className="space-y-8 max-w-5xl mx-auto animate-in fade-in duration-300">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <h2 className="text-xl font-bold text-white tracking-tight">Machine Learning Energy Predictor</h2>
          <p className="text-xs text-slate-400 mt-1">
            Empirical Linear Regression baseline model trained on multidimensional benchmark telemetry.
          </p>
        </div>

        <button
          onClick={handleRetrain}
          disabled={isRetraining}
          className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-800 text-xs font-semibold text-slate-300 hover:text-white transition disabled:opacity-50"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isRetraining ? 'animate-spin text-emerald-400' : ''}`} />
          <span>Retrain Model on Dataset</span>
        </button>
      </div>

      {/* Model Performance Overview */}
      {modelMetrics && (
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
              Scikit-Learn Baseline Model Performance
            </span>
            <span className="px-2.5 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-mono">
              Model: LinearRegression (OLS)
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div className="bg-slate-850 p-3 rounded-xl border border-slate-800">
              <span className="text-slate-400 text-[10px] uppercase font-semibold block">MAE (cross-validated)</span>
              <span className="text-lg font-bold font-mono text-cyan-300 mt-0.5 block">
                {modelMetrics.mae ?? '—'}{modelMetrics.mae != null ? ' J' : ''}
              </span>
            </div>
            <div className="bg-slate-850 p-3 rounded-xl border border-slate-800">
              <span className="text-slate-400 text-[10px] uppercase font-semibold block">RMSE (cross-validated)</span>
              <span className="text-lg font-bold font-mono text-amber-300 mt-0.5 block">
                {modelMetrics.rmse ?? '—'}{modelMetrics.rmse != null ? ' J' : ''}
              </span>
            </div>
            <div className="bg-slate-850 p-3 rounded-xl border border-slate-800">
              <span className="text-slate-400 text-[10px] uppercase font-semibold block">R² (cross-validated)</span>
              <span className="text-lg font-bold font-mono text-emerald-400 mt-0.5 block">
                {modelMetrics.r2_score ?? '—'}
              </span>
            </div>
            <div className="bg-slate-850 p-3 rounded-xl border border-slate-800">
              <span className="text-slate-400 text-[10px] uppercase font-semibold block">Training Samples</span>
              <span className="text-lg font-bold font-mono text-white mt-0.5 block">
                {modelMetrics.samples_count} runs
              </span>
            </div>
          </div>
          <div className="text-[11px] text-slate-400 space-y-1">
            <p>
              Trained on: <span className="font-mono text-slate-200">{modelMetrics.data_source ?? '—'}</span>
              {modelMetrics.evaluation && modelMetrics.evaluation !== 'none' && <> · Evaluation: {modelMetrics.evaluation}</>}
              {modelMetrics.train_r2 != null && <> · In-sample R²: {modelMetrics.train_r2} (optimistic, shown for reference)</>}
            </p>
            {modelMetrics.is_prototype && (
              <p className="text-amber-300">
                Prototype model: {modelMetrics.status === 'INSUFFICIENT_DATA' ? 'not trained (insufficient data).' : 'small dataset, interpret metrics with caution.'}
              </p>
            )}
            <p className="text-slate-500">{modelMetrics.disclaimer}</p>
          </div>
        </div>
      )}

      {/* Quick Presets Bar */}
      <div className="flex items-center gap-2 overflow-x-auto text-xs">
        <span className="text-slate-400 font-medium shrink-0">Quick Presets:</span>
        <button
          onClick={() => applyPreset('python_mm')}
          className="px-3 py-1.5 bg-slate-900 hover:bg-slate-850 text-slate-300 rounded-lg border border-slate-800 transition"
        >
          Python (Matrix Mult)
        </button>
        <button
          onClick={() => applyPreset('rust_mm')}
          className="px-3 py-1.5 bg-slate-900 hover:bg-slate-850 text-slate-300 rounded-lg border border-slate-800 transition"
        >
          Rust (Matrix Mult Optimized)
        </button>
        <button
          onClick={() => applyPreset('node_json')}
          className="px-3 py-1.5 bg-slate-900 hover:bg-slate-850 text-slate-300 rounded-lg border border-slate-800 transition"
        >
          Node.js (JSON Parsing)
        </button>
        <button
          onClick={() => applyPreset('go_sort')}
          className="px-3 py-1.5 bg-slate-900 hover:bg-slate-850 text-slate-300 rounded-lg border border-slate-800 transition"
        >
          Go (Sorting C=2)
        </button>
      </div>

      {/* Main Prediction Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Prediction Input Form */}
        <form
          onSubmit={handlePredict}
          className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-5"
        >
          <h3 className="font-bold text-base text-white">Configure Benchmark Parameters</h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            {/* Workload */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">Workload</label>
              <select
                value={workload}
                onChange={(e) => setWorkload(e.target.value)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
              >
                {WORKLOADS.map((w) => (
                  <option key={w} value={w}>{w}</option>
                ))}
              </select>
            </div>

            {/* Language */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">Language</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
              >
                {LANGUAGES.map((l) => (
                  <option key={l} value={l}>{l}</option>
                ))}
              </select>
            </div>

            {/* Deployment */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">Deployment Mode</label>
              <select
                value={deployment}
                onChange={(e) => setDeployment(e.target.value)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
              >
                {DEPLOYMENTS.map((d) => (
                  <option key={d} value={d}>{d}</option>
                ))}
              </select>
            </div>

            {/* Optimization */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">Optimization Level</label>
              <select
                value={optimization}
                onChange={(e) => setOptimization(e.target.value)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-medium"
              >
                {OPTIMIZATIONS.map((o) => (
                  <option key={o} value={o}>{o}</option>
                ))}
              </select>
            </div>

            {/* Concurrency */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">Concurrency (Workers)</label>
              <select
                value={concurrency}
                onChange={(e) => setConcurrency(parseInt(e.target.value))}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-mono"
              >
                {CONCURRENCIES.map((c) => (
                  <option key={c} value={c}>{c} Worker(s)</option>
                ))}
              </select>
            </div>

            {/* Execution Time */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">
                Execution Time (ms)
              </label>
              <input
                type="number"
                step="any"
                value={executionTimeMs}
                onChange={(e) => setExecutionTimeMs(parseFloat(e.target.value) || 0)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-mono"
              />
            </div>

            {/* CPU Utilization */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">
                CPU Utilization (%)
              </label>
              <input
                type="number"
                step="any"
                min="0"
                max="100"
                value={cpuPercent}
                onChange={(e) => setCpuPercent(parseFloat(e.target.value) || 0)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-mono"
              />
            </div>

            {/* Memory MB */}
            <div>
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">
                Memory Usage (MB)
              </label>
              <input
                type="number"
                step="any"
                value={memoryMb}
                onChange={(e) => setMemoryMb(parseFloat(e.target.value) || 0)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-mono"
              />
            </div>

            {/* Throughput */}
            <div className="sm:col-span-2">
              <label className="text-slate-400 block mb-1.5 font-semibold uppercase text-[10px]">
                Throughput (Ops/sec or MB/sec)
              </label>
              <input
                type="number"
                step="any"
                value={throughput}
                onChange={(e) => setThroughput(parseFloat(e.target.value) || 0)}
                className="w-full bg-slate-850 border border-slate-700 rounded-lg px-3 py-2 text-slate-200 focus:outline-none focus:border-emerald-500 font-mono"
              />
            </div>
          </div>

          <div className="pt-2">
            <button
              type="submit"
              disabled={isPredicting}
              className="w-full py-3 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold text-sm rounded-xl shadow-lg shadow-emerald-900/50 flex items-center justify-center gap-2 hover:scale-[1.01] active:scale-[0.99] transition"
            >
              <Sparkles className="w-4 h-4" />
              <span>{isPredicting ? 'Calculating ML Estimate...' : 'Predict Energy'}</span>
            </button>
          </div>
        </form>

        {/* Prediction Results Display Card */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between space-y-6">
          <div>
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
              Inference Output
            </span>
            <h3 className="font-bold text-lg text-white mt-1">Energy Prediction</h3>

            {prediction ? (
              <div className="mt-6 space-y-4">
                <div className="bg-emerald-950/40 border border-emerald-800/80 rounded-2xl p-5 text-center relative overflow-hidden">
                  <div className="absolute top-0 right-0 w-24 h-24 bg-emerald-500/10 rounded-full blur-xl pointer-events-none" />
                  <span className="text-xs font-semibold uppercase text-emerald-400 block">
                    Predicted Energy
                  </span>
                  {prediction.predicted_energy_joules != null ? (
                    <>
                      <div className="text-3xl font-extrabold text-white mt-2 font-mono tracking-tight whitespace-nowrap">
                        <span className="text-sm font-semibold text-slate-300 block mb-1">Predicted Energy:</span>
                        {prediction.predicted_energy_joules.toFixed(2)}{' '}
                        <span className="text-emerald-400 text-xl font-bold">Joules</span>
                      </div>
                      {prediction.confidence_interval_low != null && (
                        <span className="text-xs text-slate-400 block mt-2">
                          Typical error band (±MAE, not a confidence interval): {prediction.confidence_interval_low} – {prediction.confidence_interval_high} J
                        </span>
                      )}
                      {prediction.clamped_to_zero && (
                        <span className="text-xs text-amber-300 block mt-1">Model output was negative and was clamped to 0 J.</span>
                      )}
                    </>
                  ) : (
                    <div className="text-sm text-amber-300 mt-2">
                      No prediction: the model could not be trained on this data source (insufficient measured energy samples).
                    </div>
                  )}
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex justify-between py-1.5 border-b border-slate-800 text-slate-300">
                    <span className="text-slate-400">Target Workload</span>
                    <span className="font-medium text-white">{workload}</span>
                  </div>
                  <div className="flex justify-between py-1.5 border-b border-slate-800 text-slate-300">
                    <span className="text-slate-400">Runtime Language</span>
                    <span className="font-medium text-white">{language}</span>
                  </div>
                  <div className="flex justify-between py-1.5 border-b border-slate-800 text-slate-300">
                    <span className="text-slate-400">Training Samples Used</span>
                    <span className="font-mono text-emerald-400">{prediction.samples_count} runs</span>
                  </div>
                  <div className="flex justify-between py-1.5 border-b border-slate-800 text-slate-300">
                    <span className="text-slate-400">Baseline Model R²</span>
                    <span className="font-mono text-cyan-300">{prediction.r2_score ?? '—'}</span>
                  </div>
                </div>
              </div>
            ) : (
              <div className="mt-12 text-center text-slate-500 space-y-2">
                <Zap className="w-10 h-10 mx-auto text-slate-600 stroke-[1.5]" />
                <p className="text-xs">Configure parameters and click "Predict Energy" to generate an estimate.</p>
              </div>
            )}
          </div>

          {/* Academic Transparency Statement */}
          <div className="p-3 bg-slate-850 rounded-xl border border-slate-800 text-[11px] text-slate-400 flex items-start gap-2">
            <Info className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
            <p>
              <strong className="text-slate-300 block mb-0.5">Academic Estimate Disclosure:</strong>
              Prediction is an estimate based on the available benchmark dataset. {prediction?.disclaimer && prediction.disclaimer !== 'Prediction is an estimate based on the available benchmark dataset.' ? prediction.disclaimer.replace('Prediction is an estimate based on the available benchmark dataset.', '').trim() : 'Linear regression baseline prototype.'}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
