import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar.jsx'
import { Topbar } from './Topbar.jsx'
import { useSidebar } from '../../hooks/useSidebar.jsx'
import { Toaster } from 'react-hot-toast'

export function DashboardLayout({ role = 'admin' }) {
  const { collapsed } = useSidebar()
  const sidebarWidth = collapsed ? 68 : 240

  return (
    <div className="min-h-screen bg-black">
      <Sidebar role={role} />
      <Topbar role={role} />

      {/* Main content */}
      <main
        className="transition-all duration-300 pt-[60px]"
        style={{ marginLeft: sidebarWidth }}
      >
        {/* Subtle grid texture matching auth pages */}
        <div
          className="fixed inset-0 pointer-events-none opacity-[0.025] z-0"
          style={{
            marginLeft: sidebarWidth,
            marginTop: 60,
            backgroundImage: 'linear-gradient(rgba(255,255,255,1) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,1) 1px,transparent 1px)',
            backgroundSize: '60px 60px',
          }}
        />
        <div className="relative z-10 p-6 page-enter">
          <Outlet />
        </div>
      </main>

      {/* Toast */}
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#111',
            color: '#fff',
            border: '1px solid rgba(255,255,255,0.1)',
            borderRadius: '12px',
            fontSize: '13px',
            fontWeight: '500',
            boxShadow: '0 8px 32px rgba(0,0,0,0.6)',
            padding: '12px 16px',
          },
          success: { iconTheme: { primary: '#34d399', secondary: '#111' } },
          error:   { iconTheme: { primary: '#f87171', secondary: '#111' } },
        }}
      />
    </div>
  )
}
