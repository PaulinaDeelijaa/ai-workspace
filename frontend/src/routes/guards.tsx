import { Navigate, Outlet } from 'react-router-dom'
import { useAuthStore } from '@/store'

export function ProtectedRoute() {
  const { token } = useAuthStore()
  if (!token) return <Navigate to="/login" replace />
  return <Outlet />
}

export function PublicRoute() {
  const { token } = useAuthStore()
  if (token) return <Navigate to="/dashboard" replace />
  return <Outlet />
}
