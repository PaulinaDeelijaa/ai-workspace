# AI Workspace SaaS Platform

A production-ready multi-tenant SaaS platform combining project management (Notion/Linear/Jira), real-time collaboration (Slack), and AI capabilities (RAG, chat assistant).

![Tech Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=flat&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)

## Features

- **Multi-tenant Architecture** — Organizations, workspaces, teams with RBAC
- **Authentication** — JWT, refresh tokens, email verification, Google OAuth, password reset
- **Project Management** — Projects with search, filtering, pagination
- **Kanban Boards** — Columns, drag-and-drop ordering, history tracking
- **Task Management** — Tasks, comments, attachments, tags, priorities, activity timeline
- **Real-time Collaboration** — WebSockets for live updates, presence, typing indicators
- **AI Assistant** — Chat with conversation history and streaming responses
- **Document RAG** — Upload PDF/DOCX/TXT, vector search with pgvector
- **Analytics Dashboard** — Project stats, task completion, team activity, AI usage
- **Admin Panel** — User management, organization oversight, AI cost tracking

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | Python, FastAPI, SQLAlchemy, Alembic, Celery, Redis |
| Database | PostgreSQL + pgvector |
| Frontend | React, TypeScript, Vite, TanStack Query, Zustand, Tailwind CSS |
| AI | OpenAI API, embeddings, RAG pipeline |
| Infrastructure | Docker, Docker Compose, Nginx, GitHub Actions |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend dev)
- Python 3.12+ (for local backend dev)

### Development with Docker

```bash
# Clone and start all services
git clone <repo-url>
cd ai-workspace

# Copy environment files
cp backend/.env.example backend/.env

# Start services
docker compose up -d

# API available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env

# Start PostgreSQL and Redis (via Docker)
docker compose up postgres redis -d

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
# App at http://localhost:5173
```

## API Documentation

Interactive API docs available at `/docs` (Swagger) and `/redoc` when running in development mode.

Key endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | Login |
| GET | `/api/v1/projects` | List projects |
| POST | `/api/v1/tasks` | Create task |
| POST | `/api/v1/ai/chat` | AI chat (streaming) |
| POST | `/api/v1/ai/documents/upload` | Upload document |
| GET | `/api/v1/dashboard/overview` | Analytics overview |

See [docs/API.md](docs/API.md) for the complete API reference.

## Project Structure

```
ai-workspace/
├── backend/
│   ├── app/
│   │   ├── core/          # Config, logging, exceptions
│   │   ├── db/            # Database session
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── routers/       # API endpoints
│   │   ├── services/      # Business logic
│   │   ├── auth/          # JWT, OAuth, permissions
│   │   ├── ai/            # RAG, embeddings, chat
│   │   ├── websocket/     # Real-time manager
│   │   └── middleware/    # Rate limiting
│   ├── alembic/           # Database migrations
│   └── tests/             # Pytest tests
├── frontend/
│   └── src/
│       ├── api/           # API client
│       ├── components/    # UI components
│       ├── features/      # Feature pages
│       ├── layouts/       # Page layouts
│       ├── routes/        # React Router
│       └── store/         # Zustand stores
├── docs/                  # Architecture docs
├── nginx/                 # Production reverse proxy
├── docker/                # Backup scripts
└── .github/workflows/     # CI/CD pipelines
```

## Testing

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test
```

## Production Deployment

```bash
# Copy production environment
cp .env.production.example .env

# Configure SECRET_KEY, database passwords, domain, SSL certs
# Place SSL certificates in nginx/ssl/

# Deploy
docker compose -f docker-compose.prod.yml up -d

# Database migrations run automatically on startup
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `SECRET_KEY` | JWT signing key | Yes |
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `OPENAI_API_KEY` | OpenAI API key for AI features | For AI |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | For OAuth |
| `CORS_ORIGINS` | Allowed CORS origins | Yes |
| `SMTP_*` | Email configuration | For emails |

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed architecture documentation and [docs/DATABASE.md](docs/DATABASE.md) for the database ER diagram.

## License

MIT
