import clsx from 'clsx'

const DOT_COLORS = {
  success: 'bg-emerald-500',
  error: 'bg-red-500',
  warning: 'bg-amber-500',
  info: 'bg-blue-500',
  neutral: 'bg-gray-400',
}

export function StatusBadge({ status, children, dot = true }) {
  const variant = {
    success: 'badge-success',
    failed: 'badge-error',
    error: 'badge-error',
    warning: 'badge-warning',
    info: 'badge-info',
    active: 'badge-success',
    disabled: 'badge-neutral',
    online: 'badge-success',
    offline: 'badge-error',
    running: 'badge-success',
    stopped: 'badge-error',
    connected: 'badge-success',
    disconnected: 'badge-error',
  }[status] || 'badge-neutral'

  const dotColor = {
    success: DOT_COLORS.success,
    active: DOT_COLORS.success,
    online: DOT_COLORS.success,
    running: DOT_COLORS.success,
    connected: DOT_COLORS.success,
    failed: DOT_COLORS.error,
    error: DOT_COLORS.error,
    offline: DOT_COLORS.error,
    stopped: DOT_COLORS.error,
    disconnected: DOT_COLORS.error,
    warning: DOT_COLORS.warning,
    disabled: DOT_COLORS.neutral,
  }[status] || DOT_COLORS.neutral

  return (
    <span className={variant}>
      {dot && <span className={clsx('w-1.5 h-1.5 rounded-full', dotColor)} />}
      {children || status}
    </span>
  )
}

export function TypeBadge({ type }) {
  if (type === 'full') return <span className="badge-info">Full</span>
  if (type === 'incremental') return <span className="badge-neutral">Incremental</span>
  return <span className="badge-neutral">{type}</span>
}

export function LogLevelBadge({ level }) {
  const map = {
    info: <span className="badge-info">info</span>,
    error: <span className="badge-error">error</span>,
    warning: <span className="badge-warning">warn</span>,
  }
  return map[level] || <span className="badge-neutral">{level}</span>
}
