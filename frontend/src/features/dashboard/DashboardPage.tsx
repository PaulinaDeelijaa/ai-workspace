import { useQuery } from '@tanstack/react-query'
import { BarChart3, CheckCircle2, Clock, Bot, FolderKanban } from 'lucide-react'
import { dashboardApi } from '@/api/client'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { LoadingPage } from '@/components/ui/loading'

export function DashboardPage() {
  const { data: overview, isLoading } = useQuery({
    queryKey: ['dashboard-overview'],
    queryFn: () => dashboardApi.overview().then((r) => r.data),
  })

  const { data: activity } = useQuery({
    queryKey: ['dashboard-activity'],
    queryFn: () => dashboardApi.activity().then((r) => r.data),
  })

  if (isLoading) return <LoadingPage />

  const stats = [
    { label: 'Total Projects', value: overview?.projects.total ?? 0, icon: FolderKanban, color: 'text-blue-500' },
    { label: 'Active Projects', value: overview?.projects.active ?? 0, icon: BarChart3, color: 'text-green-500' },
    { label: 'Tasks Completed', value: overview?.tasks.completed ?? 0, icon: CheckCircle2, color: 'text-emerald-500' },
    { label: 'In Progress', value: overview?.tasks.in_progress ?? 0, icon: Clock, color: 'text-amber-500' },
    { label: 'AI Requests', value: overview?.ai_usage.total_requests ?? 0, icon: Bot, color: 'text-purple-500' },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">Overview of your workspace activity</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
        {stats.map(({ label, value, icon: Icon, color }) => (
          <Card key={label}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">{label}</CardTitle>
              <Icon className={`h-4 w-4 ${color}`} />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Task Completion</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Completion Rate</span>
                <span className="font-medium">{overview?.tasks.completion_rate ?? 0}%</span>
              </div>
              <div className="h-2 rounded-full bg-secondary">
                <div
                  className="h-2 rounded-full bg-primary transition-all"
                  style={{ width: `${overview?.tasks.completion_rate ?? 0}%` }}
                />
              </div>
              <div className="grid grid-cols-3 gap-4 pt-4 text-center text-sm">
                <div>
                  <div className="text-2xl font-bold">{overview?.tasks.total ?? 0}</div>
                  <div className="text-muted-foreground">Total</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-amber-500">{overview?.tasks.overdue ?? 0}</div>
                  <div className="text-muted-foreground">Overdue</div>
                </div>
                <div>
                  <div className="text-2xl font-bold text-green-500">{overview?.tasks.completed ?? 0}</div>
                  <div className="text-muted-foreground">Done</div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {(activity?.data ?? []).slice(0, 8).map((item: { id: string; description: string; user: { full_name: string }; created_at: string }) => (
                <div key={item.id} className="flex items-start gap-3 text-sm">
                  <div className="mt-1 h-2 w-2 rounded-full bg-primary" />
                  <div>
                    <p>{item.description}</p>
                    <p className="text-xs text-muted-foreground">
                      {item.user.full_name} · {new Date(item.created_at).toLocaleDateString()}
                    </p>
                  </div>
                </div>
              ))}
              {!(activity?.data?.length) && (
                <p className="text-sm text-muted-foreground">No recent activity</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
