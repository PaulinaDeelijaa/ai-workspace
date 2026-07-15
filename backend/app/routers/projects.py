import uuid
import os
import aiofiles
from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.dependencies import get_current_active_user
from app.services.project_service import ProjectService, BoardService, TaskService
from app.schemas import (
    ProjectCreate, ProjectUpdate, ProjectResponse,
    ColumnCreate, ColumnUpdate, ColumnReorder, ColumnResponse, BoardResponse,
    TaskCreate, TaskUpdate, TaskMove, TaskResponse,
    CommentCreate, CommentResponse, AttachmentResponse, ActivityLogResponse,
    PaginatedResponse,
)
from app.models import User, Project
from app.core.config import get_settings
from app.websocket.manager import manager

router = APIRouter(tags=["Projects & Tasks"])
settings = get_settings()


@router.get("/projects")
def list_projects(
    workspace_id: uuid.UUID | None = None,
    search: str | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    from app.models.enums import ProjectStatus
    status_enum = ProjectStatus(status) if status else None
    projects, total = ProjectService(db).list_projects(
        current_user.id, workspace_id, search, status_enum, page, per_page
    )
    return {
        "data": [ProjectResponse.model_validate(p) for p in projects],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/projects", response_model=ProjectResponse, status_code=201)
def create_project(
    data: ProjectCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return ProjectService(db).create(
        current_user.id, data.workspace_id, data.name, data.description
    )


@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return ProjectService(db).get(project_id)


@router.patch("/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return ProjectService(db).update(
        current_user.id, project_id, **data.model_dump(exclude_unset=True)
    )


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    ProjectService(db).delete(current_user.id, project_id)


@router.get("/boards/{board_id}", response_model=BoardResponse)
def get_board(
    board_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    board = BoardService(db).get_board(board_id)
    return BoardResponse.model_validate(board)


@router.post("/columns", response_model=ColumnResponse, status_code=201)
def create_column(
    data: ColumnCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return BoardService(db).create_column(current_user.id, data.board_id, data.name)


@router.patch("/columns/{column_id}", response_model=ColumnResponse)
def update_column(
    column_id: uuid.UUID,
    data: ColumnUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return BoardService(db).update_column(current_user.id, column_id, data.name)


@router.delete("/columns/{column_id}", status_code=204)
def delete_column(
    column_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    BoardService(db).delete_column(current_user.id, column_id)


@router.post("/columns/reorder", response_model=list[ColumnResponse])
def reorder_columns(
    data: ColumnReorder,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    columns = BoardService(db).reorder_columns(data.board_id, data.column_ids)
    return [ColumnResponse.model_validate(c) for c in columns]


@router.get("/tasks")
def list_tasks(
    project_id: uuid.UUID = Query(...),
    status: str | None = None,
    assignee_id: uuid.UUID | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    from app.models.enums import TaskStatus
    status_enum = TaskStatus(status) if status else None
    tasks, total = TaskService(db).list_tasks(project_id, status_enum, assignee_id, page, per_page)
    return {
        "data": [TaskResponse.model_validate(t) for t in tasks],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("/tasks", response_model=TaskResponse, status_code=201)
async def create_task(
    data: TaskCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    task = TaskService(db).create(
        current_user.id, data.project_id, data.title, data.description,
        data.column_id, data.assignee_id, data.priority, data.due_date, data.tag_ids,
    )
    project = db.query(Project).filter(Project.id == data.project_id).first()
    if project:
        await manager.notify_task_updated(
            str(project.workspace_id),
            TaskResponse.model_validate(task).model_dump(mode="json"),
        )
    return task


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return TaskService(db).get(task_id)


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: uuid.UUID,
    data: TaskUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    task = TaskService(db).update(
        current_user.id, task_id, **data.model_dump(exclude_unset=True)
    )
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if project:
        await manager.notify_task_updated(
            str(project.workspace_id),
            TaskResponse.model_validate(task).model_dump(mode="json"),
        )
    return task


@router.delete("/tasks/{task_id}", status_code=204)
def delete_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    TaskService(db).delete(current_user.id, task_id)


@router.post("/tasks/{task_id}/move", response_model=TaskResponse)
async def move_task(
    task_id: uuid.UUID,
    data: TaskMove,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    task = BoardService(db).move_task(current_user.id, task_id, data.column_id, data.position)
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if project:
        await manager.notify_task_updated(
            str(project.workspace_id),
            TaskResponse.model_validate(task).model_dump(mode="json"),
        )
    return task


@router.post("/tasks/{task_id}/comments", response_model=CommentResponse, status_code=201)
async def add_comment(
    task_id: uuid.UUID,
    data: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    comment = TaskService(db).add_comment(current_user.id, task_id, data.content)
    task = TaskService(db).get(task_id)
    project = db.query(Project).filter(Project.id == task.project_id).first()
    if project:
        await manager.notify_comment_created(
            str(project.workspace_id),
            CommentResponse.model_validate(comment).model_dump(mode="json"),
        )
    return comment


@router.post("/tasks/{task_id}/attachments", response_model=AttachmentResponse, status_code=201)
async def upload_attachment(
    task_id: uuid.UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    os.makedirs(settings.upload_dir, exist_ok=True)
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename or "file")[1]
    file_path = os.path.join(settings.upload_dir, f"{file_id}{ext}")
    content = await file.read()
    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        from app.core.exceptions import AppException
        raise AppException("File too large", 413, "FILE_TOO_LARGE")
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    return TaskService(db).add_attachment(
        current_user.id, task_id, file.filename or "file",
        file_path, file.content_type or "application/octet-stream", len(content),
    )


@router.get("/tasks/{task_id}/activity", response_model=list[ActivityLogResponse])
def get_task_activity(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    logs = TaskService(db).get_activity(task_id)
    return [ActivityLogResponse.model_validate(l) for l in logs]
