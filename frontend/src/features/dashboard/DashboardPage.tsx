import { useQuery } from '@tanstack/react-query'
import { dashboardApi } from '@/api/client'
import { LoadingPage } from '@/components/ui/loading'

export function DashboardPage() {
  const { data: overview, isLoading, isError, error } = useQuery({
    queryKey: ['dashboard-overview'],
    queryFn: () => dashboardApi.overview().then((r) => r.data),
    retry: 1,
  })

  const { data: activity } = useQuery({
    queryKey: ['dashboard-activity'],
    queryFn: () => dashboardApi.activity().then((r) => r.data),
    retry: 1,
  })

  if (isLoading) return <LoadingPage />

  if (isError) {
    return (
      <div className="animate-rise space-y-4">
        <h1 className="font-display text-4xl font-extrabold tracking-tight">Dashboard</h1>
        <p className="text-destructive">
          Could not load dashboard. {(error as Error)?.message || 'Check that the backend is running.'}
        </p>
        <button
          className="text-sm font-semibold underline"
          onClick={() => {
            localStorage.removeItem('access_token')
            localStorage.removeItem('auth-storage')
            window.location.href = '/login'
          }}
        >
          Sign in again
        </button>
      </div>
    )
  }

  const stats = [
    { label: 'Projects', value: overview?.projects.total ?? 0, hint: 'total' },
    { label: 'Active', value: overview?.projects.active ?? 0, hint: 'running' },
    { label: 'Done', value: overview?.tasks.completed ?? 0, hint: 'tasks' },
    { label: 'In flight', value: overview?.tasks.in_progress ?? 0, hint: 'tasks' },
    { label: 'AI calls', value: overview?.ai_usage.total_requests ?? 0, hint: 'requests' },
  ]

  const rate = overview?.tasks.completion_rate ?? 0

  return (
    <div className="mx-auto max-w-6xl space-y-10">
      <header className="animate-rise">
        <p className="mb-2 font-mono text-[11px] uppercase tracking-[0.25em] text-muted-foreground">
          Overview
        </p>
        <h1 className="font-display text-4xl font-extrabold tracking-tight md:text-5xl">
          Today’s forge
        </h1>
        <p className="mt-2 max-w-xl text-muted-foreground">
          A quick read on projects, tasks, and AI usage — without a wall of identical cards.
        </p>
      </header>

      <section className="animate-rise stagger-1 grid gap-px overflow-hidden border border-border bg-border sm:grid-cols-2 lg:grid-cols-5">
        {stats.map(({ label, value, hint }) => (
          <div key={label} className="bg-card p-5">
            <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">
              {label}
            </p>
            <p className="stat-number mt-3 text-4xl">{value}</p>
            <p className="mt-1 text-xs text-muted-foreground">{hint}</p>
          </div>
        ))}
      </section>

      <section className="animate-rise stagger-2 grid gap-8 lg:grid-cols-[1.2fr_1fr]">
        <div className="panel rounded-sm p-6">
          <div className="mb-6 flex items-end justify-between gap-4">
            <div>
              <h2 className="font-display text-2xl font-bold">Completion</h2>
              <p className="text-sm text-muted-foreground">Task progress across your workspace</p>
            </div>
            <span className="stat-number text-3xl text-primary">{rate}%</span>
          </div>
          <div className="h-3 overflow-hidden bg-secondary">
            <div
              className="animate-bar h-full bg-accent"
              style={{ width: `${rate}%` }}
            />
          </div>
          <div className="mt-6 grid grid-cols-3 gap-4 border-t border-border pt-5 font-mono text-xs uppercase tracking-wider">
            <div>
              <p className="text-muted-foreground">Total</p>
              <p className="mt-1 text-lg font-semibold normal-case tracking-normal text-foreground">
                {overview?.tasks.total ?? 0}
              </p>
            </div>
            <div>
              <p className="text-muted-foreground">Overdue</p>
              <p className="mt-1 text-lg font-semibold normal-case tracking-normal text-destructive">
                {overview?.tasks.overdue ?? 0}
              </p>
            </div>
            <div>
              <p className="text-muted-foreground">Done</p>
              <p className="mt-1 text-lg font-semibold normal-case tracking-normal text-primary">
                {overview?.tasks.completed ?? 0}
              </p>
            </div>
          </div>
        </div>

        <div className="panel rounded-sm p-6">
          <h2 className="font-display text-2xl font-bold">Pulse</h2>
          <p className="mb-5 text-sm text-muted-foreground">Recent activity</p>
          <div className="space-y-4">
            {(activity?.data ?? []).slice(0, 8).map((item: {
              id: string
              description: string
              user: { full_name: string }
              created_at: string
            }, i: number) => (
              <div
                key={item.id}
                className="flex gap-3 border-b border-border/70 pb-3 last:border-0 last:pb-0"
                style={{ animationDelay: `${0.05 * i}s` }}
              >
                <span className="mt-1.5 h-2 w-2 shrink-0 bg-accent" />
                <div>
                  <p className="text-sm leading-snug">{item.description}</p>
                  <p className="mt-1 font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
                    {item.user.full_name} · {new Date(item.created_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
            ))}
            {!(activity?.data?.length) && (
              <p className="text-sm text-muted-foreground">No recent activity yet.</p>
            )}
          </div>
        </div>
      </section>
    </div>
  )
}
