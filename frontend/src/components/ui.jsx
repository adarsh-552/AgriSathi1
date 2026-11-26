import { useState } from 'react';
import { AlertTriangle, CheckCircle2, Info, RefreshCw, Sprout, X } from 'lucide-react';

export function PageHeader({ title, subtitle, action }) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between border-b border-slate-200 pb-5 mb-6">
      <div className="min-w-0">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900 [text-wrap:balance]">
          {title}
        </h1>
        {subtitle && (
          <p className="mt-1 text-sm text-slate-600 max-w-2xl">{subtitle}</p>
        )}
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  );
}

export function StatTile({ label, value, helper, tone = 'neutral' }) {
  const toneClass =
    tone === 'green'
      ? 'text-emerald-800'
      : tone === 'amber'
        ? 'text-amber-700'
        : 'text-slate-900';

  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5">
      <div className="text-xs font-medium text-slate-500">{label}</div>
      <div className={`mt-2 text-2xl font-semibold tabular-nums ${toneClass}`}>
        {value}
      </div>
      {helper && <div className="mt-1 text-xs text-slate-500">{helper}</div>}
    </div>
  );
}

export function DataOriginTag({ isDemo, demoText = 'Demo Data', liveText = 'Live Data' }) {
  if (isDemo) {
    return (
      <span className="inline-flex items-center gap-1.5 text-xs font-medium text-amber-700">
        <Info className="w-3.5 h-3.5 shrink-0" />
        <span>{demoText}</span>
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 text-xs font-medium text-emerald-700">
      <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />
      <span>{liveText}</span>
    </span>
  );
}

export function StatusText({ status }) {
  const normalized = String(status || '').toLowerCase();
  let color = 'text-slate-600';
  if (['active', 'completed', 'published', 'resolved', 'approved'].includes(normalized)) {
    color = 'text-emerald-700';
  } else if (['pending', 'open', 'in_review', 'interested', 'demo_fallback'].includes(normalized)) {
    color = 'text-amber-700';
  } else if (['rejected', 'failed', 'high', 'archived'].includes(normalized)) {
    color = 'text-red-700';
  } else if (normalized === 'answered' || normalized === 'applied') {
    color = 'text-emerald-800';
  }

  return (
    <span className={`text-xs font-semibold capitalize ${color}`}>
      {String(status || '').replace(/_/g, ' ')}
    </span>
  );
}

export function LoadingSkeleton({ rows = 4 }) {
  return (
    <div className="space-y-3" aria-busy="true" aria-label="Loading">
      {Array.from({ length: rows }).map((_, i) => (
        <div
          key={i}
          className="h-14 w-full rounded-lg bg-slate-100 animate-pulse border border-slate-200/60"
        />
      ))}
    </div>
  );
}

export function EmptyState({ title, description, actionLabel, onAction }) {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-10 text-center">
      <div className="mx-auto w-10 h-10 rounded-lg bg-emerald-50 text-emerald-800 flex items-center justify-center mb-3">
        <Sprout className="w-5 h-5" />
      </div>
      <h3 className="text-base font-semibold text-slate-900">{title}</h3>
      {description && (
        <p className="mt-1 text-sm text-slate-600 max-w-md mx-auto">{description}</p>
      )}
      {actionLabel && onAction && (
        <button
          type="button"
          onClick={onAction}
          className="mt-4 inline-flex items-center justify-center px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors whitespace-nowrap"
        >
          {actionLabel}
        </button>
      )}
    </div>
  );
}

export function ErrorBanner({ message, onRetry }) {
  return (
    <div className="bg-red-50 border border-red-200 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
      <div className="flex items-start gap-2.5 text-sm text-red-800">
        <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" />
        <span>{message}</span>
      </div>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-red-900 bg-white border border-red-200 rounded-lg hover:bg-red-100 transition-colors whitespace-nowrap shrink-0"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          Retry
        </button>
      )}
    </div>
  );
}

export function SafeImage({ src, alt, className = '', fallbackTitle = 'AgriSathi' }) {
  const [failed, setFailed] = useState(false);

  if (!src || failed) {
    return (
      <div
        className={`bg-gradient-to-br from-emerald-900 via-emerald-800 to-emerald-950 text-emerald-50 flex flex-col items-center justify-center p-4 ${className}`}
      >
        <Sprout className="w-7 h-7 mb-1.5 opacity-80" />
        <span className="text-xs font-medium text-center">{fallbackTitle}</span>
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      referrerPolicy="no-referrer"
      onError={() => setFailed(true)}
      className={className}
    />
  );
}

export function Modal({ open, onClose, title, children }) {
  if (!open) return null;
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/45 p-4"
      role="dialog"
      aria-modal="true"
    >
      <div className="bg-white border border-slate-200 rounded-xl w-full max-w-lg max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">{title}</h2>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="p-1.5 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
        <div className="p-5">{children}</div>
      </div>
    </div>
  );
}
