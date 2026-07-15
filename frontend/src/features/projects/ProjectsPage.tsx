import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Search } from 'lucide-react'
import { projectApi, orgApi, workspaceApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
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
      <div className="space-y-4">
        <h1 className="text-3xl font-bold">Projects</h1>
        <Card>
          <CardContent className="py-8 text-center">
            <p className="text-muted-foreground mb-4">Create an organization to get started</p>
            <CreateOrgButton />
          </CardContent>
        </Card>
      </div>
    )
  }

  if (isLoading) return <LoadingPage />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Projects</h1>
          <p className="text-muted-foreground">{projects?.meta.total ?? 0} projects</p>
        </div>
        <Button onClick={() => setShowCreate(true)}>
          <Plus className="mr-2 h-4 w-4" /> New Project
        </Button>
      </div>

      <div className="relative max-w-sm">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search projects..."
          className="pl-9"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      {showCreate && (
        <Card>
          <CardContent className="flex gap-2 pt-6">
            <Input
              placeholder="Project name"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
            />
            <Button onClick={() => createMutation.mutate(newName)} disabled={!newName}>
              Create
            </Button>
            <Button variant="outline" onClick={() => setShowCreate(false)}>Cancel</Button>
          </CardContent>
        </Card>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {(projects?.data ?? []).map((project) => (
          <Link key={project.id} to={`/projects/${project.id}`}>
            <Card className="transition-shadow hover:shadow-md">
              <CardHeader>
                <CardTitle className="text-lg">{project.name}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground line-clamp-2">
                  {project.description || 'No description'}
                </p>
                <span className="mt-2 inline-block rounded-full bg-primary/10 px-2 py-0.5 text-xs text-primary">
                  {project.status}
                </span>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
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
    <Button onClick={() => createOrg.mutate()} disabled={createOrg.isPending}>
      Create Organization
    </Button>
  )
}
