import { useState } from 'react'
import { format } from 'date-fns'
import { RefreshCw, Eye } from 'lucide-react'
import { adminApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { DataTable } from '../../components/common/DataTable.jsx'
import { SearchBar, FilterSelect } from '../../components/common/SearchBar.jsx'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { StatusBadge, TypeBadge } from '../../components/ui/Badge.jsx'
import { Modal } from '../../components/ui/Modal.jsx'
import { StatCard } from '../../components/ui/StatCard.jsx'
import { HardDrive, CheckCircle, XCircle, Database } from 'lucide-react'

function HashCell({ hash }) {
  const [copied, setCopied] = useState(false)
  const short = hash.slice(0, 12) + '…'

  const copy = () => {
    navigator.clipboard.writeText(hash)
    setCopied(true)
    setTimeout(() => setCopied(false), 1500)
  }

  return (
    <button
      onClick={copy}
      title={hash}
      className="font-mono text-xs bg-white/5 border border-white/10 px-2 py-0.5 rounded hover:bg-white/10 transition-colors text-white/50"
    >
      {copied ? '✓ Copied' : short}
    </button>
  )
}

export default function BackupMonitoring() {
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState('all')
  const [statusFilter, setStatusFilter] = useState('all')
  const [detail, setDetail] = useState(null)

  const { data: backups, loading, execute: reload } = useAsync(
    () => adminApi.getBackups({ search, type: typeFilter, status: statusFilter }),
    [search, typeFilter, statusFilter]
  )

  const stats = backups ? {
    total: backups.length,
    success: backups.filter(b => b.status === 'success').length,
    failed: backups.filter(b => b.status === 'failed').length,
    full: backups.filter(b => b.type === 'full').length,
  } : null

  const columns = [
    { key: 'id', label: 'Backup ID', sortable: true,
      render: v => <span className="font-mono text-xs text-white/60 font-medium">{v}</span>
    },
    { key: 'user', label: 'User', sortable: true,
      render: (v, row) => (
        <div>
          <p className="text-sm font-medium text-white/80">{v}</p>
          <p className="text-xs text-white/35">{row.database}</p>
        </div>
      )
    },
    { key: 'type', label: 'Type', render: v => <TypeBadge type={v} /> },
    { key: 'timestamp', label: 'Timestamp', sortable: true,
      render: v => (
        <span className="text-xs text-white/40 font-mono">
          {format(v, 'MMM d, HH:mm:ss')}
        </span>
      )
    },
    { key: 'size', label: 'Size', sortable: true,
      render: v => <span className="text-xs font-medium text-white/60">{v}</span>
    },
    { key: 'hash', label: 'SHA-256', render: v => <HashCell hash={v} /> },
    { key: 'status', label: 'Status', render: v => <StatusBadge status={v} /> },
    { key: 'id', label: '', className: 'w-12',
      render: (_, row) => (
        <button onClick={() => setDetail(row)} className="btn-ghost p-1.5">
          <Eye size={14} />
        </button>
      )
    },
  ]

  return (
    <div className="space-y-5 animate-slide-up">
      <PageHeader
        title="Backup Monitoring"
        description="Monitor all backup operations across the platform"
        actions={
          <button onClick={reload} className="btn-secondary">
            <RefreshCw size={14} /> Refresh
          </button>
        }
      />

      {/* Quick stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Records" value={stats?.total ?? '—'} icon={HardDrive} color="blue" loading={loading} />
        <StatCard label="Successful" value={stats?.success ?? '—'} icon={CheckCircle} color="emerald" loading={loading} />
        <StatCard label="Failed" value={stats?.failed ?? '—'} icon={XCircle} color="rose" loading={loading} />
        <StatCard label="Full Backups" value={stats?.full ?? '—'} icon={Database} color="violet" loading={loading} />
      </div>

      {/* Filters */}
      <div className="card p-4">
        <div className="flex flex-wrap gap-3">
          <SearchBar value={search} onChange={setSearch} placeholder="Search by ID, user, or database…" className="flex-1 min-w-48" />
          <FilterSelect value={typeFilter} onChange={setTypeFilter} className="w-36"
            options={[{ value: 'all', label: 'All Types' }, { value: 'full', label: 'Full' }, { value: 'incremental', label: 'Incremental' }]}
          />
          <FilterSelect value={statusFilter} onChange={setStatusFilter} className="w-36"
            options={[{ value: 'all', label: 'All Statuses' }, { value: 'success', label: 'Success' }, { value: 'failed', label: 'Failed' }]}
          />
        </div>
        {!loading && backups && (
          <p className="text-xs text-white/35 mt-3">
            Showing <span className="font-medium text-white/60">{backups.length}</span> records
          </p>
        )}
      </div>

      <div className="card overflow-hidden">
        <DataTable columns={columns} data={backups} loading={loading} />
      </div>

      {/* Detail modal */}
      <Modal open={!!detail} onClose={() => setDetail(null)} title="Backup Details" size="md">
        {detail && (
          <div className="space-y-3">
            {[
              ['Backup ID', detail.id, 'mono'],
              ['User', detail.user],
              ['Database', detail.database, 'mono'],
              ['Type', <TypeBadge type={detail.type} />],
              ['Status', <StatusBadge status={detail.status} />],
              ['Timestamp', format(detail.timestamp, 'PPpp')],
              ['File Size', detail.size],
              ['SHA-256 Hash', detail.hash, 'mono break-all'],
            ].map(([k, v, cls]) => (
              <div key={k} className="grid grid-cols-3 gap-2 py-2 border-b border-white/5 last:border-0">
                <dt className="text-xs font-medium text-white/35 self-center">{k}</dt>
                <dd className={`col-span-2 text-sm text-white/70 ${cls?.includes('mono') ? 'font-mono text-xs' : ''}`}>{v}</dd>
              </div>
            ))}
          </div>
        )}
      </Modal>
    </div>
  )
}
