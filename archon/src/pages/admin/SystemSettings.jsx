import { useState, useEffect } from 'react'
import { Save, FolderOpen, Clock, RefreshCw } from 'lucide-react'
import toast from 'react-hot-toast'
import { adminApi } from '../../services/api.js'
import { useAsync } from '../../hooks/useAsync.js'
import { PageHeader } from '../../components/common/PageHeader.jsx'
import { Skeleton } from '../../components/ui/Skeleton.jsx'

function Toggle({ checked, onChange, label, description }) {
  return (
    <label className="flex items-start gap-3 cursor-pointer group">
      <div className="relative mt-0.5 shrink-0">
        <input type="checkbox" checked={checked} onChange={e => onChange(e.target.checked)} className="sr-only peer" />
        <div className="w-10 h-[22px] rounded-full bg-white/10 peer-checked:bg-white transition-colors duration-200" />
        <div className="absolute top-0.5 left-0.5 w-4 h-4 bg-black rounded-full shadow transition-transform duration-200 peer-checked:translate-x-[18px] peer-checked:bg-black peer-not-checked:bg-white/80" />
      </div>
      <div>
        <p className="text-sm font-medium text-white/80 group-hover:text-white transition-colors">{label}</p>
        {description && <p className="text-xs text-white/35 mt-0.5">{description}</p>}
      </div>
    </label>
  )
}

function SettingSection({ icon: Icon, title, children }) {
  return (
    <div className="card p-5 space-y-4">
      <div className="flex items-center gap-2.5 pb-3 border-b border-white/8">
        <div className="p-1.5 rounded-lg bg-white/10">
          <Icon size={16} className="text-white/70" />
        </div>
        <h3 className="font-display font-bold text-white tracking-tight text-sm">{title}</h3>
      </div>
      {children}
    </div>
  )
}

const CRON_PRESETS = [
  { label: 'Every 6 hours', value: '0 */6 * * *' },
  { label: 'Every 12 hours', value: '0 */12 * * *' },
  { label: 'Daily at 2:00 AM', value: '0 2 * * *' },
  { label: 'Weekly on Sunday', value: '0 2 * * 0' },
  { label: 'Custom', value: 'custom' },
]

