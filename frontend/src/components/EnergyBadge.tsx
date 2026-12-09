import React from 'react';
import { Zap, AlertTriangle, Database } from 'lucide-react';

interface EnergyBadgeProps {
  source: string;
  className?: string;
}

export const EnergyBadge: React.FC<EnergyBadgeProps> = ({ source, className = '' }) => {
  if (source === 'REAL MEASUREMENT') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950 text-emerald-300 border border-emerald-700/60 ${className}`}>
        <Zap className="w-3 h-3 text-emerald-400" />
        REAL MEASUREMENT
      </span>
    );
  }

  if (source === 'DEMO DATA') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-sky-950 text-sky-300 border border-sky-700/60 ${className}`}>
        <Database className="w-3 h-3 text-sky-400" />
        DEMO DATA
      </span>
    );
  }

  return (
    <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-950 text-amber-300 border border-amber-700/60 ${className}`} title="Hardware energy measurement unavailable on this system.">
      <AlertTriangle className="w-3 h-3 text-amber-400" />
      UNAVAILABLE
    </span>
  );
};
