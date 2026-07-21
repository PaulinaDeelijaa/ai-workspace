import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Search, ArrowUpRight } from 'lucide-react'
import { projectApi, orgApi, workspaceApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { LoadingPage } from '@/components/ui/loading'

export function ProjectsPage() {
  const [search, setSearch] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [newName, setNewName] = useState('')
  const queryClient = useQueryClient()

  const { data: orgs } = useQuery({
    queryKey: ['organizations'],
    queryFn: () => orgApi.list().then((r) => r.data),
  })

  const orgId = orgs?.[0]?.id

  const { data: workspaces } = useQuery({
    queryKey: ['workspaces', orgId],
    queryFn: () => workspaceApi.list(orgId).then((r) => r.data),
    enabled: !!orgId,
  })

  const workspaceId = workspaces?.[0]?.id

  const { data: projects, isLoading } = useQuery({
    queryKey: ['projects', workspaceId, search],
    queryFn: () => projectApi.list({ workspace_id: workspaceId, search }).then((r) => r.data),
    enabled: !!workspaceId,
  })

  const createMutation = useMutation({
    mutationFn: (name: string) => projectApi.create({ name, workspace_id: workspaceId! }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      setShowCreate(false)
      setNewName('')
    },
  })

  if (!orgId) {
    return (
      <div className="animate-rise mx-auto max-w-lg space-y-4">
        <h1 className="font-display text-4xl font-extrabold tracking-tight">Projects</h1>
        <p className="text-muted-foreground">Create an organization to get started.</p>
        <CreateOrgButton />
      </div>
    )
  }

  if (isLoading) return <LoadingPage />

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      <header className="animate-rise flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="mb-2 font-mono text-[11px] uppercase tracking-[0.25em] text-muted-foreground">
            Workspace
          </p>
          <h1 className="font-display text-4xl font-extrabold tracking-tight">Projects</h1>
          <p className="mt-1 text-muted-foreground">
            {projects?.meta.total ?? 0} in view
          </p>
        </div>
        <Button variant="accent" onClick={() => setShowCreate(true)}>
          <Plus className="h-4 w-4" /> New project
        </Button>
      </header>

      <div className="animate-rise stagger-1 relative max-w-sm">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search projects…"
          className="pl-9"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {showCreate && (
        <div className="animate-rise flex flex-wrap gap-2 border border-border bg-card p-4">
          <Input
            placeholder="Project name"
            value={newName}
            onChange={(e) => setNewName(e.target.value)}
            className="max-w-xs"
          />
          <Button onClick={() => createMutation.mutate(newName)} disabled={!newName}>
            Create
          </Button>
          <Button variant="outline" onClick={() => setShowCreate(false)}>Cancel</Button>
        </div>
      )}

      <ul className="animate-rise stagger-2 divide-y divide-border border border-border bg-card">
        {(projects?.data ?? []).map((project) => (
          <li key={project.id}>
            <Link
              to={`/projects/${project.id}`}
              className="group flex items-center justify-between gap-4 px-5 py-4 transition-colors hover:bg-secondary/60"
            >
              <div className="min-w-0">
                <div className="flex items-center gap-3">
                  <h2 className="font-display text-lg font-bold tracking-tight group-hover:text-primary">
                    {project.name}
                  </h2>
                  <span className="font-mono text-[10px] uppercase tracking-[0.15em] text-muted-foreground">
                    {project.status}
                  </span>
                </div>
                <p className="mt-1 truncate text-sm text-muted-foreground">
                  {project.description || 'No description'}
                </p>
              </div>
              <ArrowUpRight className="h-4 w-4 shrink-0 text-muted-foreground opacity-0 transition-opacity group-hover:opacity-100" />
            </Link>
          </li>
        ))}
        {!(projects?.data?.length) && (
          <li className="px-5 py-10 text-center text-sm text-muted-foreground">
            No projects yet — create one to begin.
          </li>
        )}
      </ul>
    </div>
  )
}

function CreateOrgButton() {
  const queryClient = useQueryClient()
  const createOrg = useMutation({
    mutationFn: () => orgApi.create({ name: 'My Organization' }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['organizations'] }),
  })
  return (
    <Button variant="accent" onClick={() => createOrg.mutate()} disabled={createOrg.isPending}>
      Create organization
    </Button>
  )
}