export default function SystemSettings() {
  const { data: saved, loading } = useAsync(adminApi.getSettings)
  const [form, setForm] = useState(null)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (saved) setForm({ ...saved })
  }, [saved])

  const set = (key, value) => setForm(f => ({ ...f, [key]: value }))

  const handleSave = async () => {
    setSaving(true)
    try {
      await adminApi.saveSettings(form)
      toast.success('Settings saved successfully')
    } catch {
      toast.error('Failed to save settings')
    } finally {
      setSaving(false)
    }
  }

  if (loading || !form) {
    return (
      <div className="space-y-5">
        <div className="flex items-center justify-between mb-6">
          <Skeleton className="h-8 w-48" />
        </div>
        {[1,2,3].map(i => (
          <div key={i} className="card p-5 space-y-4">
            <Skeleton className="h-5 w-32" />
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-3/4" />
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="space-y-5 animate-slide-up max-w-2xl">
      <PageHeader
        title="System Settings"
        description="Configure backup schedules, storage, and automation"
        actions={
          <button onClick={handleSave} disabled={saving} className="btn-primary">
            {saving ? <><span className="w-3.5 h-3.5 border-2 border-black/30 border-t-black rounded-full animate-spin" /> Saving…</> : <><Save size={14} /> Save Changes</>}
          </button>
        }
      />

      {/* Storage config */}
      <SettingSection icon={FolderOpen} title="Storage Configuration">
        <div>
          <label className="block text-xs font-semibold tracking-widest text-white/40 uppercase mb-1.5">Backup Directory</label>
          <input
            type="text"
            value={form.backupDir}
            onChange={e => set('backupDir', e.target.value)}
            className="input-base font-mono text-sm"
            placeholder="/var/archon/backups"
          />
          <p className="text-xs text-white/30 mt-1.5">Absolute path where backup files will be stored on the server</p>
        </div>

        <div>
          <label className="block text-xs font-semibold tracking-widest text-white/40 uppercase mb-1.5">
            Storage Limit (GB)
          </label>
          <div className="flex items-center gap-3">
            <input
              type="range"
              min={256}
              max={10240}
              step={256}
              value={form.storageLimit}
              onChange={e => set('storageLimit', Number(e.target.value))}
              className="flex-1 accent-white"
            />
            <span className="w-20 text-center text-sm font-semibold text-white bg-white/10 border border-white/15 px-3 py-1.5 rounded-lg font-mono">
              {form.storageLimit >= 1024 ? `${(form.storageLimit / 1024).toFixed(1)} TB` : `${form.storageLimit} GB`}
            </span>
          </div>
        </div>

        <div>
          <label className="block text-xs font-semibold tracking-widest text-white/40 uppercase mb-1.5">
            Retention Period (days)
          </label>
          <input
            type="number"
            min={7}
            max={365}
            value={form.retentionDays}
            onChange={e => set('retentionDays', Number(e.target.value))}
            className="input-base w-32"
          />
        </div>
      </SettingSection>

      {/* Backup schedule */}
      <SettingSection icon={Clock} title="Backup Schedule">
        <div>
          <label className="block text-xs font-semibold tracking-widest text-white/40 uppercase mb-1.5">Full Backup Schedule</label>
          <select
            value={CRON_PRESETS.find(p => p.value === form.fullBackupCron)?.value || 'custom'}
            onChange={e => {
              if (e.target.value !== 'custom') set('fullBackupCron', e.target.value)
            }}
            className="input-base mb-2"
          >
            {CRON_PRESETS.map(p => <option key={p.value} value={p.value} className="bg-[#0e0e0e] text-white">{p.label}</option>)}
          </select>
          <input
            type="text"
            value={form.fullBackupCron}
            onChange={e => set('fullBackupCron', e.target.value)}
            className="input-base font-mono text-sm"
            placeholder="0 2 * * 0"
          />
          <p className="text-xs text-white/30 mt-1.5">Cron expression (minute hour day month weekday)</p>
        </div>

        <div>
          <label className="block text-xs font-semibold tracking-widest text-white/40 uppercase mb-1.5">Incremental Backup Schedule</label>
          <select
            value={CRON_PRESETS.find(p => p.value === form.incrementalCron)?.value || 'custom'}
            onChange={e => { if (e.target.value !== 'custom') set('incrementalCron', e.target.value) }}
            className="input-base mb-2"
          >
            {CRON_PRESETS.map(p => <option key={p.value} value={p.value} className="bg-[#0e0e0e] text-white">{p.label}</option>)}
          </select>
          <input
            type="text"
            value={form.incrementalCron}
            onChange={e => set('incrementalCron', e.target.value)}
            className="input-base font-mono text-sm"
            placeholder="0 */6 * * *"
          />
        </div>
      </SettingSection>

      {/* Automation toggles */}
      <SettingSection icon={RefreshCw} title="Automation & Features">
        <div className="space-y-4">
          <Toggle
            checked={form.automationEnabled}
            onChange={v => set('automationEnabled', v)}
            label="Enable Automated Backups"
            description="Allow the cron scheduler to trigger backups automatically"
          />
          <Toggle
            checked={form.compressionEnabled}
            onChange={v => set('compressionEnabled', v)}
            label="Backup Compression"
            description="Compress backup files to reduce storage usage (may increase CPU)"
          />
          <Toggle
            checked={form.notificationsEnabled}
            onChange={v => set('notificationsEnabled', v)}
            label="Email Notifications"
            description="Send alerts on backup failures and system events"
          />
        </div>
      </SettingSection>

      {/* Save footer */}
      <div className="flex justify-end pt-2">
        <button onClick={handleSave} disabled={saving} className="btn-primary">
          {saving
            ? <><span className="w-3.5 h-3.5 border-2 border-black/30 border-t-black rounded-full animate-spin" /> Saving…</>
            : <><Save size={14} /> Save All Changes</>
          }
        </button>
      </div>
    </div>
  )
}
