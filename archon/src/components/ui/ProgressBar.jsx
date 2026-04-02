import clsx from 'clsx'

export function ProgressBar({ value, max = 100, label, showPercent = true, size = 'md', color }) {
  const percent = Math.min(100, Math.max(0, (value / max) * 100))

  const barColor = color || (percent > 85 ? 'bg-red-500/80' : percent > 65 ? 'bg-amber-500/80' : 'bg-white/70')
  const sizeClass = { sm: 'h-1', md: 'h-1.5', lg: 'h-2' }[size]

  return (
    <div className="space-y-1.5">
      {(label || showPercent) && (
        <div className="flex justify-between items-center">
          {label && <span className="text-xs text-white/40">{label}</span>}
          {showPercent && <span className="text-xs font-medium text-white/60">{percent.toFixed(0)}%</span>}
        </div>
      )}
      <div className={clsx('w-full rounded-full bg-white/10 overflow-hidden', sizeClass)}>
        <div
          className={clsx('h-full rounded-full transition-all duration-500', barColor)}
          style={{ width: `${percent}%` }}
        />
      </div>
    </div>
  )
}
