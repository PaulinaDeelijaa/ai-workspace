# Database Design

## ER Diagram

```mermaid
erDiagram
    User ||--o{ OrganizationMember : belongs
    User ||--o{ WorkspaceMember : belongs
    User ||--o{ TeamMember : belongs
    User ||--o{ Task : assigned
    User ||--o{ Comment : writes
    User ||--o{ Conversation : owns
    User ||--o{ Message : sends

    Organization ||--o{ Workspace : contains
    Organization ||--o{ OrganizationMember : has
    Organization ||--o{ Invitation : sends

    Workspace ||--o{ Team : contains
    Workspace ||--o{ Project : contains
    Workspace ||--o{ WorkspaceMember : has

    Team ||--o{ TeamMember : has

    Project ||--o{ Board : has
    Project ||--o{ ProjectMember : has
    Project ||--o{ Task : contains
    Project ||--o{ Document : stores

    Board ||--o{ Column : has
    Column ||--o{ Task : contains
    Column ||--o{ ColumnOrderHistory : tracks

    Task ||--o{ Comment : has
    Task ||--o{ Attachment : has
    Task ||--o{ TaskTag : tagged
    Task ||--o{ ActivityLog : logs
    Tag ||--o{ TaskTag : links

    Document ||--o{ DocumentChunk : split

    Conversation ||--o{ Message : contains

    User {
        uuid id PK
        string email UK
        string hashed_password
        string full_name
        boolean is_active
        boolean is_verified
        boolean is_superuser
        datetime created_at
    }

    Organization {
        uuid id PK
        string name
        string slug UK
        uuid owner_id FK
        datetime created_at
    }

    Workspace {
        uuid id PK
        string name
        string slug
        uuid organization_id FK
        datetime created_at
    }

    Project {
        uuid id PK
        string name
        string description
        string status
        uuid workspace_id FK
        datetime created_at
    }

    Task {
        uuid id PK
        string title
        text description
        string priority
        string status
        date due_date
        uuid project_id FK
        uuid column_id FK
        uuid assignee_id FK
        int position
        datetime created_at
    }

    Board {
        uuid id PK
        string name
        uuid project_id FK
    }

    Column {
        uuid id PK
        string name
        int position
        uuid board_id FK
    }

    Document {
        uuid id PK
        string filename
        string content_type
        uuid project_id FK
        uuid uploaded_by FK
    }

    DocumentChunk {
        uuid id PK
        text content
        vector embedding
        uuid document_id FK
        int chunk_index
    }

    Conversation {
        uuid id PK
        string title
        uuid user_id FK
        uuid workspace_id FK
    }

    Message {
        uuid id PK
        text content
        string role
        uuid conversation_id FK
    }
```

## Indexes

- `users.email` — unique
- `organizations.slug` — unique
- `tasks.project_id, tasks.column_id` — composite for board queries
- `document_chunks.embedding` — IVFFlat/HNSW index for vector search
- `activity_logs.task_id, created_at` — timeline queries

## Enums

- `Role`: OWNER, ADMIN, MEMBER
- `TaskPriority`: LOW, MEDIUM, HIGH, URGENT
- `TaskStatus`: TODO, IN_PROGRESS, IN_REVIEW, DONE
- `ProjectStatus`: ACTIVE, ARCHIVED, COMPLETED
- `InvitationStatus`: PENDING, ACCEPTED, EXPIRED, REVOKED
