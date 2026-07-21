import { Outlet, Link, useNavigate, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, FolderKanban, Bot, FileText,
  LogOut, Moon, Sun, Menu, X, Shield,
} from 'lucide-react'
import { useState } from 'react'
import { useAuthStore, useAppStore } from '@/store'
import { authApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { cn } from '@/utils/cn'

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/projects', icon: FolderKanban, label: 'Projects' },
  { to: '/ai/chat', icon: Bot, label: 'AI Chat' },
  { to: '/ai/documents', icon: FileText, label: 'Documents' },
]

export function AppLayout() {
  const { user, clearAuth } = useAuthStore()
  const { darkMode, toggleDarkMode } = useAppStore()
  const navigate = useNavigate()
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const handleLogout = async () => {
    try { await authApi.logout() } catch { /* ignore */ }
    clearAuth()
    navigate('/login')
  }

  const isActive = (to: string) =>
    location.pathname === to || location.pathname.startsWith(`${to}/`)

  return (
    <div className="flex h-screen overflow-hidden app-surface">
      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-50 flex w-[17.5rem] flex-col bg-ink text-primary-foreground transition-transform duration-300 lg:static lg:translate-x-0',
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        )}
      >
        <div className="flex items-start justify-between border-b border-white/10 px-5 py-6">
          <Link to="/dashboard" className="group block" onClick={() => setSidebarOpen(false)}>
            <div className="mb-2 h-1.5 w-10 bg-accent transition-all duration-300 group-hover:w-14" />
            <span className="brand-mark block text-[1.65rem] text-white">
              AI<br />Workspace
            </span>
          </Link>
          <button className="lg:hidden text-white/70 hover:text-white" onClick={() => setSidebarOpen(false)}>
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 p-3 animate-fade">
          {navItems.map(({ to, icon: Icon, label }) => (
            <Link
              key={to}
              to={to}
              data-active={isActive(to)}
              onClick={() => setSidebarOpen(false)}
              className="nav-link"
            >
              <Icon className="h-4 w-4 shrink-0" />
              {label}
            </Link>
          ))}
          {user?.is_superuser && (
            <Link
              to="/admin"
              data-active={isActive('/admin')}
              onClick={() => setSidebarOpen(false)}
              className="nav-link"
            >
              <Shield className="h-4 w-4 shrink-0" />
              Admin
            </Link>
          )}
        </nav>

        <div className="border-t border-white/10 p-4">
          <p className="mb-1 font-mono text-[10px] uppercase tracking-[0.2em] text-white/40">Signed in</p>
          <p className="mb-3 truncate text-sm font-medium text-white">{user?.full_name}</p>
          <div className="flex gap-2">
            <Button
              variant="ghost"
              size="icon"
              className="text-white/70 hover:bg-white/10 hover:text-white"
              onClick={toggleDarkMode}
            >
              {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>
            <Button
              variant="ghost"
              size="icon"
              className="text-white/70 hover:bg-white/10 hover:text-white"
              onClick={handleLogout}
            >
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </aside>

      <div className="flex flex-1 flex-col overflow-hidden">
        <header className="flex h-14 items-center gap-3 border-b border-border/80 px-4 lg:hidden">
          <button onClick={() => setSidebarOpen(true)} aria-label="Open menu">
            <Menu className="h-5 w-5" />
          </button>
          <span className="brand-mark text-lg">AI Workspace</span>
        </header>
        <main className="flex-1 overflow-auto p-5 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
