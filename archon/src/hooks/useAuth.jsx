import { createContext, useContext, useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { authApi } from '../services/api.js'
import { setSession, clearSession, getUser, getToken } from '../services/authStore.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getUser())
  const navigate = useNavigate()

  const login = useCallback(async (email, password) => {
    const data = await authApi.login(email, password)
    setSession(data)
    setUser(data.user)
    return data.user
  }, [])

  const register = useCallback(async (name, email, password, role) => {
    const data = await authApi.register(name, email, password, role)
    setSession(data)
    setUser(data.user)
    return data.user
  }, [])

  const logout = useCallback(() => {
    clearSession()
    setUser(null)
    navigate('/auth/login', { replace: true })
  }, [navigate])

  const isAuthenticated = !!getToken()

  return (
    <AuthContext.Provider value={{ user, login, register, logout, isAuthenticated }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
