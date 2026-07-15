# API Design

Base URL: `/api/v1`

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login, get tokens |
| POST | `/auth/logout` | Invalidate refresh token |
| POST | `/auth/refresh` | Refresh access token |
| POST | `/auth/verify-email` | Verify email token |
| POST | `/auth/forgot-password` | Request reset email |
| POST | `/auth/reset-password` | Reset password |
| GET | `/auth/google` | Google OAuth redirect |
| GET | `/auth/google/callback` | OAuth callback |

## Organizations

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/organizations` | List user's organizations |
| POST | `/organizations` | Create organization |
| GET | `/organizations/{id}` | Get organization |
| PATCH | `/organizations/{id}` | Update organization |
| DELETE | `/organizations/{id}` | Delete organization |

## Workspaces

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/workspaces` | List workspaces |
| POST | `/workspaces` | Create workspace |
| PATCH | `/workspaces/{id}` | Update workspace |
| DELETE | `/workspaces/{id}` | Delete workspace |

## Teams

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/teams` | List teams |
| POST | `/teams` | Create team |
| POST | `/teams/{id}/members` | Add member |
| DELETE | `/teams/{id}/members/{user_id}` | Remove member |

## Invitations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/invitations` | Send invitation |
| POST | `/invitations/{id}/accept` | Accept invitation |
| DELETE | `/invitations/{id}` | Revoke invitation |

## Projects

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/projects` | List projects (search, filter, paginate) |
| POST | `/projects` | Create project |
| GET | `/projects/{id}` | Get project |
| PATCH | `/projects/{id}` | Update project |
| DELETE | `/projects/{id}` | Delete project |

## Kanban

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/boards/{id}` | Get board with columns |
| POST | `/boards` | Create board |
| POST | `/columns` | Create column |
| PATCH | `/columns/{id}` | Update column |
| DELETE | `/columns/{id}` | Delete column |
| POST | `/columns/reorder` | Reorder columns |
| POST | `/tasks/{id}/move` | Move task between columns |

## Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tasks` | List tasks |
| POST | `/tasks` | Create task |
| PATCH | `/tasks/{id}` | Update task |
| DELETE | `/tasks/{id}` | Delete task |
| POST | `/tasks/{id}/comments` | Add comment |
| POST | `/tasks/{id}/attachments` | Upload attachment |
| GET | `/tasks/{id}/activity` | Activity timeline |

## AI

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/chat` | AI assistant chat (streaming) |
| GET | `/ai/conversations` | List conversations |
| POST | `/documents/upload` | Upload document for RAG |
| POST | `/ai/document-chat` | Chat with documents |

## Dashboard

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/overview` | Project/task statistics |
| GET | `/dashboard/activity` | Team activity feed |

## Admin

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/users` | List all users |
| PATCH | `/admin/users/{id}` | Update user (suspend, role) |
| GET | `/admin/organizations` | List all organizations |
| GET | `/admin/ai-usage` | AI token usage stats |
| GET | `/admin/logs` | System logs |

## WebSocket

Connect: `ws://host/ws/{workspace_id}?token={jwt}`

Events (server → client):
- `task_updated`
- `comment_created`
- `user_online`
- `user_offline`
- `notification_created`
- `typing_indicator`

## Response Format

```json
{
  "data": {},
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 100
  }
}
```

Error format:
```json
{
  "detail": "Error message",
  "code": "ERROR_CODE"
}
```
