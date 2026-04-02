import { HardDrive, Database, Clock, BarChart2, CheckCircle, AlertCircle } from 'lucide-react'
import { format, formatDistanceToNow } from 'date-fns'
import { userApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { StatCard } from '../../components/ui/StatCard.jsx'
import { StatusBadge } from '../../components/ui/Badge.jsx'
import { ProgressBar } from '../../components/ui/ProgressBar.jsx'
import { Skeleton } from '../../components/ui/Skeleton.jsx'
import { backupTrendData } from '../../services/mockData.js'
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Link } from 'react-router-dom'

function ChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-[#0e0e0e] border border-white/10 rounded-xl p-3 shadow-xl text-xs">
      <p className="font-semibold mb-1 text-white/70">{label}</p>
      {payload.map(p => (
        <p key={p.name} style={{ color: p.color }} className="flex items-center gap-2">
          <span className="font-medium">{p.name}:</span> {p.value}
        </p>
      ))}
    </div>
  )
}

function QuickActionCard({ to, icon: Icon, label, description }) {
  return (
    <Link
      to={to}
      className="card card-hover p-4 flex items-center gap-3"
    >
      <div className="w-10 h-10 rounded-lg bg-white/10 border border-white/15 flex items-center justify-center shrink-0">
        <Icon size={18} className="text-white/70" />
      </div>
      <div>
        <p className="text-sm font-semibold text-white/80">{label}</p>
        <p className="text-xs text-white/35 mt-0.5">{description}</p>
      </div>
    </Link>
  )
}

export default function UserDashboard() {
  const { data, loading } = useAsync(userApi.getDashboard)

  return (
    <div className="space-y-6 animate-slide-up">
      {/* DB status banner */}
      {!loading && data && (
        <div className={`rounded-xl px-5 py-3.5 flex items-center gap-3 border ${
          data.dbStatus === 'connected'
            ? 'bg-emerald-950/20 border-emerald-900/40'
            : 'bg-red-950/20 border-red-900/40'
        }`}>
          {data.dbStatus === 'connected'
            ? <CheckCircle size={18} className="text-emerald-400 shrink-0" />
            : <AlertCircle size={18} className="text-red-400 shrink-0" />
          }
          <div className="flex-1">
            <span className="text-sm font-medium text-white/80">
              Database <span className="font-mono">{data.dbName}</span> —{' '}
              <StatusBadge status={data.dbStatus} dot={false} />
            </span>
          </div>
          {data.dbStatus !== 'connected' && (
            <Link to="/user/connection" className="text-xs font-medium text-white/60 hover:text-white transition-colors underline underline-offset-2">
              Configure →
            </Link>
          )}
        </div>
      )}

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Backups" value={loading ? '—' : data?.totalBackups} icon={HardDrive} color="blue" loading={loading} />
        <StatCard label="Storage Used" value={loading ? '—' : data?.storageUsed} icon={Database} color="violet" loading={loading} />
        <StatCard label="Last Full" value={loading || !data?.lastFullBackup ? '—' : formatDistanceToNow(data.lastFullBackup, { addSuffix: true })} icon={Clock} color="cyan" loading={loading} />
        <StatCard label="Last Incremental" value={loading || !data?.lastIncrementalBackup ? '—' : formatDistanceToNow(data.lastIncrementalBackup, { addSuffix: true })} icon={BarChart2} color="emerald" loading={loading} />
      </div>

      {/* Storage bar + chart */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Storage card */}
        <div className="card p-5 space-y-4">
          <h3 className="font-display font-bold text-white tracking-tight">Storage Usage</h3>
          {loading ? (
            <div className="space-y-3"><Skeleton className="h-4" /><Skeleton className="h-2" /></div>
          ) : (
            <>
              <ProgressBar value={data?.storagePercent} label={`${data?.storageUsed} of ${data?.storageLimit}`} />
              <div className="text-xs text-white/35 space-y-1.5 mt-3">
                <div className="flex justify-between">
                  <span>Used</span>
                  <span className="font-medium text-white/60">{data?.storageUsed}</span>
                </div>
                <div className="flex justify-between">
                  <span>Available</span>
                  <span className="font-medium text-white/60">{data?.storageLimit}</span>
                </div>
              </div>
            </>
          )}
        </div>

        {/* Backup trend */}
        <div className="card p-5 lg:col-span-2">
          <h3 className="font-display font-bold text-white tracking-tight mb-4">My Backup Activity</h3>
          <ResponsiveContainer width="100%" height={140}>
            <AreaChart data={backupTrendData.slice(-10)} margin={{ top: 0, right: 0, left: -28, bottom: 0 }}>
              <defs>
                <linearGradient id="userGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="rgba(255,255,255,1)" stopOpacity={0.12} />
                  <stop offset="95%" stopColor="rgba(255,255,255,1)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="date" tick={{ fontSize: 10, fill: 'rgba(255,255,255,0.3)' }} tickLine={false} axisLine={false} />
              <YAxis tick={{ fontSize: 10, fill: 'rgba(255,255,255,0.3)' }} tickLine={false} axisLine={false} />
              <Tooltip content={<ChartTooltip />} />
              <Area type="monotone" dataKey="full" name="Full" stroke="rgba(255,255,255,0.6)" strokeWidth={1.5} fill="url(#userGrad)" dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Quick actions */}
      <div>
        <h3 className="font-display font-bold text-white/70 text-sm tracking-wider uppercase mb-3">Quick Actions</h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <QuickActionCard to="/user/backups" icon={HardDrive} label="Create Backup" description="Trigger a new backup now" />
          <QuickActionCard to="/user/restore" icon={Database} label="Restore Database" description="Recover from a backup" />
          <QuickActionCard to="/user/history" icon={BarChart2} label="View History" description="Browse all backup records" />
        </div>
      </div>
    </div>
  )
}
