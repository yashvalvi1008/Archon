import { useState } from 'react'
import { RotateCcw, AlertTriangle, CheckCircle } from 'lucide-react'
import { format, formatDistanceToNow } from 'date-fns'
import toast from 'react-hot-toast'
import { userApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { TypeBadge } from '../../components/ui/Badge.jsx'
import { Modal } from '../../components/ui/Modal.jsx'
import clsx from 'clsx'

function BackupItem({ backup, selected, onSelect }) {
  return (
    <button
      onClick={() => onSelect(backup)}
      className={clsx(
        'w-full flex items-center gap-4 p-4 rounded-xl border-2 text-left transition-all duration-150',
        selected
          ? 'border-white/50 bg-white/10'
          : 'border-white/10 hover:border-white/25 hover:bg-white/5'
      )}
    >
      <div className="w-10 h-10 rounded-lg bg-white/10 border border-white/15 flex items-center justify-center shrink-0">
        <RotateCcw size={18} className="text-white/60" />
      </div>

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-0.5">
          <span className="font-mono text-xs font-semibold text-white/60">{backup.id}</span>
          <TypeBadge type={backup.type} />
        </div>
        <p className="text-xs text-white/35">
          {backup.timestamp ? format(new Date(backup.timestamp), 'PPpp') : '—'} · {backup.size}
        </p>
      </div>

      <div className="text-right shrink-0">
        <p className="text-xs text-white/35">
          {backup.timestamp ? formatDistanceToNow(new Date(backup.timestamp), { addSuffix: true }) : '—'}
        </p>
        {selected && (
          <span className="text-xs font-semibold text-white mt-0.5 block">Selected ✓</span>
        )}
      </div>
    </button>
  )
}

export default function RestorePage() {
  const [selected, setSelected] = useState(null)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const [restoring, setRestoring] = useState(false)
  const [restored, setRestored] = useState(null)

  const { data: backups, loading } = useAsync(userApi.getRestoreList)

  const handleRestore = async () => {
    setRestoring(true)
    try {
      const res = await userApi.restoreBackup(selected.id)
      setRestored(res)
      setConfirmOpen(false)
      toast.success('Database restored successfully!')
    } catch {
      toast.error('Restore failed')
    } finally {
      setRestoring(false)
    }
  }

  if (restored) {
    return (
      <div className="flex flex-col items-center justify-center py-20 animate-slide-up">
        <div className="w-16 h-16 rounded-full bg-emerald-950/30 border border-emerald-900/40 flex items-center justify-center mb-5">
          <CheckCircle size={32} className="text-emerald-400" />
        </div>
        <h2 className="text-xl font-display font-black text-white tracking-tight mb-2">Restore Complete</h2>
        <p className="text-sm text-white/50 mb-1">
          Backup <span className="font-mono font-semibold">{restored.backupId}</span> was successfully restored.
        </p>
        <p className="text-xs text-white/30">
          {format(restored.restoredAt, 'PPpp')}
        </p>
        <button onClick={() => setRestored(null)} className="btn-secondary mt-6">
          Restore Another Backup
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-5 animate-slide-up">
      <PageHeader
        title="Restore Database"
        description="Select a backup point to restore your database to a previous state"
      />

      {/* Warning */}
      <div className="flex items-start gap-3 p-4 rounded-xl bg-amber-950/20 border border-amber-900/40">
        <AlertTriangle size={18} className="text-amber-400 shrink-0 mt-0.5" />
        <div>
          <p className="text-sm font-bold text-amber-400">Important — Read Before Restoring</p>
          <p className="text-xs text-amber-400/70 mt-1">
            Restoring a backup will overwrite your current database with the selected backup state.
            Any data created after the backup timestamp will be permanently lost.
          </p>
        </div>
      </div>

      {/* Backup list */}
      <div className="space-y-3">
        <h3 className="text-xs font-bold text-white/40 uppercase tracking-widest">
          Available Restore Points
          {backups && <span className="ml-2 font-normal normal-case">({backups.length})</span>}
        </h3>

        {loading ? (
          <div className="space-y-3">
            {[1,2,3].map(i => (
              <div key={i} className="h-20 rounded-xl bg-white/5 border border-white/8 animate-pulse" />
            ))}
          </div>
        ) : backups?.length ? (
          <div className="space-y-2.5">
            {backups.map(b => (
              <BackupItem
                key={b.id}
                backup={b}
                selected={selected?.id === b.id}
                onSelect={setSelected}
              />
            ))}
          </div>
        ) : (
          <div className="card p-10 text-center">
            <p className="text-sm text-white/30">No available backups to restore from.</p>
          </div>
        )}
      </div>

      {/* Restore button */}
      {selected && (
        <div className="sticky bottom-4 animate-slide-up">
          <div className="card p-4 shadow-modal flex items-center gap-4">
            <div className="flex-1 min-w-0">
              <p className="text-xs text-white/35">Selected backup</p>
              <p className="text-sm font-medium text-white/80 truncate">
                <span className="font-mono text-white/60">{selected.id}</span>
                {' — '}{format(selected.timestamp, 'MMM d, HH:mm')}
              </p>
            </div>
            <button
              onClick={() => setConfirmOpen(true)}
              className="btn-danger shrink-0"
            >
              <RotateCcw size={14} /> Restore This Backup
            </button>
          </div>
        </div>
      )}

      {/* Confirm modal */}
      <Modal
        open={confirmOpen}
        onClose={() => !restoring && setConfirmOpen(false)}
        title="Confirm Restore"
        size="sm"
        footer={
          !restoring && (
            <>
              <button className="btn-secondary" onClick={() => setConfirmOpen(false)}>Cancel</button>
              <button className="btn-danger" onClick={handleRestore}>Yes, Restore</button>
            </>
          )
        }
      >
        {restoring ? (
          <div className="flex flex-col items-center py-4 gap-3">
            <div className="relative">
              <div className="w-14 h-14 rounded-full border-4 border-white/10 border-t-white/50 animate-spin" />
              <RotateCcw size={20} className="absolute inset-0 m-auto text-white/60" />
            </div>
            <p className="text-sm font-medium text-white/80">Restoring database…</p>
            <p className="text-xs text-white/40 text-center">This process may take several minutes. Please wait.</p>
          </div>
        ) : (
          <div className="space-y-3 text-center">
            <div className="w-12 h-12 rounded-full bg-red-950/30 border border-red-900/40 flex items-center justify-center mx-auto">
              <RotateCcw size={22} className="text-red-400" />
            </div>
            <div>
              <p className="text-sm font-medium text-white/80">Restore to backup <span className="font-mono text-white/60">{selected?.id}</span>?</p>
              <p className="text-xs text-white/40 mt-1">
                Created {selected?.timestamp ? formatDistanceToNow(new Date(selected.timestamp), { addSuffix: true }) : '—'}.
                All data after this point will be lost permanently.
              </p>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
