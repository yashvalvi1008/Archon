import { useState } from 'react'
import { HardDrive, Layers, Play } from 'lucide-react'
import { format } from 'date-fns'
import toast from 'react-hot-toast'
import { userApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { DataTable } from '../../components/common/DataTable.jsx'
import { StatusBadge, TypeBadge } from '../../components/ui/Badge.jsx'

function BackupTypeCard({ type, title, description, icon: Icon, loading, onClick }) {
  return (
    <div className="card p-5">
      <div className="flex items-start gap-3 mb-4">
        <div className="w-10 h-10 rounded-xl bg-white/10 border border-white/15 flex items-center justify-center shrink-0">
          <Icon size={20} className="text-white/70" />
        </div>
        <div>
          <h3 className="font-display font-bold text-white tracking-tight">{title}</h3>
          <p className="text-xs text-white/35 mt-0.5">{description}</p>
        </div>
      </div>
      <button
        onClick={() => onClick(type)}
        disabled={loading}
        className="w-full btn-primary justify-center"
      >
        {loading ? (
          <><span className="w-4 h-4 border-2 border-black/30 border-t-black rounded-full animate-spin" /> Running…</>
        ) : (
          <><Play size={14} /> Start {title}</>
        )}
      </button>
    </div>
  )
}

export default function BackupManagement() {
  const [runningType, setRunningType] = useState(null)
  const { data: backups, loading, setData } = useAsync(userApi.getMyBackups)

  const handleBackup = async (type) => {
    setRunningType(type)
    try {
      const res = await userApi.triggerBackup(type)
      if (res.success) {
        toast.success(`${type === 'full' ? 'Full' : 'Incremental'} backup completed!`)
        setData(prev => [{ ...res.backup, user: 'john.doe', database: 'acme_prod', hash: 'a3f2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f5a4b3c2d1e0f9' + Date.now().toString(16), userId: 'u1', id: res.backup.id }, ...(prev || [])])
      }
    } catch {
      toast.error('Backup failed')
    } finally {
      setRunningType(null)
    }
  }

  const columns = [
    { key: 'id', label: 'Backup ID',
      render: v => <span className="font-mono text-xs text-white/50">{v}</span>
    },
    { key: 'type', label: 'Type', render: v => <TypeBadge type={v} /> },
    { key: 'timestamp', label: 'Timestamp', sortable: true,
      render: v => <span className="text-xs font-mono text-white/40">{format(v, 'MMM d, HH:mm:ss')}</span>
    },
    { key: 'size', label: 'Size', render: v => <span className="text-xs font-medium text-white/60">{v}</span> },
    { key: 'hash', label: 'SHA-256',
      render: v => <span className="font-mono text-xs bg-white/5 border border-white/10 px-2 py-0.5 rounded truncate max-w-[120px] block text-white/40">{v.slice(0, 14)}…</span>
    },
    { key: 'status', label: 'Status', render: v => <StatusBadge status={v} /> },
  ]

  return (
    <div className="space-y-5 animate-slide-up">
      <PageHeader
        title="Backup Management"
        description="Trigger manual backups and view backup history"
      />

      {/* Backup type cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <BackupTypeCard
          type="full"
          title="Full Backup"
          description="Complete snapshot of the entire database. Typically larger but fully self-contained."
          icon={HardDrive}
          loading={runningType === 'full'}
          onClick={handleBackup}
        />
        <BackupTypeCard
          type="incremental"
          title="Incremental Backup"
          description="Only records changes since the last backup. Faster and uses less storage."
          icon={Layers}
          loading={runningType === 'incremental'}
          onClick={handleBackup}
        />
      </div>

      {/* Running indicator */}
      {runningType && (
        <div className="flex items-center gap-3 p-4 rounded-xl bg-white/5 border border-white/10 animate-fade-in">
          <span className="w-5 h-5 border-2 border-white/20 border-t-white/60 rounded-full animate-spin shrink-0" />
          <div>
            <p className="text-sm font-medium text-white/80">
              {runningType === 'full' ? 'Full' : 'Incremental'} backup in progress…
            </p>
            <p className="text-xs text-white/40 mt-0.5">
              This may take a few moments. Please don't close the page.
            </p>
          </div>
        </div>
      )}

      {/* History table */}
      <div className="card overflow-hidden">
        <div className="flex items-center justify-between px-5 py-4 border-b border-white/8">
          <h3 className="font-display font-bold text-white tracking-tight text-sm">Backup History</h3>
          <span className="text-xs text-white/30">{backups?.length ?? 0} records</span>
        </div>
        <DataTable columns={columns} data={backups} loading={loading} />
      </div>
    </div>
  )
}
