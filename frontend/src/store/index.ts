import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { User, Organization, Workspace } from '@/types'

interface AuthState {
  user: User | null
  token: string | null
  setAuth: (user: User, token: string) => void
  clearAuth: () => void
}

interface AppState {
  currentOrg: Organization | null
  currentWorkspace: Workspace | null
  darkMode: boolean
  setCurrentOrg: (org: Organization | null) => void
  setCurrentWorkspace: (ws: Workspace | null) => void
  toggleDarkMode: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      setAuth: (user, token) => {
        localStorage.setItem('access_token', token)
        set({ user, token })
      },
      clearAuth: () => {
        localStorage.removeItem('access_token')
        set({ user: null, token: null })
      },
    }),
    { name: 'auth-storage', partialize: (s) => ({ user: s.user, token: s.token }) }
  )
)

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      currentOrg: null,
      currentWorkspace: null,
      darkMode: false,
      setCurrentOrg: (org) => set({ currentOrg: org }),
      setCurrentWorkspace: (ws) => set({ currentWorkspace: ws }),
      toggleDarkMode: () =>
        set((s) => {
          const next = !s.darkMode
          document.documentElement.classList.toggle('dark', next)
          return { darkMode: next }
        }),
    }),
    { name: 'app-storage' }
  )
)
