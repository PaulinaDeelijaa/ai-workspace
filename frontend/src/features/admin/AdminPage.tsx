import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { adminApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { LoadingPage } from '@/components/ui/loading'
import type { User } from '@/types'

export function AdminPage() {
  const queryClient = useQueryClient()

  const { data: users, isLoading } = useQuery({
    queryKey: ['admin-users'],
    queryFn: () => adminApi.users().then((r) => r.data),
  })

  const { data: aiUsage } = useQuery({
    queryKey: ['admin-ai-usage'],
    queryFn: () => adminApi.aiUsage().then((r) => r.data),
  })

  const { data: orgs } = useQuery({
    queryKey: ['admin-orgs'],
    queryFn: () => adminApi.organizations().then((r) => r.data),
  })

  const updateUser = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Record<string, boolean> }) =>
      adminApi.updateUser(id, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['admin-users'] }),
  })

  if (isLoading) return <LoadingPage />

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      <header className="animate-rise">
        <p className="mb-2 font-mono text-[11px] uppercase tracking-[0.25em] text-muted-foreground">
          System
        </p>
        <h1 className="font-display text-4xl font-extrabold tracking-tight">Admin</h1>
        <p className="mt-2 text-muted-foreground">Users, orgs, and AI usage</p>
      </header>

      <section className="animate-rise stagger-1 grid gap-px overflow-hidden border border-border bg-border sm:grid-cols-3">
        <div className="bg-card p-5">
          <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">Users</p>
          <p className="stat-number mt-3 text-4xl">{users?.meta.total ?? 0}</p>
        </div>
        <div className="bg-card p-5">
          <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">Orgs</p>
          <p className="stat-number mt-3 text-4xl">{orgs?.meta.total ?? 0}</p>
        </div>
        <div className="bg-card p-5">
          <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">AI tokens</p>
          <p className="stat-number mt-3 text-4xl">{aiUsage?.total_tokens?.toLocaleString() ?? 0}</p>
          <p className="mt-1 text-xs text-muted-foreground">Est. ${aiUsage?.total_cost ?? 0}</p>
        </div>
      </section>

      <section className="animate-rise stagger-2 border border-border bg-card">
        <div className="border-b border-border px-5 py-4">
          <h2 className="font-display text-xl font-bold">Users</h2>
        </div>
        <div className="divide-y divide-border">
          {(users?.data ?? []).map((user: User) => (
            <div key={user.id} className="flex flex-wrap items-center justify-between gap-3 px-5 py-4">
              <div>
                <p className="font-medium">{user.full_name}</p>
                <p className="font-mono text-xs text-muted-foreground">{user.email}</p>
              </div>
              <div className="flex items-center gap-2">
                <span className={`font-mono text-[10px] uppercase tracking-wider ${user.is_active ? 'text-primary' : 'text-destructive'}`}>
                  {user.is_active ? 'Active' : 'Suspended'}
                </span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => updateUser.mutate({ id: user.id, data: { is_active: !user.is_active } })}
                >
                  {user.is_active ? 'Suspend' : 'Activate'}
                </Button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
