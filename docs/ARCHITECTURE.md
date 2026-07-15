# AI Workspace SaaS — Architecture

## Overview

Multi-tenant SaaS platform combining project management (Notion/Linear/Jira) with real-time collaboration (Slack) and AI capabilities (RAG, chat assistant).

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                     Nginx (Reverse Proxy)                    │
├─────────────────────────────────────────────────────────────┤
│  React Frontend (Vite)  │  WebSocket  │  REST API (FastAPI) │
├─────────────────────────────────────────────────────────────┤
│  Services Layer: Auth, Projects, Tasks, AI, Notifications   │
├─────────────────────────────────────────────────────────────┤
│  PostgreSQL + pgvector  │  Redis  │  Celery Workers        │
└─────────────────────────────────────────────────────────────┘
```

## Multi-Tenancy Model

- **Organization** — Top-level tenant (billing, settings)
- **Workspace** — Logical container within org
- **Team** — Group of users within workspace
- **Project** — Work unit with Kanban board and tasks

## Authentication Flow

1. User registers → email verification token sent
2. Login → JWT access token (15min) + refresh token (7 days, httpOnly cookie)
3. OAuth2 Google → callback creates/links user
4. RBAC enforced via middleware on every protected route

## RBAC Roles

| Role   | Permissions                          |
|--------|--------------------------------------|
| OWNER  | Full control, delete org             |
| ADMIN  | Manage members, projects, settings   |
| MEMBER | Create/edit assigned work            |

## Real-Time Architecture

- WebSocket manager tracks connections per workspace
- Redis pub/sub for horizontal scaling
- Events: `task_updated`, `comment_created`, `user_online`, `notification_created`

## AI / RAG Pipeline

```
Upload → Extract Text → Chunk → Embed (OpenAI) → Store (pgvector)
Query → Embed → Similarity Search → Context → LLM Response
```

## Folder Structure

```
ai-workspace/
├── backend/
│   └── app/
│       ├── core/          # Config, logging, security
│       ├── db/            # Database session, base
│       ├── models/        # SQLAlchemy models
│       ├── schemas/       # Pydantic schemas
│       ├── routers/       # API endpoints
│       ├── services/      # Business logic
│       ├── middleware/    # Rate limit, CORS, permissions
│       ├── auth/          # JWT, OAuth, password
│       ├── ai/            # RAG, embeddings, chat
│       ├── websocket/     # Real-time manager
│       └── utils/         # Helpers
├── frontend/
│   └── src/
│       ├── api/           # API client
│       ├── components/    # Shared UI
│       ├── features/      # Feature modules
│       ├── hooks/         # Custom hooks
│       ├── layouts/       # Page layouts
│       ├── routes/        # React Router
│       ├── store/         # Zustand stores
│       └── types/         # TypeScript types
├── docker/
├── nginx/
├── .github/workflows/
└── docs/
```

## Coding Standards

### Backend (Python)
- Type hints on all functions
- Pydantic v2 for validation
- Service layer for business logic (routers stay thin)
- Async where beneficial, sync for DB operations
- Alembic for all schema changes

### Frontend (TypeScript)
- Strict TypeScript mode
- Feature-based folder structure
- TanStack Query for server state
- Zustand for client state
- Zod + React Hook Form for forms

## Security

- bcrypt password hashing
- JWT with short expiry + refresh rotation
- Rate limiting (Redis-backed)
- CORS whitelist
- Input validation on all endpoints
- SQL injection prevention via ORM
- File upload size/type restrictions
