import React, { useState } from 'react';
import {
  Play,
  CheckCircle2,
  AlertCircle,
  Loader2,
  ArrowRight,
  Cpu
} from 'lucide-react';
import { api } from '../services/api';
import { EnergyBadge } from '../components/EnergyBadge';

interface RunExperimentPageProps {
  onNavigateToResults: () => void;
  onNavigateToCompare: () => void;
}

const WORKLOADS = [
  { id: 'Matrix Multiplication', desc: 'Deterministic 300x300 float64 matrix multiplication (2*N^3 FLOPs)' },
  { id: 'Sorting', desc: '1,000,000 deterministic 32-bit pseudo-random integers' },
  { id: 'JSON Parsing', desc: 'Serialization & deserialization cycles of 5,000 nested telemetry objects' },
  { id: 'Cryptographic Hashing', desc: 'SHA-256 over 40,000 deterministic 1KB data blocks' },
  { id: 'File Processing', desc: '15MB file generation, I/O transformation, checksum verification & cleanup' },
];

const LANGUAGES = ['Python', 'Node.js', 'Go', 'Rust'];
const DEPLOYMENTS = ['Native', 'Docker'];
const OPTIMIZATIONS = ['Default', 'Optimized'];
const CONCURRENCIES = [1, 2, 4, 8];
const REPETITIONS = [1, 3, 5];

interface LangExecutionState {
  language: string;
  experimentId?: number;
  step: 'pending' | 'preparing' | 'executing' | 'collecting' | 'saving' | 'analyzing' | 'done' | 'failed';
  result?: any;
  error?: string;
  status?: string;
  completedRuns?: number;
  totalRuns?: number;
}

