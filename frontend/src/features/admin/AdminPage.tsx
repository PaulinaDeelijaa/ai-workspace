import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { adminApi } from '@/api/client'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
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
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Admin Panel</h1>
        <p className="text-muted-foreground">System management and monitoring</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader><CardTitle className="text-sm">Total Users</CardTitle></CardHeader>
          <CardContent><div className="text-2xl font-bold">{users?.meta.total ?? 0}</div></CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle className="text-sm">Organizations</CardTitle></CardHeader>
          <CardContent><div className="text-2xl font-bold">{orgs?.meta.total ?? 0}</div></CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle className="text-sm">AI Token Usage</CardTitle></CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{aiUsage?.total_tokens?.toLocaleString() ?? 0}</div>
            <p className="text-xs text-muted-foreground">Est. cost: ${aiUsage?.total_cost ?? 0}</p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle>Users</CardTitle></CardHeader>
        <CardContent>
          <div className="space-y-2">
            {(users?.data ?? []).map((user: User) => (
              <div key={user.id} className="flex items-center justify-between rounded-md border p-3">
                <div>
                  <p className="font-medium">{user.full_name}</p>
                  <p className="text-sm text-muted-foreground">{user.email}</p>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`rounded-full px-2 py-0.5 text-xs ${user.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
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
        </CardContent>
      </Card>
    </div>
  )
}
