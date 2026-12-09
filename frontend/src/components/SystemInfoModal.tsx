import React from 'react';
import { X, Cpu, HardDrive, CheckCircle2, XCircle, Info, ShieldAlert } from 'lucide-react';
import type { SystemInfo } from '../types';

interface SystemInfoModalProps {
  isOpen: boolean;
  onClose: () => void;
  info: SystemInfo | null;
}

export const SystemInfoModal: React.FC<SystemInfoModalProps> = ({ isOpen, onClose, info }) => {
  if (!isOpen || !info) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-2xl overflow-hidden shadow-2xl">
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-800 bg-slate-850">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-white">System Information & Runtimes</h3>
              <p className="text-xs text-slate-400">Hardware telemetry and toolchain detection</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800 transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 space-y-6 max-h-[80vh] overflow-y-auto">
          {/* Energy Hardware Status Banner */}
          <div className={`p-4 rounded-xl border ${
            info.rapl_available
              ? 'bg-emerald-950/40 border-emerald-800 text-emerald-300'
              : 'bg-amber-950/30 border-amber-800 text-amber-300'
          }`}>
            <div className="flex items-start gap-3">
              {info.rapl_available ? (
                <CheckCircle2 className="w-5 h-5 text-emerald-400 mt-0.5 shrink-0" />
              ) : (
                <ShieldAlert className="w-5 h-5 text-amber-400 mt-0.5 shrink-0" />
              )}
              <div>
                <h4 className="font-semibold text-sm">
                  Energy Meter Status: {info.energy_meter_status}
                </h4>
                <p className="text-xs mt-1 text-slate-300">
                  {info.energy_status_message}
                </p>
                {!info.rapl_available && (
                  <p className="text-xs mt-1 text-amber-400/90 italic">
                    Note: Native benchmarks on Windows measure execution time, CPU, memory, and throughput. Energy values are marked UNAVAILABLE. Demo runs use labeled empirical demo datasets.
                  </p>
                )}
              </div>
            </div>
          </div>

          {/* Hardware Specs */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-2">
              <HardDrive className="w-4 h-4 text-emerald-400" />
              Host Machine Specifications
            </h4>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div className="bg-slate-800/60 p-3 rounded-lg border border-slate-700/50">
                <span className="text-xs text-slate-400 block">Operating System</span>
                <span className="font-medium text-white">{info.os}</span>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-lg border border-slate-700/50">
                <span className="text-xs text-slate-400 block">CPU Processor</span>
                <span className="font-medium text-white truncate block" title={info.cpu_model}>
                  {info.cpu_model}
                </span>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-lg border border-slate-700/50">
                <span className="text-xs text-slate-400 block">CPU Cores</span>
                <span className="font-medium text-white">
                  {info.cpu_cores_physical} Physical / {info.cpu_cores_logical} Logical
                </span>
              </div>
              <div className="bg-slate-800/60 p-3 rounded-lg border border-slate-700/50">
                <span className="text-xs text-slate-400 block">System RAM</span>
                <span className="font-medium text-white">
                  {info.available_ram_gb} GB free / {info.total_ram_gb} GB total
                </span>
              </div>
            </div>
          </div>

          {/* Runtimes & Compilers */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-2">
              <Info className="w-4 h-4 text-emerald-400" />
              Benchmark Toolchains & Deployment Engines
            </h4>
            <div className="space-y-2 text-sm">
              {[
                { name: 'Python Runtime', ver: info.python_version, avail: info.python_available },
                { name: 'Node.js Runtime', ver: info.node_version, avail: info.node_available },
                { name: 'Go Compiler', ver: info.go_version, avail: info.go_available },
                { name: 'Rust Compiler', ver: info.rust_version, avail: info.rust_available },
                { name: 'Docker Engine', ver: info.docker_version, avail: info.docker_available },
              ].map((rt) => (
                <div
                  key={rt.name}
                  className="flex items-center justify-between p-3 bg-slate-800/50 rounded-lg border border-slate-700/40"
                >
                  <span className="font-medium text-slate-200">{rt.name}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono text-slate-400">
                      {rt.avail ? rt.ver : 'Not Available'}
                    </span>
                    {rt.avail ? (
                      <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                    ) : (
                      <XCircle className="w-4 h-4 text-slate-500" />
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="px-6 py-3 border-t border-slate-800 bg-slate-850 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm font-medium bg-slate-800 hover:bg-slate-700 text-white rounded-lg transition"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
