import { type ReactNode } from 'react'
import { Link } from 'react-router-dom'

export function AuthShell({
  children,
  eyebrow,
  title,
  subtitle,
}: {
  children: ReactNode
  eyebrow: string
  title: string
  subtitle: string
}) {
  return (
    <div className="auth-surface grid min-h-screen lg:grid-cols-2">
      <section className="relative flex flex-col justify-between p-8 text-white md:p-12 lg:p-16">
        <Link to="/login" className="animate-rise">
          <div className="mb-3 h-1.5 w-12 bg-accent" />
          <span className="brand-mark text-4xl md:text-5xl">
            AI<br />Workspace
          </span>
        </Link>

        <div className="my-16 max-w-md animate-rise stagger-2 lg:my-0">
          <p className="mb-4 font-mono text-xs uppercase tracking-[0.25em] text-accent">
            {eyebrow}
          </p>
          <h1 className="font-display text-4xl font-extrabold tracking-tight md:text-5xl">
            {title}
          </h1>
          <p className="mt-4 text-base text-white/65 md:text-lg">{subtitle}</p>
        </div>

        <p className="hidden font-mono text-[11px] uppercase tracking-[0.2em] text-white/35 lg:block">
          Projects · Boards · AI
        </p>
      </section>

      <section className="flex items-center justify-center bg-background p-6 md:p-10">
        <div className="w-full max-w-md animate-rise stagger-3 panel rounded-sm p-6 md:p-8">
          {children}
        </div>
      </section>
    </div>
  )
}
