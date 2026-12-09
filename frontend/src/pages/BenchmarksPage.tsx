import React, { useState } from 'react';
import { Terminal, CheckCircle2 } from 'lucide-react';

const WORKLOAD_DETAILS = [
  {
    title: 'Matrix Multiplication',
    badge: 'CPU-Bound / Arithmetic Intensity',
    complexity: 'O(N³)',
    spec: 'Deterministic 300 × 300 float64 matrices with LCG initialization',
    metric: 'FLOPs / Second (Operations = 2 × N³ = 54,000,000)',
    description:
      'Multiplies two deterministic 300x300 floating point matrices. Exercises cache locality, floating point arithmetic pipelines, loop vectorization, and SIMD instruction dispatch.',
    inputs: 'A[i][j] = ((i * j + 1) % 100) / 10.0; B[i][j] = ((i * j + 2) % 100) / 10.0',
    verification: 'Sum of diagonal trace elements C[i][i] guarantees deterministic calculation across runtimes.'
  },
  {
    title: 'Sorting',
    badge: 'Memory-Bound / Branch Prediction',
    complexity: 'O(N log N)',
    spec: '1,000,000 deterministic 32-bit unsigned integers',
    metric: 'Elements sorted per second (N = 1,000,000)',
    description:
      'Generates 1,000,000 pseudo-random 32-bit integers using a standard Linear Congruential Generator (LCG) and performs in-memory sorting. Tests memory latency, cache misses, and pipeline branch prediction.',
    inputs: 'LCG formula: state = (1664525 * state + 1013904223) mod 2^32, seed = 42',
    verification: 'Sum of first 1,000 sorted elements modulo 10^9 verified identical.'
  },
  {
    title: 'JSON Parsing',
    badge: 'Data Serialization / String Parsing',
    complexity: 'O(N × M)',
    spec: '5,000 complex telemetry records across 15 serialize/deserialize cycles',
    metric: 'Objects parsed per second & throughput in MB/s',
    description:
      'Serializes and deserializes structured nested telemetry records containing integers, floating point metrics, string tags, and boolean flags. Evaluates runtime dynamic object allocation and memory footprint.',
    inputs: '5,000 telemetry objects with UUIDs, sensor metrics, and timestamped history.',
    verification: 'Object count and total serialized payload bytes verified.'
  },
  {
    title: 'Cryptographic Hashing',
    badge: 'Compute / Bitwise Operations',
    complexity: 'O(Blocks × Size)',
    spec: '40,000 iterations over 1KB deterministic payload chunks',
    metric: 'MB hashed per second (SHA-256 algorithm)',
    description:
      'Performs iterative SHA-256 cryptographic hashing over deterministic data blocks. Tests 32-bit integer arithmetic, bitwise shifts, bit rotations, and compiler instruction scheduling.',
    inputs: '40,000 blocks of 1KB payload with appended little-endian block index.',
    verification: 'Hex digest prefix verified for bit-exact compliance with FIPS 180-4.'
  },
  {
    title: 'File Processing',
    badge: 'I/O-Bound / OS Syscalls',
    complexity: 'O(File Size)',
    spec: '15MB binary file creation, read-back, bit-inversion, checksum & cleanup',
    metric: 'I/O throughput in MB/second',
    description:
      'Performs sequential disk writes, fsync system calls, stream read-backs, in-memory payload transformation, and strict cleanup of all temporary resources. Measures kernel context switches and OS filesystem cache interactions.',
    inputs: '64KB repeating pattern buffer written to temporary file until 15MB threshold.',
    verification: 'SHA-256 digest of verified target payload ensures file integrity.'
  }
];

export const BenchmarksPage: React.FC = () => {
  const [selectedIdx, setSelectedIdx] = useState(0);
  const activeWorkload = WORKLOAD_DETAILS[selectedIdx];

  return (
    <div className="space-y-8 max-w-5xl mx-auto animate-in fade-in duration-300">
      <div className="border-b border-slate-800 pb-4">
        <h2 className="text-xl font-bold text-white tracking-tight">Workload Specifications</h2>
        <p className="text-xs text-slate-400 mt-1">
          Rigorous, deterministic benchmark implementations across Python, Node.js, Go, and Rust.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Workload List */}
        <div className="space-y-2">
          {WORKLOAD_DETAILS.map((w, idx) => (
            <button
              key={w.title}
              onClick={() => setSelectedIdx(idx)}
              className={`w-full text-left p-4 rounded-xl border transition ${
                selectedIdx === idx
                  ? 'bg-emerald-950/60 border-emerald-500/80 text-white shadow-md shadow-emerald-950'
                  : 'bg-slate-900 border-slate-800 text-slate-300 hover:border-slate-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-semibold text-sm">{w.title}</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-400 border border-slate-700">
                  {w.complexity}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">{w.badge}</p>
            </button>
          ))}
        </div>

        {/* Workload Deep Dive */}
        <div className="md:col-span-2 bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-6">
          <div className="flex items-center justify-between border-b border-slate-800 pb-4">
            <div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 uppercase">
                {activeWorkload.badge}
              </span>
              <h3 className="text-lg font-bold text-white mt-1.5">{activeWorkload.title}</h3>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-400 block">Algorithmic Complexity</span>
              <span className="text-sm font-mono text-emerald-400 font-bold">{activeWorkload.complexity}</span>
            </div>
          </div>

          <div className="space-y-4 text-xs">
            <div>
              <h4 className="font-semibold text-slate-300 uppercase tracking-wider text-[11px] mb-1">
                Theoretical Background
              </h4>
              <p className="text-slate-400 leading-relaxed">{activeWorkload.description}</p>
            </div>

            <div className="grid grid-cols-2 gap-3 pt-2">
              <div className="bg-slate-850 p-3.5 rounded-xl border border-slate-800">
                <span className="text-slate-400 block text-[10px] uppercase font-semibold">
                  Deterministic Input Size
                </span>
                <span className="text-white font-medium text-xs mt-0.5 block">
                  {activeWorkload.spec}
                </span>
              </div>
              <div className="bg-slate-850 p-3.5 rounded-xl border border-slate-800">
                <span className="text-slate-400 block text-[10px] uppercase font-semibold">
                  Throughput Metric
                </span>
                <span className="text-emerald-400 font-medium text-xs mt-0.5 block">
                  {activeWorkload.metric}
                </span>
              </div>
            </div>

            <div>
              <h4 className="font-semibold text-slate-300 uppercase tracking-wider text-[11px] mb-1 flex items-center gap-1.5">
                <Terminal className="w-3.5 h-3.5 text-emerald-400" />
                Input Generation Formula
              </h4>
              <div className="bg-slate-950 p-3 rounded-xl border border-slate-800 font-mono text-emerald-300 text-[11px] overflow-x-auto">
                {activeWorkload.inputs}
              </div>
            </div>

            <div>
              <h4 className="font-semibold text-slate-300 uppercase tracking-wider text-[11px] mb-1 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                Deterministic Verification
              </h4>
              <p className="text-slate-400 leading-relaxed bg-slate-850/60 p-3 rounded-xl border border-slate-800">
                {activeWorkload.verification}
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
