import { useState, useRef, useEffect } from 'react'
import { format } from 'date-fns'
import { RefreshCw, Download, Filter } from 'lucide-react'
import { adminApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { FilterSelect } from '../../components/common/SearchBar.jsx'
import { LogLevelBadge } from '../../components/ui/Badge.jsx'
import { Skeleton } from '../../components/ui/Skeleton.jsx'
import clsx from 'clsx'

const LEVEL_STYLES = {
  info: 'text-white/60',
  error: 'text-red-400 bg-red-950/20',
  warning: 'text-amber-400 bg-amber-950/20',
}

function LogEntry({ log, index }) {
  return (
    <div
      className={clsx(
        'flex items-start gap-3 px-4 py-2.5 border-b border-white/5 last:border-0 hover:bg-white/3 transition-colors',
        LEVEL_STYLES[log.level]
      )}
      style={{ animationDelay: `${index * 20}ms` }}
    >
      {/* Timestamp */}
      <span className="font-mono text-[11px] text-white/30 shrink-0 pt-0.5 min-w-[120px]">
        {format(log.timestamp, 'MMM d HH:mm:ss')}
      </span>

      {/* Level badge */}
      <span className="shrink-0 pt-0.5">
        <LogLevelBadge level={log.level} />
      </span>

      {/* Context/Source */}
      <span className="font-mono text-[11px] text-white/30 shrink-0 pt-0.5 hidden sm:inline min-w-[120px] truncate">
        {log.context}
      </span>

      {/* Message */}
      <span className="text-xs leading-relaxed font-mono">
        {log.message}
      </span>
    </div>
  )
}

export default function SystemLogs() {
  const [levelFilter, setLevelFilter] = useState('all')
  const [autoScroll, setAutoScroll] = useState(true)
  const logRef = useRef(null)

  const { data: logs, loading, execute: reload } = useAsync(
    () => adminApi.getLogs({ level: levelFilter }),
    [levelFilter]
  )

  // Auto-scroll to bottom
  useEffect(() => {
    if (autoScroll && logRef.current) {
      logRef.current.scrollTop = logRef.current.scrollHeight
    }
  }, [logs, autoScroll])

  const handleDownload = () => {
    const content = logs.map(l =>
      `[${format(l.timestamp, 'yyyy-MM-dd HH:mm:ss')}] [${l.level.toUpperCase()}] [${l.context || ''}] ${l.message}`
    ).join('\n')
    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `archon-logs-${Date.now()}.txt`; a.click()
    URL.revokeObjectURL(url)
  }

  const counts = logs ? {
    error: logs.filter(l => l.level === 'error').length,
    warning: logs.filter(l => l.level === 'warning').length,
    info: logs.filter(l => l.level === 'info').length,
  } : null

  return (
    <div className="space-y-5 animate-slide-up">
      <PageHeader
        title="System Logs"
        description="Real-time operational logs from all ARCHON services"
        actions={
          <>
            <button onClick={reload} className="btn-secondary"><RefreshCw size={14} /> Refresh</button>
            <button onClick={handleDownload} disabled={!logs?.length} className="btn-secondary">
              <Download size={14} /> Export
            </button>
          </>
        }
      />

      {/* Summary pills */}
      {counts && (
        <div className="flex flex-wrap gap-2">
          {[
            { label: 'Errors', count: counts.error, cls: 'bg-red-950/30 text-red-400 border border-red-900/40' },
            { label: 'Warnings', count: counts.warning, cls: 'bg-amber-950/30 text-amber-400 border border-amber-900/40' },
            { label: 'Info', count: counts.info, cls: 'bg-white/5 text-white/50 border border-white/10' },
          ].map(p => (
            <span key={p.label} className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold ${p.cls}`}>
              {p.count} {p.label}
            </span>
          ))}
        </div>
      )}

      {/* Filter bar */}
      <div className="card p-4 flex flex-wrap items-center gap-3">
        <Filter size={14} className="text-white/30" />
        <FilterSelect
          value={levelFilter}
          onChange={setLevelFilter}
          className="w-36"
          options={[
            { value: 'all', label: 'All Levels' },
            { value: 'error', label: 'Errors' },
            { value: 'warning', label: 'Warnings' },
            { value: 'info', label: 'Info' },
          ]}
        />
        <label className="flex items-center gap-2 text-xs text-white/40 cursor-pointer ml-auto">
          <input
            type="checkbox"
            checked={autoScroll}
            onChange={e => setAutoScroll(e.target.checked)}
            className="w-3.5 h-3.5 accent-white"
          />
          Auto-scroll
        </label>
      </div>

      {/* Log viewer */}
      <div className="card overflow-hidden">
        {/* Terminal header */}
        <div className="flex items-center gap-2 px-4 py-3 bg-black border-b border-white/10">
          <div className="flex gap-1.5">
            <span className="w-3 h-3 rounded-full bg-red-500" />
            <span className="w-3 h-3 rounded-full bg-amber-500" />
            <span className="w-3 h-3 rounded-full bg-emerald-500" />
          </div>
          <span className="text-xs text-white/40 font-mono ml-2">archon-system.log</span>
          <span className="ml-auto text-xs text-white/30 font-mono">{logs?.length ?? 0} entries</span>
        </div>

        {/* Log entries */}
        <div
          ref={logRef}
          className="h-[480px] overflow-y-auto font-mono text-xs bg-black/50"
        >
          {loading ? (
            <div className="p-4 space-y-2">
              {Array.from({ length: 12 }).map((_, i) => <Skeleton key={i} className="h-6 w-full" />)}
            </div>
          ) : logs?.length ? (
            logs.map((log, i) => <LogEntry key={log.id} log={log} index={i} />)
          ) : (
            <div className="flex items-center justify-center h-full text-white/25 text-xs">
              No log entries found
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
