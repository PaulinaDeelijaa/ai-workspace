import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { taskApi, projectApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent } from '@/components/ui/card'
import { LoadingPage } from '@/components/ui/loading'
import type { Task } from '@/types'

const PRIORITY_COLORS: Record<string, string> = {
  LOW: 'border-l-green-400',
  MEDIUM: 'border-l-blue-400',
  HIGH: 'border-l-amber-400',
  URGENT: 'border-l-red-400',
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
      <div>
        <h1 className="text-3xl font-bold">{project?.name ?? 'Board'}</h1>
        <p className="text-muted-foreground">Kanban Board</p>
      </div>

      <div className="flex gap-4 overflow-x-auto pb-4">
        {columns.map((col) => (
          <div key={col.id} className="min-w-[280px] flex-shrink-0">
            <div className="mb-3 flex items-center justify-between">
              <h3 className="font-semibold">{col.name}</h3>
              <span className="rounded-full bg-secondary px-2 py-0.5 text-xs">
                {tasksByStatus(col.status).length}
              </span>
            </div>
            <div className="space-y-2 rounded-lg bg-secondary/50 p-2 min-h-[200px]">
              {tasksByStatus(col.status).map((task: Task) => (
                <Card key={task.id} className={`border-l-4 ${PRIORITY_COLORS[task.priority]}`}>
                  <CardContent className="p-3">
                    <p className="text-sm font-medium">{task.title}</p>
                    {task.due_date && (
                      <p className="mt-1 text-xs text-muted-foreground">
                        Due: {new Date(task.due_date).toLocaleDateString()}
                      </p>
                    )}
                  </CardContent>
                </Card>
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
                  className="w-full"
                  onClick={() => setAddingToColumn(col.id)}
                >
                  <Plus className="mr-1 h-3 w-3" /> Add task
                </Button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
