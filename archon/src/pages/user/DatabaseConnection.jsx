import { useState } from 'react'
import { Server, Eye, EyeOff, CheckCircle, XCircle, Plug } from 'lucide-react'
import toast from 'react-hot-toast'
import { userApi } from '../../services/api.js'
import { PageHeader } from '../../components/common/PageHeader.jsx'

function Field({ label, required, children, hint }) {
  return (
    <div>
      <label className="block text-xs font-semibold tracking-widest text-white/40 uppercase mb-1.5">
        {label} {required && <span className="text-red-400 normal-case">*</span>}
      </label>
      {children}
      {hint && <p className="text-xs text-white/30 mt-1">{hint}</p>}
    </div>
  )
}

export default function DatabaseConnection() {
  const [form, setForm] = useState({ host: 'localhost', port: '3306', dbName: '', username: '', password: '' })
  const [errors, setErrors] = useState({})
  const [showPw, setShowPw] = useState(false)
  const [testing, setTesting] = useState(false)
  const [saving, setSaving] = useState(false)
  const [testResult, setTestResult] = useState(null)

  const set = (k, v) => {
    setForm(f => ({ ...f, [k]: v }))
    if (errors[k]) setErrors(e => ({ ...e, [k]: null }))
  }

  const validate = () => {
    const errs = {}
    if (!form.host) errs.host = 'Host is required'
    if (!form.port || isNaN(form.port)) errs.port = 'Valid port required'
    if (!form.dbName) errs.dbName = 'Database name required'
    if (!form.username) errs.username = 'Username required'
    if (!form.password) errs.password = 'Password required'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleTest = async () => {
    if (!validate()) return
    setTesting(true)
    setTestResult(null)
    try {
      const res = await userApi.testConnection(form)
      setTestResult(res)
      if (res.success) toast.success('Connection successful!')
      else toast.error(res.message)
    } catch {
      toast.error('Connection test failed')
      setTestResult({ success: false, message: 'Unexpected error' })
    } finally {
      setTesting(false)
    }
  }

  const handleSave = async () => {
    if (!validate()) return
    setSaving(true)
    try {
      await userApi.saveConnection(form)
      toast.success('Database connection saved')
    } catch {
      toast.error('Failed to save connection')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-5 animate-slide-up max-w-xl">
      <PageHeader
        title="Database Connection"
        description="Connect your MySQL database to enable automated backups"
      />

      <div className="card p-6 space-y-5">
        <div className="flex items-center gap-2.5 pb-4 border-b border-white/8">
          <div className="p-2 rounded-lg bg-white/10">
            <Server size={16} className="text-white/70" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white tracking-tight">MySQL Connection Details</h3>
            <p className="text-xs text-white/35 mt-0.5">ARCHON will use these credentials to perform backups</p>
          </div>
        </div>

        {/* Host + Port */}
        <div className="grid grid-cols-3 gap-3">
          <div className="col-span-2">
            <Field label="Host" required hint="Hostname or IP of your MySQL server">
              <input
                type="text"
                value={form.host}
                onChange={e => set('host', e.target.value)}
                placeholder="localhost or 192.168.1.100"
                className={`input-base ${errors.host ? 'border-red-800/60' : ''}`}
              />
              {errors.host && <p className="text-xs text-red-400/80 mt-1">{errors.host}</p>}
            </Field>
          </div>
          <div>
            <Field label="Port" required>
              <input
                type="number"
                value={form.port}
                onChange={e => set('port', e.target.value)}
                placeholder="3306"
                className={`input-base ${errors.port ? 'border-red-800/60' : ''}`}
              />
              {errors.port && <p className="text-xs text-red-400/80 mt-1">{errors.port}</p>}
            </Field>
          </div>
        </div>

        {/* DB Name */}
        <Field label="Database Name" required hint="The specific database to back up">
          <input
            type="text"
            value={form.dbName}
            onChange={e => set('dbName', e.target.value)}
            placeholder="my_database"
            className={`input-base font-mono ${errors.dbName ? 'border-red-800/60' : ''}`}
          />
          {errors.dbName && <p className="text-xs text-red-400/80 mt-1">{errors.dbName}</p>}
        </Field>

        {/* Credentials */}
        <div className="grid grid-cols-2 gap-3">
          <Field label="Username" required>
            <input
              type="text"
              value={form.username}
              onChange={e => set('username', e.target.value)}
              placeholder="root"
              className={`input-base ${errors.username ? 'border-red-800/60' : ''}`}
              autoComplete="username"
            />
            {errors.username && <p className="text-xs text-red-400/80 mt-1">{errors.username}</p>}
          </Field>
          <Field label="Password" required>
            <div className="relative">
              <input
                type={showPw ? 'text' : 'password'}
                value={form.password}
                onChange={e => set('password', e.target.value)}
                placeholder="••••••••"
                className={`input-base pr-10 ${errors.password ? 'border-red-800/60' : ''}`}
                autoComplete="current-password"
              />
              <button
                type="button"
                onClick={() => setShowPw(s => !s)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60 transition-colors"
              >
                {showPw ? <EyeOff size={14} /> : <Eye size={14} />}
              </button>
            </div>
            {errors.password && <p className="text-xs text-red-400/80 mt-1">{errors.password}</p>}
          </Field>
        </div>

        {/* Test result */}
        {testResult && (
          <div className={`flex items-center gap-2.5 p-3 rounded-lg text-sm border ${
            testResult.success
              ? 'bg-emerald-950/20 border-emerald-900/40 text-emerald-400'
              : 'bg-red-950/20 border-red-900/40 text-red-400'
          }`}>
            {testResult.success
              ? <CheckCircle size={16} className="shrink-0" />
              : <XCircle size={16} className="shrink-0" />
            }
            <span className="text-xs">{testResult.message || (testResult.success ? 'Connected successfully' : 'Connection failed')}</span>
            {testResult.version && <span className="text-xs ml-auto font-mono">{testResult.version}</span>}
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3 pt-2 border-t border-white/8">
          <button onClick={handleTest} disabled={testing} className="btn-secondary flex-1">
            {testing
              ? <><span className="w-3.5 h-3.5 border-2 border-white/20 border-t-white/60 rounded-full animate-spin" /> Testing…</>
              : <><Plug size={14} /> Test Connection</>
            }
          </button>
          <button onClick={handleSave} disabled={saving} className="btn-primary flex-1">
            {saving
              ? <><span className="w-3.5 h-3.5 border-2 border-black/30 border-t-black rounded-full animate-spin" /> Saving…</>
              : 'Save Connection'
            }
          </button>
        </div>
      </div>

      {/* Info box */}
      <div className="card p-4 bg-white/3 border-white/10">
        <h4 className="text-xs font-bold text-white/70 uppercase tracking-widest mb-2">Supported Databases</h4>
        <ul className="text-xs text-white/40 space-y-1">
          <li>• MySQL 5.7, 8.0, 8.1+</li>
          <li>• Remote hosts including MySQL Workbench connections</li>
          <li>• Linux-hosted databases (Ubuntu, Debian, CentOS)</li>
        </ul>
      </div>
    </div>
  )
}
