import { NavLink, useNavigate } from 'react-router-dom'
import clsx from 'clsx'
import {
  LayoutDashboard, Users, HardDrive, ScrollText,
  Settings, Database, Layers, RotateCcw, History,
  ChevronLeft, Zap, PanelLeftClose, PanelLeft, LogOut
} from 'lucide-react'
import { useSidebar } from '../../hooks/useSidebar.jsx'
import { useAuth } from '../../hooks/useAuth.jsx'

// ─── Nav config ───────────────────────────────────────────────────────────────
const ADMIN_NAV = [
  { label: 'Dashboard',         path: '/admin',          icon: LayoutDashboard, end: true },
  { label: 'User Management',   path: '/admin/users',    icon: Users },
  { label: 'Backup Monitoring', path: '/admin/backups',  icon: HardDrive },
  { label: 'System Logs',       path: '/admin/logs',     icon: ScrollText },
  { label: 'System Settings',   path: '/admin/settings', icon: Settings },
]

const USER_NAV = [
  { label: 'Dashboard',           path: '/user',            icon: LayoutDashboard, end: true },
  { label: 'Database Connection', path: '/user/connection', icon: Database },
  { label: 'Backup Management',   path: '/user/backups',    icon: Layers },
  { label: 'Restore',             path: '/user/restore',    icon: RotateCcw },
  { label: 'Backup History',      path: '/user/history',    icon: History },
]

// ─── Single nav item ──────────────────────────────────────────────────────────
function NavItem({ item, collapsed }) {
  return (
    <NavLink
      to={item.path}
      end={item.end}
      className={({ isActive }) =>
        clsx(
          'group relative flex items-center gap-3 rounded-xl text-sm font-medium transition-all duration-150 select-none',
          collapsed ? 'px-0 py-2.5 justify-center w-10 h-10 mx-auto' : 'px-3 py-2.5',
          isActive
            ? 'bg-white text-black shadow-lg shadow-white/10'
            : 'text-white/40 hover:bg-white/6 hover:text-white/80'
        )
      }
    >
      {({ isActive }) => (
        <>
          <item.icon
            size={16}
            strokeWidth={isActive ? 2.5 : 1.8}
            className={clsx('shrink-0 transition-colors', isActive ? 'text-black' : 'text-white/40 group-hover:text-white/70')}
          />

          {!collapsed && (
            <span className="truncate">{item.label}</span>
          )}

          {/* Tooltip when collapsed */}
          {collapsed && (
            <span className="absolute left-full ml-3 px-3 py-1.5 text-xs font-semibold bg-white text-black rounded-lg whitespace-nowrap opacity-0 group-hover:opacity-100 pointer-events-none transition-all duration-150 z-50 shadow-xl translate-x-1 group-hover:translate-x-0">
              {item.label}
            </span>
          )}
        </>
      )}
    </NavLink>
  )
}

// ─── Section label ────────────────────────────────────────────────────────────
function SectionLabel({ children, collapsed }) {
  if (collapsed) return <div className="my-3 mx-3 border-t border-white/8" />
  return (
    <p className="px-3 mb-2 mt-4 text-[9px] font-bold uppercase tracking-[0.22em] text-white/20">
      {children}
    </p>
  )
}

// ─── Main Sidebar ─────────────────────────────────────────────────────────────
export function Sidebar({ role = 'admin' }) {
  const { collapsed, toggle } = useSidebar()
  const { user, logout } = useAuth()
  const nav = role === 'admin' ? ADMIN_NAV : USER_NAV

  return (
    <aside
      className={clsx(
        'fixed top-0 left-0 h-full flex flex-col z-30 transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)]',
        'border-r border-white/7',
        collapsed ? 'w-[68px]' : 'w-[240px]'
      )}
      style={{ background: '#0a0a0a' }}
    >
      {/* ── Logo ──────────────────────────────────────────────── */}
      <div className={clsx(
        'flex items-center h-[60px] shrink-0 border-b border-white/7',
        collapsed ? 'justify-center px-0' : 'px-4 gap-3'
      )}>
        <div className="w-8 h-8 rounded-xl bg-white flex items-center justify-center shrink-0 shadow-lg shadow-white/10">
          <Zap size={14} className="text-black" strokeWidth={3} />
        </div>
        {!collapsed && (
          <div className="min-w-0 overflow-hidden">
            <p className="font-display font-black text-white text-sm tracking-[0.2em] uppercase leading-tight">ARCHON</p>
            <p className="text-[9px] text-white/25 font-semibold uppercase tracking-widest mt-0.5">
              {role === 'admin' ? 'Admin Panel' : 'User Portal'}
            </p>
          </div>
        )}
      </div>

      {/* ── Navigation ────────────────────────────────────────── */}
      <nav className={clsx(
        'flex-1 overflow-y-auto overflow-x-hidden py-3',
        collapsed ? 'px-[10px] space-y-1.5' : 'px-2.5 space-y-0.5'
      )}>
        {!collapsed && (
          <SectionLabel collapsed={collapsed}>
            {role === 'admin' ? 'Control Center' : 'Workspace'}
          </SectionLabel>
        )}
        {collapsed && <div className="h-2" />}

        {nav.map(item => (
          <NavItem key={item.path} item={item} collapsed={collapsed} />
        ))}
      </nav>

      {/* ── User + Collapse ─────────────────────────────────────── */}
      <div className="border-t border-white/7 p-2.5 space-y-1">
        {/* User row */}
        {!collapsed && (
          <div className="flex items-center gap-2.5 px-2.5 py-2 rounded-xl">
            <div className="w-7 h-7 rounded-lg bg-white flex items-center justify-center text-black text-xs font-black shrink-0">
              {(user?.name?.[0] || (role === 'admin' ? 'A' : 'U')).toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-semibold text-white/80 truncate leading-tight">{user?.name || 'Demo User'}</p>
              <p className="text-[10px] text-white/30 capitalize">{user?.role || role}</p>
            </div>
            <button
              onClick={logout}
              className="p-1.5 rounded-lg text-white/25 hover:text-white/60 hover:bg-white/5 transition-colors"
              title="Sign out"
            >
              <LogOut size={13} />
            </button>
          </div>
        )}

        {/* Collapse button */}
        <button
          onClick={toggle}
          className={clsx(
            'w-full flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-medium text-white/25 hover:bg-white/5 hover:text-white/50 transition-all duration-150',
            collapsed && 'justify-center'
          )}
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed
            ? <PanelLeft size={15} />
            : <><PanelLeftClose size={15} /><span>Collapse</span></>
          }
        </button>
      </div>
    </aside>
  )
}
