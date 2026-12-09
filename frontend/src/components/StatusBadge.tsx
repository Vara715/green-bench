import React from 'react';
import { CheckCircle2, AlertCircle, Clock, Loader2, XCircle } from 'lucide-react';

interface StatusBadgeProps {
  status: string;
  className?: string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, className = '' }) => {
  const s = status.toUpperCase();

  if (s === 'SUCCESS') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-950/80 text-emerald-400 border border-emerald-800 ${className}`}>
        <CheckCircle2 className="w-3 h-3 text-emerald-400" />
        SUCCESS
      </span>
    );
  }

  if (s === 'RUNNING') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-950/80 text-blue-400 border border-blue-800 animate-pulse ${className}`}>
        <Loader2 className="w-3 h-3 text-blue-400 animate-spin" />
        RUNNING
      </span>
    );
  }

  if (s === 'PENDING') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700 ${className}`}>
        <Clock className="w-3 h-3 text-slate-400" />
        PENDING
      </span>
    );
  }

  if (s === 'PARTIAL') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-950/80 text-amber-400 border border-amber-800 ${className}`}>
        <AlertCircle className="w-3 h-3 text-amber-400" />
        PARTIAL
      </span>
    );
  }

  if (s === 'UNAVAILABLE') {
    return (
      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-950/80 text-purple-400 border border-purple-800 ${className}`}>
        <AlertCircle className="w-3 h-3 text-purple-400" />
        UNAVAILABLE
      </span>
    );
  }

  return (
    <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-rose-950/80 text-rose-400 border border-rose-800 ${className}`}>
      <XCircle className="w-3 h-3 text-rose-400" />
      {s || 'FAILED'}
    </span>
  );
};
