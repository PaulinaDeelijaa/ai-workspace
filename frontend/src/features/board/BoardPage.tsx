import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { taskApi, projectApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { LoadingPage } from '@/components/ui/loading'
import type { Task } from '@/types'

const PRIORITY_EDGE: Record<string, string> = {
  LOW: 'border-l-primary/40',
  MEDIUM: 'border-l-primary',
  HIGH: 'border-l-accent',
  URGENT: 'border-l-destructive',
}

export function BoardPage() {
  const { id: projectId } = useParams<{ id: string }>()
  const [newTaskTitle, setNewTaskTitle] = useState('')
  const [addingToColumn, setAddingToColumn] = useState<string | null>(null)
  const queryClient = useQueryClient()

  const { data: tasks, isLoading } = useQuery({
    queryKey: ['tasks', projectId],
    queryFn: () => taskApi.list(projectId!).then((r) => r.data),
    enabled: !!projectId,
  })

  const { data: project } = useQuery({
    queryKey: ['project', projectId],
    queryFn: () => projectApi.get(projectId!).then((r) => r.data),
    enabled: !!projectId,
  })

  const createTask = useMutation({
    mutationFn: ({ title, columnId }: { title: string; columnId?: string }) =>
      taskApi.create({ title, project_id: projectId!, column_id: columnId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] })
      setNewTaskTitle('')
      setAddingToColumn(null)
    },
  })

  if (isLoading) return <LoadingPage />

  const columns = [
    { id: 'todo', name: 'To Do', status: 'TODO' },
    { id: 'in_progress', name: 'In Progress', status: 'IN_PROGRESS' },
    { id: 'in_review', name: 'In Review', status: 'IN_REVIEW' },
    { id: 'done', name: 'Done', status: 'DONE' },
  ]

  const tasksByStatus = (status: string) =>
    (tasks?.data ?? []).filter((t: Task) => t.status === status)

  return (
    <div className="space-y-6">
      <header className="animate-rise">
        <p className="mb-2 font-mono text-[11px] uppercase tracking-[0.25em] text-muted-foreground">
          Board
        </p>
        <h1 className="font-display text-4xl font-extrabold tracking-tight">
          {project?.name ?? 'Board'}
        </h1>
      </header>

      <div className="animate-rise stagger-1 flex gap-3 overflow-x-auto pb-4">
        {columns.map((col) => (
          <div key={col.id} className="min-w-[260px] flex-shrink-0 border border-border bg-card">
            <div className="flex items-center justify-between border-b border-border px-3 py-3">
              <h3 className="font-display text-sm font-bold tracking-tight">{col.name}</h3>
              <span className="font-mono text-[10px] text-muted-foreground">
                {tasksByStatus(col.status).length}
              </span>
            </div>
            <div className="space-y-2 p-2 min-h-[220px]">
              {tasksByStatus(col.status).map((task: Task) => (
                <div
                  key={task.id}
                  className={`border border-border border-l-[3px] bg-background p-3 ${PRIORITY_EDGE[task.priority] ?? 'border-l-border'}`}
                >
                  <p className="text-sm font-medium">{task.title}</p>
                  {task.due_date && (
                    <p className="mt-1 font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
                      Due {new Date(task.due_date).toLocaleDateString()}
                    </p>
                  )}
                </div>
              ))}
              {addingToColumn === col.id ? (
                <div className="space-y-2">
                  <Input
                    placeholder="Task title"
                    value={newTaskTitle}
                    onChange={(e) => setNewTaskTitle(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && newTaskTitle) {
                        createTask.mutate({ title: newTaskTitle })
                      }
                    }}
                    autoFocus
                  />
                  <div className="flex gap-1">
                    <Button size="sm" onClick={() => createTask.mutate({ title: newTaskTitle })} disabled={!newTaskTitle}>
                      Add
                    </Button>
                    <Button size="sm" variant="ghost" onClick={() => setAddingToColumn(null)}>Cancel</Button>
                  </div>
                </div>
              ) : (
                <Button
                  variant="ghost"
                  size="sm"
                  className="w-full justify-start"
                  onClick={() => setAddingToColumn(col.id)}
                >
                  <Plus className="h-3 w-3" /> Add task
                </Button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
