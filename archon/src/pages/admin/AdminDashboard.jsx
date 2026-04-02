import { useEffect } from 'react'
import { Users, Database, HardDrive, Server, CheckCircle, Clock, TrendingUp, Activity } from 'lucide-react'
import { AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { format, formatDistanceToNow } from 'date-fns'
import { adminApi } from '../../services/api.js'
import { backupTrendData, storageData } from '../../services/mockData.js'
import { useAsync } from '../../hooks/useAsync.js'
import { StatCard } from '../../components/ui/StatCard.jsx'
import { StatusBadge } from '../../components/ui/Badge.jsx'
import { ProgressBar } from '../../components/ui/ProgressBar.jsx'
import { Skeleton } from '../../components/ui/Skeleton.jsx'

// ─── Custom Tooltip ───────────────────────────────────────────────────────────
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

// ─── System Health Card ───────────────────────────────────────────────────────
function HealthItem({ label, status, detail }) {
  return (
    <div className="flex items-center justify-between py-2.5 border-b border-white/10 last:border-0">
      <div>
        <p className="text-sm font-medium text-white/70">{label}</p>
        {detail && <p className="text-xs text-white/30 mt-0.5">{detail}</p>}
      </div>
      <StatusBadge status={status} />
    </div>
  )
}

// ─── Main page ────────────────────────────────────────────────────────────────
export default function AdminDashboard() {
  const { data: stats, loading } = useAsync(adminApi.getStats)

  return (
    <div className="space-y-6 animate-slide-up">
      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Users" value={loading ? '—' : stats?.totalUsers} icon={Users} color="blue" loading={loading} trend={{ positive: true, text: '+2 this week' }} />
        <StatCard label="Databases" value={loading ? '—' : stats?.totalDatabases} icon={Database} color="violet" loading={loading} />
        <StatCard label="Total Backups" value={loading ? '—' : stats?.totalBackups} icon={HardDrive} color="cyan" loading={loading} trend={{ positive: true, text: '12 today' }} />
        <StatCard label="Success Rate" value={loading ? '—' : `${stats?.successRate}%`} icon={TrendingUp} color="emerald" loading={loading} />
      </div>

      {/* Backup activity chart + System health */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Trend chart */}
        <div className="card p-5 lg:col-span-2">
          <div className="flex items-center justify-between mb-5">
            <div>
              <h3 className="font-display font-bold text-white tracking-tight">Backup Activity</h3>
              <p className="text-xs text-white/30 mt-0.5">Last 14 days</p>
            </div>
            <Activity size={15} className="text-white/25" />
          </div>
          <ResponsiveContainer width="100%" height={200}>
            <AreaChart data={backupTrendData} margin={{ top: 0, right: 0, left: -25, bottom: 0 }}>
              <defs>
                <linearGradient id="fullGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="rgba(255,255,255,1)" stopOpacity={0.12} />
                  <stop offset="95%" stopColor="rgba(255,255,255,1)" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="incrGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="rgba(255,255,255,1)" stopOpacity={0.06} />
                  <stop offset="95%" stopColor="rgba(255,255,255,1)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="date" tick={{ fontSize: 11, fill: 'rgba(255,255,255,0.3)' }} tickLine={false} axisLine={false} />
              <YAxis tick={{ fontSize: 11, fill: 'rgba(255,255,255,0.3)' }} tickLine={false} axisLine={false} />
              <Tooltip content={<ChartTooltip />} />
              <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12, color: 'rgba(255,255,255,0.4)' }} />
              <Area type="monotone" dataKey="full" name="Full" stroke="rgba(255,255,255,0.6)" strokeWidth={1.5} fill="url(#fullGrad)" dot={false} />
              <Area type="monotone" dataKey="incremental" name="Incremental" stroke="rgba(255,255,255,0.3)" strokeWidth={1.5} fill="url(#incrGrad)" dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* System health */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-display font-bold text-white tracking-tight">System Health</h3>
            <Server size={15} className="text-white/25" />
          </div>
          {loading ? (
            <div className="space-y-3">
              {[1,2,3,4].map(i => <Skeleton key={i} className="h-10 w-full" />)}
            </div>
          ) : (
            <>
              <HealthItem
                label="MySQL Server"
                status={stats?.mysqlStatus}
                detail="Version 8.0.36"
              />
              <HealthItem
                label="Cron Scheduler"
                status={stats?.cronStatus}
                detail="Next run in 2h 14m"
              />
              <HealthItem
                label="Backup Engine"
                status="online"
                detail="All workers nominal"
              />
              <HealthItem
                label="Storage Monitor"
                status={stats?.storagePercent > 85 ? 'warning' : 'online'}
                detail={`${stats?.storagePercent}% utilized`}
              />
            </>
          )}

          {/* Storage bar */}
          {!loading && (
            <div className="mt-4 pt-4 border-t border-white/10">
              <ProgressBar
                value={stats?.storagePercent}
                label="Storage Usage"
              />
              <p className="text-xs text-white/30 mt-2">
                {stats?.storageUsed} used of {stats?.storageLimit}
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Storage breakdown + Recent timestamps */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Pie chart */}
        <div className="card p-5">
          <h3 className="font-display font-bold text-white tracking-tight mb-4">Storage by Database</h3>
          <ResponsiveContainer width="100%" height={180}>
            <PieChart>
              <Pie data={storageData} cx="50%" cy="50%" innerRadius={50} outerRadius={75} paddingAngle={3} dataKey="value">
                {storageData.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
              </Pie>
              <Tooltip formatter={(v) => [`${v} GB`, '']} contentStyle={{ fontSize: 12, background: '#0e0e0e', border: '1px solid rgba(255,255,255,0.1)', borderRadius: 10, color: '#fff' }} />
            </PieChart>
          </ResponsiveContainer>
          <div className="mt-3 space-y-1.5">
            {storageData.map(d => (
              <div key={d.name} className="flex items-center justify-between text-xs">
                <span className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full shrink-0" style={{ background: d.fill }} />
                  <span className="text-white/40 truncate max-w-[120px]">{d.name}</span>
                </span>
                <span className="font-medium text-white/60">{d.value} GB</span>
              </div>
            ))}
          </div>
        </div>

        {/* Recent backup timestamps */}
        <div className="card p-5 lg:col-span-2">
          <h3 className="font-display font-bold text-white tracking-tight mb-4">Recent Backup Events</h3>
          {loading ? (
            <div className="space-y-3">{[1,2,3,4].map(i => <Skeleton key={i} className="h-12" />)}</div>
          ) : (
            <div className="space-y-1">
              {[
                { icon: CheckCircle, color: 'text-emerald-400', label: 'Last Full Backup',   value: stats?.lastFullBackup,        sub: stats?.lastFullBackup        ? formatDistanceToNow(stats.lastFullBackup, { addSuffix: true })        : '—' },
                { icon: Clock,        color: 'text-white/40',    label: 'Last Incremental',   value: stats?.lastIncrementalBackup, sub: stats?.lastIncrementalBackup  ? formatDistanceToNow(stats.lastIncrementalBackup, { addSuffix: true }) : '—' },
              ].map((item, i) => (
                <div key={i} className="flex items-center gap-3 p-3 rounded-lg hover:bg-white/4 transition-colors">
                  <item.icon size={18} className={item.color} />
                  <div className="flex-1">
                    <p className="text-sm font-medium text-white/70">{item.label}</p>
                    <p className="text-xs text-white/30">{item.sub}</p>
                  </div>
                  <p className="text-xs font-mono text-white/30 hidden sm:block">
                    {item.value ? format(item.value, 'MMM d, HH:mm') : '—'}
                  </p>
                </div>
              ))}
            </div>
          )}

          {/* Mini bar chart */}
          <div className="mt-4 pt-4 border-t border-white/10">
            <p className="text-xs text-white/25 mb-3">Backups this week by day</p>
            <ResponsiveContainer width="100%" height={70}>
              <BarChart data={backupTrendData.slice(-7)} margin={{ top: 0, right: 0, left: -30, bottom: 0 }}>
                <XAxis dataKey="date" tick={{ fontSize: 10, fill: 'rgba(255,255,255,0.3)' }} tickLine={false} axisLine={false} />
                <Tooltip content={<ChartTooltip />} />
                <Bar dataKey="full" name="Full" stackId="a" fill="rgba(255,255,255,0.5)" radius={[0, 0, 2, 2]} />
                <Bar dataKey="incremental" name="Incremental" stackId="a" fill="rgba(255,255,255,0.2)" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  )
}