export const RunExperimentPage: React.FC<RunExperimentPageProps> = ({
  onNavigateToResults,
  onNavigateToCompare
}) => {
  const [selectedWorkload, setSelectedWorkload] = useState('Matrix Multiplication');
  const [selectedLanguages, setSelectedLanguages] = useState<string[]>(['Python', 'Node.js', 'Go', 'Rust']);
  const [deployment, setDeployment] = useState('Native');
  const [optimization, setOptimization] = useState('Default');
  const [concurrency, setConcurrency] = useState(1);
  const [repetitions, setRepetitions] = useState(3);

  const [isRunning, setIsRunning] = useState(false);
  const [executionStates, setExecutionStates] = useState<LangExecutionState[]>([]);
  const [executionFinished, setExecutionFinished] = useState(false);

  const toggleLanguage = (lang: string) => {
    if (selectedLanguages.includes(lang)) {
      if (selectedLanguages.length > 1) {
        setSelectedLanguages(selectedLanguages.filter((l) => l !== lang));
      }
    } else {
      setSelectedLanguages([...selectedLanguages, lang]);
    }
  };

  const STAGE_TO_STEP: Record<string, LangExecutionState['step']> = {
    QUEUED: 'pending',
    PREPARING: 'preparing',
    EXECUTING: 'executing',
    COLLECTING: 'collecting',
    SAVING: 'saving',
    ANALYZING: 'analyzing',
  };

  const handleStartExperiment = async () => {
    if (selectedLanguages.length === 0) return;

    setIsRunning(true);
    setExecutionFinished(false);
    setExecutionStates(selectedLanguages.map((lang) => ({ language: lang, step: 'pending' })));

    try {
      // 1. Persist one experiment per language (configuration + system snapshot)
      const created = await api.createExperiments({
        workload: selectedWorkload,
        languages: selectedLanguages,
        deployment,
        optimization,
        concurrency,
        repetitions
      });
      const ids: number[] = created.map((e: any) => e.id);
      setExecutionStates(created.map((e: any) => ({ language: e.language, experimentId: e.id, step: 'pending' })));

      // 2. Ask the backend to start them. The backend executes one benchmark at a time.
      await Promise.all(ids.map((id) => api.runExperiment(id)));

      // 3. Poll the REAL stage reported by the backend (no simulated progress)
      let finished = false;
      while (!finished) {
        await new Promise((r) => setTimeout(r, 400));
        const details = await Promise.all(ids.map((id) => api.getExperiment(id)));
        finished = details.every((d: any) => d.stage === 'DONE');
        setExecutionStates(
          details.map((d: any) => {
            const isDone = d.stage === 'DONE';
            const okStatus = d.status === 'SUCCESS' || d.status === 'PARTIAL';
            return {
              language: d.language,
              experimentId: d.id,
              step: isDone ? (okStatus ? 'done' : 'failed') : (STAGE_TO_STEP[d.stage as string] ?? 'pending'),
              status: d.status,
              completedRuns: d.completed_runs,
              totalRuns: d.repetitions,
              result: isDone ? d : undefined,
              error: isDone && !okStatus ? (d.error_message || d.runs?.find((r: any) => r.error_message)?.error_message || 'Execution failed') : undefined
            } as LangExecutionState;
          })
        );
      }
      setExecutionFinished(true);
    } catch (err: any) {
      console.error('Failed to run experiment:', err);
      setExecutionStates((prev) =>
        prev.map((s) => (s.step === 'done' || s.step === 'failed' ? s : { ...s, step: 'failed', error: err.response?.data?.detail || err.message || 'Request failed' }))
      );
    } finally {
      setIsRunning(false);
    }
  };

  const getStepLabel = (step: LangExecutionState['step']) => {
    switch (step) {
      case 'pending':
        return 'Queued (waiting for another benchmark to finish)';
      case 'preparing':
        return 'Preparing workload (compiling if needed)...';
      case 'executing':
        return 'Executing benchmark...';
      case 'collecting':
        return 'Collecting performance metrics...';
      case 'saving':
        return 'Saving telemetry to database...';
      case 'analyzing':
        return 'Analyzing statistical profiles...';
      case 'done':
        return 'Completed';
      case 'failed':
        return 'Failed';
    }
  };

  return (
    <div className="space-y-8 max-w-5xl mx-auto animate-in fade-in duration-300">
      {/* Header Info */}
      <div className="border-b border-slate-800 pb-4">
        <h2 className="text-xl font-bold text-white tracking-tight">Configure New Experiment</h2>
        <p className="text-xs text-slate-400 mt-1">
          Select deterministic workload, test languages, execution environment, and concurrency levels.
        </p>
      </div>

      {/* Configuration Form */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Workload Selection */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-3">
          <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
            1. Select Benchmark Workload
          </label>
          <div className="space-y-2">
            {WORKLOADS.map((w) => (
              <div
                key={w.id}
                onClick={() => !isRunning && setSelectedWorkload(w.id)}
                className={`p-3.5 rounded-xl border cursor-pointer transition ${
                  selectedWorkload === w.id
                    ? 'bg-emerald-950/60 border-emerald-500/80 text-white shadow-md shadow-emerald-950'
                    : 'bg-slate-850/60 border-slate-800 text-slate-300 hover:border-slate-700'
                } ${isRunning ? 'opacity-60 cursor-not-allowed' : ''}`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm">{w.id}</span>
                  {selectedWorkload === w.id && (
                    <span className="w-2 h-2 rounded-full bg-emerald-400" />
                  )}
                </div>
                <p className="text-[11px] text-slate-400 mt-1">{w.desc}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Configuration Parameters */}
        <div className="space-y-6">
          {/* Languages Selector */}
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-3">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
              2. Select Target Languages
            </label>
            <div className="grid grid-cols-2 gap-2.5">
              {LANGUAGES.map((lang) => {
                const isSelected = selectedLanguages.includes(lang);
                return (
                  <button
                    key={lang}
                    type="button"
                    disabled={isRunning}
                    onClick={() => toggleLanguage(lang)}
                    className={`flex items-center justify-between p-3 rounded-xl border text-sm font-medium transition ${
                      isSelected
                        ? 'bg-emerald-600 text-white border-emerald-500 shadow-md shadow-emerald-900/40'
                        : 'bg-slate-850 text-slate-400 border-slate-800 hover:text-white hover:border-slate-700'
                    } ${isRunning ? 'opacity-60 cursor-not-allowed' : ''}`}
                  >
                    <span>{lang}</span>
                    {isSelected && <CheckCircle2 className="w-4 h-4 text-emerald-200" />}
                  </button>
                );
              })}
            </div>
            <p className="text-[11px] text-slate-400">
              Each language executes equivalent deterministic algorithms.
            </p>
          </div>

          {/* Execution Environment & Tuning */}
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-lg space-y-4">
            <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
              3. Execution Parameters
            </label>

            <div className="grid grid-cols-2 gap-4">
              {/* Deployment */}
              <div>
                <label className="text-xs text-slate-400 block mb-1.5 font-medium">Deployment Mode</label>
                <div className="grid grid-cols-2 gap-2">
                  {DEPLOYMENTS.map((d) => (
                    <button
                      key={d}
                      type="button"
                      disabled={isRunning}
                      onClick={() => setDeployment(d)}
                      className={`py-2 text-xs font-medium rounded-lg border transition ${
                        deployment === d
                          ? 'bg-slate-700 text-white border-emerald-500/60 font-semibold'
                          : 'bg-slate-850 text-slate-400 border-slate-800 hover:bg-slate-800'
                      }`}
                    >
                      {d}
                    </button>
                  ))}
                </div>
              </div>

              {/* Optimization */}
              <div>
                <label className="text-xs text-slate-400 block mb-1.5 font-medium">Optimization Level</label>
                <div className="grid grid-cols-2 gap-2">
                  {OPTIMIZATIONS.map((opt) => (
                    <button
                      key={opt}
                      type="button"
                      disabled={isRunning}
                      onClick={() => setOptimization(opt)}
                      className={`py-2 text-xs font-medium rounded-lg border transition ${
                        optimization === opt
                          ? 'bg-slate-700 text-white border-emerald-500/60 font-semibold'
                          : 'bg-slate-850 text-slate-400 border-slate-800 hover:bg-slate-800'
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                </div>
                <p className="text-[10px] leading-snug text-slate-500 mt-1.5">
                  Default = plain toolchain defaults (rustc without -O, go build, python, node). Optimized = rustc -C opt-level=3,
                  go build -trimpath -ldflags "-s -w", python -O, node --max-semi-space-size=64.
                </p>
              </div>

              {/* Concurrency */}
              <div>
                <label className="text-xs text-slate-400 block mb-1.5 font-medium">Concurrency (Workers)</label>
                <div className="flex gap-1.5">
                  {CONCURRENCIES.map((c) => (
                    <button
                      key={c}
                      type="button"
                      disabled={isRunning}
                      onClick={() => setConcurrency(c)}
                      className={`flex-1 py-1.5 text-xs font-mono rounded-lg border transition ${
                        concurrency === c
                          ? 'bg-emerald-950 text-emerald-300 border-emerald-600 font-bold'
                          : 'bg-slate-850 text-slate-400 border-slate-800 hover:bg-slate-800'
                      }`}
                    >
                      {c}
                    </button>
                  ))}
                </div>
              </div>

              {/* Repetitions */}
              <div>
                <label className="text-xs text-slate-400 block mb-1.5 font-medium">Repetitions (Runs)</label>
                <div className="flex gap-1.5">
                  {REPETITIONS.map((r) => (
                    <button
                      key={r}
                      type="button"
                      disabled={isRunning}
                      onClick={() => setRepetitions(r)}
                      className={`flex-1 py-1.5 text-xs font-mono rounded-lg border transition ${
                        repetitions === r
                          ? 'bg-emerald-950 text-emerald-300 border-emerald-600 font-bold'
                          : 'bg-slate-850 text-slate-400 border-slate-800 hover:bg-slate-800'
                      }`}
                    >
                      {r}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Launch CTA */}
            <div className="pt-2">
              <button
                type="button"
                disabled={isRunning || selectedLanguages.length === 0}
                onClick={handleStartExperiment}
                className="w-full py-3.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold text-sm rounded-xl shadow-lg shadow-emerald-900/50 flex items-center justify-center gap-2 hover:scale-[1.01] active:scale-[0.99] transition"
              >
                {isRunning ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Executing Benchmarks...</span>
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 fill-white" />
                    <span>Start Experiment ({selectedLanguages.length} Languages)</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Experiment Progress Pipeline */}
      {executionStates.length > 0 && (
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6">
          <div className="flex items-center justify-between border-b border-slate-800 pb-4">
            <div>
              <h3 className="font-bold text-base text-white flex items-center gap-2">
                <Cpu className="w-4 h-4 text-emerald-400" />
                Benchmark Execution Pipeline
              </h3>
              <p className="text-xs text-slate-400">
                Live subprocess execution, hardware sampling, and measurement capture
              </p>
            </div>
            {executionFinished && (
              <span className="px-3 py-1 bg-emerald-950 text-emerald-400 border border-emerald-700 rounded-full text-xs font-semibold">
                Experiment Finished
              </span>
            )}
          </div>

          {/* Language Execution Steps */}
          <div className="space-y-4">
            {executionStates.map((state) => {
              const isExecuting = [
                'preparing',
                'executing',
                'collecting',
                'saving',
                'analyzing'
              ].includes(state.step);

              return (
                <div
                  key={state.language}
                  className="bg-slate-850 border border-slate-800 rounded-xl p-4 transition-all"
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <span className="px-3 py-1 bg-slate-800 border border-slate-700 text-white font-bold rounded-lg text-xs">
                        {state.language}
                      </span>
                      <span className="text-xs text-slate-300 font-medium">
                        {getStepLabel(state.step)}
                        {state.totalRuns ? ` — repetition ${Math.min((state.completedRuns ?? 0) + (isExecuting ? 1 : 0), state.totalRuns)}/${state.totalRuns}` : ''}
                      </span>
                    </div>

                    <div className="flex items-center gap-2">
                      {state.step === 'done' && (
                        <span className="flex items-center gap-1 text-xs text-emerald-400 font-semibold">
                          <CheckCircle2 className="w-4 h-4" />
                          {state.status === 'PARTIAL' ? 'Partial' : 'Success'}
                        </span>
                      )}
                      {state.step === 'failed' && (
                        <span className="flex items-center gap-1 text-xs text-rose-400 font-semibold">
                          <AlertCircle className="w-4 h-4" />
                          {state.status === 'UNAVAILABLE' ? 'Unavailable' : 'Failed'}
                        </span>
                      )}
                      {isExecuting && (
                        <Loader2 className="w-4 h-4 text-emerald-400 animate-spin" />
                      )}
                      {state.step === 'pending' && (
                        <span className="text-xs text-slate-500">Waiting</span>
                      )}
                    </div>
                  </div>

                  {/* Flow Stages Indicator */}
                  <div className="grid grid-cols-5 gap-1.5 mt-3">
                    {[
                      { key: 'preparing', label: 'Preparing' },
                      { key: 'executing', label: 'Executing' },
                      { key: 'collecting', label: 'Collecting' },
                      { key: 'saving', label: 'Saving' },
                      { key: 'analyzing', label: 'Analyzing' },
                    ].map((st, sIdx) => {
                      const stages = ['preparing', 'executing', 'collecting', 'saving', 'analyzing', 'done'];
                      const currentIdx = stages.indexOf(state.step);
                      const isPast = currentIdx > sIdx;
                      const isCurrent = state.step === st.key;

                      return (
                        <div
                          key={st.key}
                          className={`text-center py-1.5 px-1 rounded text-[10px] font-medium border transition ${
                            isCurrent
                              ? 'bg-emerald-950 text-emerald-300 border-emerald-600 animate-pulse font-bold'
                              : isPast
                              ? 'bg-slate-800/80 text-emerald-400 border-slate-700'
                              : 'bg-slate-900 text-slate-500 border-slate-850'
                          }`}
                        >
                          {st.label}
                        </div>
                      );
                    })}
                  </div>

                  {/* Results preview if finished */}
                  {state.result && state.result.runs && state.result.runs.some((r: any) => r.status === 'SUCCESS') && (
                    <div className="mt-3 pt-3 border-t border-slate-800/80 grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                      <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
                        <span className="text-[10px] text-slate-500 block">Avg Time</span>
                        <span className="font-mono text-slate-200">
                          {(
                            state.result.runs.filter((r: any) => r.status === 'SUCCESS').reduce((a: any, b: any) => a + b.execution_time_ms, 0) /
                            state.result.runs.filter((r: any) => r.status === 'SUCCESS').length
                          ).toFixed(1)}{' '}
                          ms
                        </span>
                      </div>
                      <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
                        <span className="text-[10px] text-slate-500 block">Avg Throughput</span>
                        <span className="font-mono text-emerald-400">
                          {(
                            state.result.runs.filter((r: any) => r.status === 'SUCCESS').reduce((a: any, b: any) => a + b.throughput, 0) /
                            state.result.runs.filter((r: any) => r.status === 'SUCCESS').length
                          ).toFixed(1)}
                        </span>
                      </div>
                      <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
                        <span className="text-[10px] text-slate-500 block">Energy Source</span>
                        <EnergyBadge source={state.result.runs.filter((r: any) => r.status === 'SUCCESS')[0].data_source} />
                      </div>
                      <div className="bg-slate-900/60 p-2 rounded border border-slate-800">
                        <span className="text-[10px] text-slate-500 block">Mean CPU | Peak mem</span>
                        <span className="font-mono text-slate-300">
                          {state.result.summary?.cpu_percent?.mean}% | {state.result.summary?.memory_mb?.mean} MB
                        </span>
                      </div>
                    </div>
                  )}

                  {state.error && (
                    <div className="mt-2 text-xs text-rose-400 bg-rose-950/30 p-2 rounded border border-rose-900/50">
                      {state.error}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          {/* Post-execution Navigation CTA */}
          {executionFinished && (
            <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-800">
              <button
                onClick={onNavigateToCompare}
                className="flex items-center gap-1.5 px-4 py-2.5 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-xl text-xs font-semibold border border-slate-700 transition"
              >
                <span>Compare Languages</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={onNavigateToResults}
                className="flex items-center gap-1.5 px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-emerald-900/40 transition"
              >
                <span>View Full Results</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
