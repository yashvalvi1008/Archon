import { Routes, Route, Navigate } from 'react-router-dom'
import { DashboardLayout } from '../components/layout/DashboardLayout.jsx'
import { SidebarProvider } from '../hooks/useSidebar.jsx'
import { ProtectedRoute } from '../components/ProtectedRoute.jsx'

// Auth pages
import LoginPage    from '../pages/auth/LoginPage.jsx'
import RegisterPage from '../pages/auth/RegisterPage.jsx'

// Admin pages
import AdminDashboard   from '../pages/admin/AdminDashboard.jsx'
import UserManagement   from '../pages/admin/UserManagement.jsx'
import BackupMonitoring from '../pages/admin/BackupMonitoring.jsx'
import SystemLogs       from '../pages/admin/SystemLogs.jsx'
import SystemSettings   from '../pages/admin/SystemSettings.jsx'

// User pages
import UserDashboard      from '../pages/user/UserDashboard.jsx'
import DatabaseConnection from '../pages/user/DatabaseConnection.jsx'
import BackupManagement   from '../pages/user/BackupManagement.jsx'
import RestorePage        from '../pages/user/RestorePage.jsx'
import BackupHistory      from '../pages/user/BackupHistory.jsx'

function AdminLayout() {
  return (
    <ProtectedRoute requiredRole="admin">
      <SidebarProvider>
        <DashboardLayout role="admin" />
      </SidebarProvider>
    </ProtectedRoute>
  )
}

function UserLayout() {
  return (
    <ProtectedRoute>
      <SidebarProvider>
        <DashboardLayout role="user" />
      </SidebarProvider>
    </ProtectedRoute>
  )
}

export function AppRoutes() {
  return (
    <Routes>
      {/* Public auth routes */}
      <Route path="/auth/login"    element={<LoginPage />} />
      <Route path="/auth/register" element={<RegisterPage />} />

      {/* Protected admin routes */}
      <Route path="/admin" element={<AdminLayout />}>
        <Route index        element={<AdminDashboard />} />
        <Route path="users"    element={<UserManagement />} />
        <Route path="backups"  element={<BackupMonitoring />} />
        <Route path="logs"     element={<SystemLogs />} />
        <Route path="settings" element={<SystemSettings />} />
      </Route>

      {/* Protected user routes */}
      <Route path="/user" element={<UserLayout />}>
        <Route index           element={<UserDashboard />} />
        <Route path="connection" element={<DatabaseConnection />} />
        <Route path="backups"    element={<BackupManagement />} />
        <Route path="restore"    element={<RestorePage />} />
        <Route path="history"    element={<BackupHistory />} />
      </Route>

      {/* Default */}
      <Route path="/"  element={<Navigate to="/auth/login" replace />} />
      <Route path="*"  element={<Navigate to="/auth/login" replace />} />
    </Routes>
  )
}
