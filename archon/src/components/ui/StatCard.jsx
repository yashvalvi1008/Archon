import clsx from 'clsx'
import { Skeleton } from './Skeleton.jsx'
import { TrendingUp, TrendingDown } from 'lucide-react'

export function StatCard({ label, value, icon: Icon, trend, loading, color }) {
  if (loading) {
    return (
      <div className="card p-5 space-y-3">
        <div className="flex justify-between">
          <Skeleton className="h-3 w-20" />
          <Skeleton className="h-8 w-8 rounded-lg" />
        </div>
        <Skeleton className="h-8 w-28" />
        <Skeleton className="h-2.5 w-16" />
      </div>
    )
  }

  return (
    <div className="card card-hover p-5 group relative overflow-hidden">
      {/* Subtle glow orb */}
      <div className="absolute -top-6 -right-6 w-20 h-20 rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-500 blur-2xl pointer-events-none bg-white/5" />

      <div className="flex items-start justify-between gap-3 relative">
        <div className="min-w-0 flex-1">
          <p className="text-[10px] font-bold text-white/25 uppercase tracking-[0.2em] mb-2.5">
            {label}
          </p>
          <p className="text-3xl font-black font-display text-white leading-none tabular-nums">
            {value ?? '—'}
          </p>
          {trend && (
            <p className={clsx(
              'flex items-center gap-1 text-xs mt-2.5 font-semibold',
              trend.positive ? 'text-emerald-400' : 'text-red-400'
            )}>
              {trend.positive
                ? <TrendingUp size={11} strokeWidth={2.5} />
                : <TrendingDown size={11} strokeWidth={2.5} />
              }
              {trend.text}
            </p>
          )}
        </div>
        {Icon && (
          <div className="p-2.5 rounded-xl shrink-0 transition-all duration-200 group-hover:scale-110"
            style={{
              background: 'rgba(255,255,255,0.06)',
              border: '1px solid rgba(255,255,255,0.08)',
            }}
          >
            <Icon size={17} className="text-white/40 group-hover:text-white/60 transition-colors" />
          </div>
        )}
      </div>
    </div>
  )
}
