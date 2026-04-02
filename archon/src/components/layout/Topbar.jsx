import { useState, useRef, useEffect } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { Search, Bell, ChevronRight, Command, X, AlertCircle, CheckCircle, Info } from 'lucide-react'
import { useSidebar } from '../../hooks/useSidebar.jsx'
import { useAuth } from '../../hooks/useAuth.jsx'

// Breadcrumb map
const CRUMB_MAP = {
  '/admin':           'Admin Dashboard',
  '/admin/users':     'User Management',
  '/admin/backups':   'Backup Monitoring',
  '/admin/logs':      'System Logs',
  '/admin/settings':  'System Settings',
  '/user':            'User Dashboard',
  '/user/connection': 'Database Connection',
  '/user/backups':    'Backup Management',
  '/user/restore':    'Restore',
  '/user/history':    'Backup History',
}

const PAGE_ROLES = {
  '/admin': 'admin', '/admin/users': 'admin', '/admin/backups': 'admin',
  '/admin/logs': 'admin', '/admin/settings': 'admin',
}

function buildBreadcrumbs(pathname) {
  const parts = pathname.split('/').filter(Boolean)
  const crumbs = []
  let path = ''
  for (const part of parts) {
    path += '/' + part
    const label = CRUMB_MAP[path]
    if (label) crumbs.push({ label, path })
  }
  return crumbs
}

