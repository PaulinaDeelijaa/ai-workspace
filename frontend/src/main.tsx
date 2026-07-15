import { StrictMode, useEffect } from 'react'
import { createRoot } from 'react-dom/client'
import { AppRoutes } from '@/routes'
import { useAppStore } from '@/store'
import './index.css'

function App() {
  const darkMode = useAppStore((s) => s.darkMode)
  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode)
  }, [darkMode])
  return <AppRoutes />
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>
)
