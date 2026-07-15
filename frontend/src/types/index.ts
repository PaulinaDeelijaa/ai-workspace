export interface User {
  id: string
  email: string
  full_name: string
  avatar_url?: string
  is_active: boolean
  is_verified: boolean
  is_superuser: boolean
  created_at: string
}

export interface Organization {
  id: string
  name: string
  slug: string
  description?: string
  owner_id: string
  created_at: string
}

export interface Workspace {
  id: string
  name: string
  slug: string
  description?: string
  organization_id: string
  created_at: string
}

export interface Project {
  id: string
  name: string
  description?: string
  status: 'ACTIVE' | 'ARCHIVED' | 'COMPLETED'
  workspace_id: string
  created_by_id: string
  created_at: string
  updated_at: string
}

export interface Column {
  id: string
  name: string
  position: number
  board_id: string
}

export interface Task {
  id: string
  title: string
  description?: string
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'URGENT'
  status: 'TODO' | 'IN_PROGRESS' | 'IN_REVIEW' | 'DONE'
  due_date?: string
  position: number
  project_id: string
  column_id?: string
  assignee_id?: string
  created_by_id: string
  created_at: string
  updated_at: string
}

export interface Board {
  id: string
  name: string
  project_id: string
  columns: Column[]
}

export interface Conversation {
  id: string
  title: string
  workspace_id?: string
  created_at: string
  updated_at: string
}

export interface Message {
  id: string
  content: string
  role: 'user' | 'assistant' | 'system'
  created_at: string
}

export interface DashboardOverview {
  projects: { total: number; active: number; archived: number }
  tasks: { total: number; completed: number; in_progress: number; overdue: number; completion_rate: number }
  ai_usage: { total_tokens: number; total_cost: number; total_requests: number }
}

export interface PaginatedResponse<T> {
  data: T[]
  meta: { page: number; per_page: number; total: number }
}