export function Topbar({ role = 'admin' }) {
  const { collapsed } = useSidebar()
  const { user } = useAuth()
  const location = useLocation()
  const [search, setSearch] = useState('')
  const [searchFocused, setSearchFocused] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const [dismissed, setDismissed] = useState([])
  const searchRef = useRef(null)
  const notifRef = useRef(null)

  const crumbs = buildBreadcrumbs(location.pathname)
  const pageTitle = crumbs[crumbs.length - 1]?.label || 'ARCHON'
  const sidebarWidth = collapsed ? 68 : 240

  // Sample notifications — in production these would come from the API
  const NOTIFS = [
    { id: 1, type: 'error',   title: 'Backup Failed',          body: 'cloudco_main incremental backup timed out.',     time: '6m ago' },
    { id: 2, type: 'warning', title: 'Storage at 78%',         body: 'Consider increasing the storage limit soon.',    time: '1h ago' },
    { id: 3, type: 'success', title: 'Full Backup Complete',   body: 'acme_prod backed up successfully (2.4 GB).',     time: '2h ago' },
    { id: 4, type: 'info',    title: 'Scheduler Running',      body: 'Cron engine executed scheduled_backup_all.',     time: '8h ago' },
  ]
  const visible = NOTIFS.filter(n => !dismissed.includes(n.id))
  const unread = visible.length

  // Close notif panel when clicking outside
  useEffect(() => {
    const handler = (e) => {
      if (notifRef.current && !notifRef.current.contains(e.target)) setNotifOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  // Cmd/Ctrl+K to focus search
  useEffect(() => {
    const handler = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        searchRef.current?.focus()
      }
    }
    document.addEventListener('keydown', handler)
    return () => document.removeEventListener('keydown', handler)
  }, [])

  return (
    <header
      className="fixed top-0 right-0 h-[60px] flex items-center px-5 gap-4 z-20 transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)]"
      style={{
        left: sidebarWidth,
        background: '#0a0a0a',
        borderBottom: '1px solid rgba(255,255,255,0.07)',
      }}
    >
      {/* Breadcrumb + Title */}
      <div className="flex-1 min-w-0">
        {crumbs.length > 1 && (
          <nav className="flex items-center gap-1 text-[10px] text-white/20 mb-0.5 tracking-wide">
            {crumbs.map((c, i) => (
              <span key={c.path} className="flex items-center gap-1">
                {i > 0 && <ChevronRight size={9} strokeWidth={2} />}
                <span className={i === crumbs.length - 1 ? 'text-white/35' : ''}>{c.label}</span>
              </span>
            ))}
          </nav>
        )}
        <h1 className="text-sm font-display font-bold text-white leading-tight truncate tracking-wide">
          {pageTitle}
        </h1>
      </div>

      {/* Search */}
      <div className="relative hidden md:flex items-center">
        <Search size={13} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/25 pointer-events-none z-10" />
        <input
          ref={searchRef}
          type="text"
          value={search}
          onChange={e => setSearch(e.target.value)}
          onFocus={() => setSearchFocused(true)}
          onBlur={() => setSearchFocused(false)}
          placeholder="Search…"
          className="pl-8 pr-20 py-2 text-xs rounded-xl text-white placeholder-white/20 outline-none transition-all duration-200"
          style={{
            background: searchFocused ? 'rgba(255,255,255,0.07)' : 'rgba(255,255,255,0.04)',
            border: `1px solid ${searchFocused ? 'rgba(255,255,255,0.2)' : 'rgba(255,255,255,0.08)'}`,
            width: searchFocused ? '220px' : '160px',
            boxShadow: searchFocused ? '0 0 0 3px rgba(255,255,255,0.03)' : 'none',
          }}
        />
        {search ? (
          <button
            onClick={() => setSearch('')}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60 transition-colors"
          >
            <X size={12} />
          </button>
        ) : (
          <span className="absolute right-3 top-1/2 -translate-y-1/2 flex items-center gap-0.5 text-[10px] text-white/20 font-mono pointer-events-none">
            <Command size={9} /><span>K</span>
          </span>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center gap-0.5">
        {/* Notifications */}
        <div ref={notifRef} className="relative">
          <button
            onClick={() => setNotifOpen(o => !o)}
            className="relative p-2 rounded-xl text-white/30 hover:bg-white/5 hover:text-white/60 transition-colors"
            title="Notifications"
            aria-label="Toggle notifications"
          >
            <Bell size={15} strokeWidth={1.8} />
            {unread > 0 && (
              <span className="absolute top-1 right-1 min-w-[16px] h-4 bg-white text-black text-[9px] font-black rounded-full flex items-center justify-center px-0.5 leading-none">
                {unread}
              </span>
            )}
          </button>

          {/* Notification panel */}
          {notifOpen && (
            <div className="absolute right-0 top-full mt-2 w-80 rounded-2xl border border-white/10 overflow-hidden z-50 shadow-[0_20px_60px_rgba(0,0,0,0.8)]"
              style={{ background: '#0e0e0e' }}>
              <div className="flex items-center justify-between px-4 py-3 border-b border-white/8">
                <p className="text-xs font-bold text-white tracking-wide">Notifications</p>
                {visible.length > 0 && (
                  <button onClick={() => setDismissed(NOTIFS.map(n => n.id))} className="text-[10px] text-white/30 hover:text-white/60 transition-colors">
                    Clear all
                  </button>
                )}
              </div>

              <div className="max-h-72 overflow-y-auto divide-y divide-white/5">
                {visible.length === 0 ? (
                  <div className="py-8 text-center text-white/25 text-xs">No new notifications</div>
                ) : visible.map(n => {
                  const Icon = { error: AlertCircle, warning: AlertCircle, success: CheckCircle, info: Info }[n.type]
                  const color = { error: 'text-red-400', warning: 'text-amber-400', success: 'text-emerald-400', info: 'text-white/40' }[n.type]
                  return (
                    <div key={n.id} className="flex items-start gap-3 px-4 py-3 hover:bg-white/3 transition-colors group">
                      <Icon size={14} className={`${color} shrink-0 mt-0.5`} />
                      <div className="flex-1 min-w-0">
                        <p className="text-xs font-semibold text-white/80 leading-snug">{n.title}</p>
                        <p className="text-[11px] text-white/35 mt-0.5 leading-snug">{n.body}</p>
                        <p className="text-[10px] text-white/20 mt-1 font-mono">{n.time}</p>
                      </div>
                      <button
                        onClick={() => setDismissed(d => [...d, n.id])}
                        className="opacity-0 group-hover:opacity-100 p-0.5 text-white/20 hover:text-white/60 transition-all rounded"
                        title="Dismiss"
                      >
                        <X size={11} />
                      </button>
                    </div>
                  )
                })}
              </div>
            </div>
          )}
        </div>

        {/* Divider */}
        <div className="w-px h-5 bg-white/8 mx-2" />

        {/* Profile chip */}
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-lg bg-white flex items-center justify-center text-black text-xs font-black shadow-md shadow-white/10">
            {(user?.name?.[0] || (role === 'admin' ? 'A' : 'U')).toUpperCase()}
          </div>
          <div className="hidden sm:block text-left">
            <p className="text-xs font-semibold text-white leading-none">
              {user?.name || (role === 'admin' ? 'Admin' : 'User')}
            </p>
            <p className="text-[10px] text-white/30 mt-0.5 capitalize tracking-wide">{user?.role || role}</p>
          </div>
        </div>
      </div>
    </header>
  )
}
