import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth.jsx'

// Redirects to /auth/login if not authenticated.
// Optionally enforces a required role (e.g. 'admin').
export function ProtectedRoute({ children, requiredRole }) {
  const { isAuthenticated, user } = useAuth()
  const location = useLocation()

  if (!isAuthenticated) {
    return <Navigate to="/auth/login" state={{ from: location }} replace />
  }

  if (requiredRole && user?.role !== requiredRole) {
    // Wrong role → send to the correct portal
    const redirect = user?.role === 'admin' ? '/admin' : '/user'
    return <Navigate to={redirect} replace />
  }

  return children
}
