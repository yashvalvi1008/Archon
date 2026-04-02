import { useState } from 'react'
import { format } from 'date-fns'
import { Download } from 'lucide-react'
import { userApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { DataTable } from '../../components/common/DataTable.jsx'
import { SearchBar, FilterSelect } from '../../components/common/SearchBar.jsx'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { StatusBadge, TypeBadge } from '../../components/ui/Badge.jsx'
import { StatCard } from '../../components/ui/StatCard.jsx'
import { HardDrive, CheckCircle, XCircle, Clock } from 'lucide-react'

export default function BackupHistory() {
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState('all')

  const { data: backups, loading } = useAsync(userApi.getMyBackups)

  const filtered = backups?.filter(b => {
    const matchSearch = !search || b.id.includes(search) || b.type.includes(search)
    const matchType = typeFilter === 'all' || b.type === typeFilter
    return matchSearch && matchType
  })

  const stats = backups ? {
    total: backups.length,
    success: backups.filter(b => b.status === 'success').length,
    failed: backups.filter(b => b.status === 'failed').length,
    full: backups.filter(b => b.type === 'full').length,
  } : null

  const handleExport = () => {
    if (!backups?.length) return
    const rows = [
      ['ID', 'Type', 'Timestamp', 'Size', 'SHA-256', 'Status'],
      ...backups.map(b => [b.id, b.type, format(b.timestamp, 'yyyy-MM-dd HH:mm:ss'), b.size, b.hash, b.status])
    ]
    const csv = rows.map(r => r.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = `backup-history-${Date.now()}.csv`; a.click()
    URL.revokeObjectURL(url)
  }

  const columns = [
    { key: 'id', label: 'Backup ID', sortable: true,
      render: v => <span className="font-mono text-xs text-white/50 font-medium">{v}</span>
    },
    { key: 'database', label: 'Database',
      render: v => <span className="font-mono text-xs bg-white/5 border border-white/10 px-2 py-0.5 rounded text-white/50">{v}</span>
    },
    { key: 'type', label: 'Type', render: v => <TypeBadge type={v} /> },
    { key: 'timestamp', label: 'Created', sortable: true,
      render: v => <span className="text-xs font-mono text-white/35">{format(v, 'MMM d, HH:mm')}</span>
    },
    { key: 'size', label: 'Size', sortable: true,
      render: v => <span className="text-xs font-medium text-white/60">{v}</span>
    },
    { key: 'hash', label: 'SHA-256',
      render: v => (
        <span className="font-mono text-xs bg-white/5 border border-white/10 px-2 py-0.5 rounded text-white/40">
          {v.slice(0, 16)}…
        </span>
      )
    },
    { key: 'status', label: 'Status', render: v => <StatusBadge status={v} /> },
  ]

  return (
    <div className="space-y-5 animate-slide-up">
      <PageHeader
        title="Backup History"
        description="Complete audit trail of all backup operations"
        actions={
          <button onClick={handleExport} disabled={!backups?.length} className="btn-secondary">
            <Download size={14} /> Export CSV
          </button>
        }
      />

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Backups" value={stats?.total ?? '—'} icon={HardDrive} color="blue" loading={loading} />
        <StatCard label="Successful" value={stats?.success ?? '—'} icon={CheckCircle} color="emerald" loading={loading} />
        <StatCard label="Failed" value={stats?.failed ?? '—'} icon={XCircle} color="rose" loading={loading} />
        <StatCard label="Full Backups" value={stats?.full ?? '—'} icon={Clock} color="violet" loading={loading} />
      </div>

      {/* Filters */}
      <div className="card p-4 flex flex-wrap gap-3">
        <SearchBar value={search} onChange={setSearch} placeholder="Search by ID or type…" className="flex-1 min-w-48" />
        <FilterSelect value={typeFilter} onChange={setTypeFilter} className="w-36"
          options={[{ value: 'all', label: 'All Types' }, { value: 'full', label: 'Full' }, { value: 'incremental', label: 'Incremental' }]}
        />
        {!loading && (
          <p className="w-full text-xs text-white/35">
            Showing <span className="font-medium text-white/60">{filtered?.length}</span> of {backups?.length} records
          </p>
        )}
      </div>

      <div className="card overflow-hidden">
        <DataTable columns={columns} data={filtered} loading={loading} />
      </div>
    </div>
  )
}
