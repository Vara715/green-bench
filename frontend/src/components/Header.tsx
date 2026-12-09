import React from 'react';
import { PlayCircle, ShieldAlert, CheckCircle2, RefreshCw } from 'lucide-react';
import type { SystemInfo } from '../types';
import type { DataSourceView } from '../services/api';

interface HeaderProps {
  title: string;
  subtitle: string;
  onRunNewClick?: () => void;
  systemInfo: SystemInfo | null;
  onRefresh?: () => void;
  isRefreshing?: boolean;
  source: DataSourceView;
  onSourceChange: (s: DataSourceView) => void;
}

export const Header: React.FC<HeaderProps> = ({
  title,
  subtitle,
  onRunNewClick,
  systemInfo,
  onRefresh,
  isRefreshing,
  source,
  onSourceChange
}) => {
  return (
    <header className="h-16 px-8 border-b border-slate-800 bg-slate-900/60 backdrop-blur-md flex items-center justify-between shrink-0 sticky top-0 z-20">
      <div>
        <h2 className="text-lg font-bold text-white tracking-tight">{title}</h2>
        <p className="text-xs text-slate-400">{subtitle}</p>
      </div>

      <div className="flex items-center gap-3">
        {/* Data source view: demo and live values are never blended unless "All" is chosen */}
        <div className="hidden lg:flex items-center rounded-lg border border-slate-700 overflow-hidden text-[11px] font-semibold" title="Which data the dashboard, comparison, analysis and prediction pages use">
          {([['LIVE', 'Live'], ['DEMO DATA', 'Demo data'], ['ALL', 'All (mixed)']] as [DataSourceView, string][]).map(([v, label]) => (
            <button
              key={v}
              onClick={() => onSourceChange(v)}
              className={`px-3 py-1.5 transition ${source === v ? 'bg-emerald-600 text-white' : 'bg-slate-800 text-slate-400 hover:text-white'}`}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Hardware Energy Status Indicator */}
        {systemInfo && (
          <div className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/60 text-xs">
            {systemInfo.rapl_available ? (
              <>
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                <span className="text-slate-300 font-medium">Intel RAPL Active</span>
              </>
            ) : (
              <>
                <ShieldAlert className="w-3.5 h-3.5 text-amber-400" />
                <span className="text-slate-300 font-medium">Energy: UNAVAILABLE</span>
              </>
            )}
          </div>
        )}

        {onRefresh && (
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className="p-2 rounded-lg bg-slate-800 hover:bg-slate-750 border border-slate-700 text-slate-300 hover:text-white transition disabled:opacity-50"
            title="Refresh Data"
          >
            <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin text-emerald-400' : ''}`} />
          </button>
        )}

        {onRunNewClick && (
          <button
            onClick={onRunNewClick}
            className="flex items-center gap-2 px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold rounded-lg shadow-md shadow-emerald-900/40 transition"
          >
            <PlayCircle className="w-4 h-4" />
            <span>Run New Experiment</span>
          </button>
        )}
      </div>
    </header>
  );
};
