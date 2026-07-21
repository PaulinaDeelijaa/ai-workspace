import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, LayoutGrid } from 'lucide-react'
import { projectApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { LoadingPage } from '@/components/ui/loading'

export function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>()
  const { data: project, isLoading } = useQuery({
    queryKey: ['project', id],
    queryFn: () => projectApi.get(id!).then((r) => r.data),
    enabled: !!id,
  })

  if (isLoading) return <LoadingPage />
  if (!project) return <div>Project not found</div>

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <div className="animate-rise flex items-start gap-4">
        <Link to="/projects">
          <Button variant="ghost" size="icon"><ArrowLeft className="h-4 w-4" /></Button>
        </Link>
        <div>
          <p className="mb-2 font-mono text-[11px] uppercase tracking-[0.25em] text-muted-foreground">
            Project
          </p>
          <h1 className="font-display text-4xl font-extrabold tracking-tight">{project.name}</h1>
          <p className="mt-2 text-muted-foreground">{project.description}</p>
        </div>
      </div>

      <Link
        to={`/board/${project.id}`}
        className="animate-rise stagger-1 group flex items-center gap-4 border border-border bg-card p-5 transition-colors hover:bg-secondary/50"
      >
        <div className="flex h-12 w-12 items-center justify-center bg-ink text-accent">
          <LayoutGrid className="h-5 w-5" />
        </div>
        <div>
          <h2 className="font-display text-xl font-bold group-hover:text-primary">Kanban board</h2>
          <p className="text-sm text-muted-foreground">Columns, priorities, and task flow</p>
        </div>
      </Link>
    </div>
  )
}
