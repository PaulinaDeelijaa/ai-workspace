import uuid
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from app.models.enums import Role, TaskPriority, TaskStatus, ProjectStatus, InvitationStatus


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Auth
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=1, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class RefreshRequest(BaseModel):
    refresh_token: str


class VerifyEmailRequest(BaseModel):
    token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


# User
class UserResponse(BaseSchema):
    id: uuid.UUID
    email: str
    full_name: str
    avatar_url: str | None = None
    is_active: bool
    is_verified: bool
    is_superuser: bool = False
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = None
    avatar_url: str | None = None


# Organization
class OrganizationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None


class OrganizationUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class OrganizationResponse(BaseSchema):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    owner_id: uuid.UUID
    created_at: datetime


# Workspace
class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    organization_id: uuid.UUID


class WorkspaceUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class WorkspaceResponse(BaseSchema):
    id: uuid.UUID
    name: str
    slug: str
    description: str | None
    organization_id: uuid.UUID
    created_at: datetime


# Team
class TeamCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    workspace_id: uuid.UUID


class TeamMemberAdd(BaseModel):
    user_id: uuid.UUID


class TeamResponse(BaseSchema):
    id: uuid.UUID
    name: str
    description: str | None
    workspace_id: uuid.UUID
    created_at: datetime


# Invitation
class InvitationCreate(BaseModel):
    email: EmailStr
    organization_id: uuid.UUID
    workspace_id: uuid.UUID | None = None
    role: Role = Role.MEMBER


class InvitationResponse(BaseSchema):
    id: uuid.UUID
    email: str
    organization_id: uuid.UUID
    workspace_id: uuid.UUID | None
    role: Role
    status: InvitationStatus
    expires_at: datetime
    created_at: datetime


# Project
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    workspace_id: uuid.UUID


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: ProjectStatus | None = None


class ProjectResponse(BaseSchema):
    id: uuid.UUID
    name: str
    description: str | None
    status: ProjectStatus
    workspace_id: uuid.UUID
    created_by_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


# Board / Column
class ColumnCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    board_id: uuid.UUID


class ColumnUpdate(BaseModel):
    name: str | None = None


class ColumnReorder(BaseModel):
    board_id: uuid.UUID
    column_ids: list[uuid.UUID]


class ColumnResponse(BaseSchema):
    id: uuid.UUID
    name: str
    position: int
    board_id: uuid.UUID


class BoardResponse(BaseSchema):
    id: uuid.UUID
    name: str
    project_id: uuid.UUID
    columns: list[ColumnResponse] = []


# Task
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    description: str | None = None
    project_id: uuid.UUID
    column_id: uuid.UUID | None = None
    assignee_id: uuid.UUID | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: date | None = None
    tag_ids: list[uuid.UUID] | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    assignee_id: uuid.UUID | None = None
    column_id: uuid.UUID | None = None
    due_date: date | None = None
    tag_ids: list[uuid.UUID] | None = None


class TaskMove(BaseModel):
    column_id: uuid.UUID
    position: int = 0


class TaskResponse(BaseSchema):
    id: uuid.UUID
    title: str
    description: str | None
    priority: TaskPriority
    status: TaskStatus
    due_date: date | None
    position: int
    project_id: uuid.UUID
    column_id: uuid.UUID | None
    assignee_id: uuid.UUID | None
    created_by_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class CommentCreate(BaseModel):
    content: str = Field(min_length=1)


class CommentResponse(BaseSchema):
    id: uuid.UUID
    content: str
    task_id: uuid.UUID
    author_id: uuid.UUID
    created_at: datetime


class AttachmentResponse(BaseSchema):
    id: uuid.UUID
    filename: str
    content_type: str
    file_size: int
    task_id: uuid.UUID
    created_at: datetime


class ActivityLogResponse(BaseSchema):
    id: uuid.UUID
    action: str
    description: str
    user_id: uuid.UUID
    created_at: datetime


# AI
class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    conversation_id: uuid.UUID | None = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: uuid.UUID


class DocumentChatRequest(BaseModel):
    message: str = Field(min_length=1)
    project_id: uuid.UUID


class ConversationResponse(BaseSchema):
    id: uuid.UUID
    title: str
    workspace_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime


class MessageResponse(BaseSchema):
    id: uuid.UUID
    content: str
    role: str
    created_at: datetime


class DocumentResponse(BaseSchema):
    id: uuid.UUID
    filename: str
    content_type: str
    file_size: int
    project_id: uuid.UUID
    is_processed: bool
    created_at: datetime


# Pagination
class PaginatedResponse(BaseModel):
    data: list
    meta: dict


# Admin
class AdminUserUpdate(BaseModel):
    is_active: bool | None = None
    is_superuser: bool | None = None
    is_verified: bool | None = None
