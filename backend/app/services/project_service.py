import uuid
import json
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload
from app.models.project import task_tags
from app.models import (
    Project, ProjectMember, Board, Column, Task, Comment, Attachment,
    Tag, ActivityLog, User, Notification,
)
from app.models.enums import (
    ProjectStatus, TaskPriority, TaskStatus, ActivityAction, Role,
)
from app.auth.permissions import require_workspace_role, get_workspace_membership
from app.core.exceptions import NotFoundError, ForbiddenError


class ProjectService:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self, user_id: uuid.UUID, workspace_id: uuid.UUID,
        name: str, description: str | None = None,
    ) -> Project:
        require_workspace_role(self.db, user_id, workspace_id, Role.MEMBER)
        project = Project(
            name=name, description=description,
            workspace_id=workspace_id, created_by_id=user_id,
        )
        self.db.add(project)
        self.db.flush()
        self.db.add(ProjectMember(project_id=project.id, user_id=user_id))
        board = Board(name=f"{name} Board", project_id=project.id)
        self.db.add(board)
        self.db.flush()
        default_columns = ["To Do", "In Progress", "In Review", "Done"]
        for i, col_name in enumerate(default_columns):
            self.db.add(Column(name=col_name, position=i, board_id=board.id))
        self.db.commit()
        self.db.refresh(project)
        return project

    def list_projects(
        self, user_id: uuid.UUID, workspace_id: uuid.UUID | None = None,
        search: str | None = None, status: ProjectStatus | None = None,
        page: int = 1, per_page: int = 20,
    ) -> tuple[list[Project], int]:
        query = (
            self.db.query(Project)
            .join(ProjectMember)
            .filter(ProjectMember.user_id == user_id)
        )
        if workspace_id:
            query = query.filter(Project.workspace_id == workspace_id)
        if search:
            query = query.filter(
                or_(Project.name.ilike(f"%{search}%"), Project.description.ilike(f"%{search}%"))
            )
        if status:
            query = query.filter(Project.status == status)
        total = query.count()
        projects = query.order_by(Project.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        return projects, total

    def get(self, project_id: uuid.UUID) -> Project:
        project = self.db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise NotFoundError("Project")
        return project

    def update(self, user_id: uuid.UUID, project_id: uuid.UUID, **kwargs) -> Project:
        project = self.get(project_id)
        get_workspace_membership(self.db, user_id, project.workspace_id)
        for key, value in kwargs.items():
            if value is not None and hasattr(project, key):
                setattr(project, key, value)
        self.db.commit()
        self.db.refresh(project)
        return project

    def delete(self, user_id: uuid.UUID, project_id: uuid.UUID) -> None:
        project = self.get(project_id)
        require_workspace_role(self.db, user_id, project.workspace_id, Role.ADMIN)
        self.db.delete(project)
        self.db.commit()


class BoardService:
    def __init__(self, db: Session):
        self.db = db

    def get_board(self, board_id: uuid.UUID) -> Board:
        board = (
            self.db.query(Board)
            .options(joinedload(Board.columns).joinedload(Column.tasks))
            .filter(Board.id == board_id)
            .first()
        )
        if not board:
            raise NotFoundError("Board")
        return board

    def create_column(self, user_id: uuid.UUID, board_id: uuid.UUID, name: str) -> Column:
        board = self.get_board(board_id)
        project = self.db.query(Project).filter(Project.id == board.project_id).first()
        get_workspace_membership(self.db, user_id, project.workspace_id)
        max_pos = self.db.query(Column).filter(Column.board_id == board_id).count()
        column = Column(name=name, position=max_pos, board_id=board_id)
        self.db.add(column)
        self.db.commit()
        self.db.refresh(column)
        return column

    def update_column(self, user_id: uuid.UUID, column_id: uuid.UUID, name: str | None = None) -> Column:
        column = self.db.query(Column).filter(Column.id == column_id).first()
        if not column:
            raise NotFoundError("Column")
        if name:
            column.name = name
        self.db.commit()
        self.db.refresh(column)
        return column

    def delete_column(self, user_id: uuid.UUID, column_id: uuid.UUID) -> None:
        column = self.db.query(Column).filter(Column.id == column_id).first()
        if not column:
            raise NotFoundError("Column")
        self.db.delete(column)
        self.db.commit()

    def reorder_columns(self, board_id: uuid.UUID, column_ids: list[uuid.UUID]) -> list[Column]:
        for i, col_id in enumerate(column_ids):
            column = self.db.query(Column).filter(Column.id == col_id, Column.board_id == board_id).first()
            if column:
                column.position = i
        self.db.commit()
        return self.db.query(Column).filter(Column.board_id == board_id).order_by(Column.position).all()

    def move_task(
        self, user_id: uuid.UUID, task_id: uuid.UUID,
        column_id: uuid.UUID, position: int,
    ) -> Task:
        task = self.db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise NotFoundError("Task")
        old_position = task.position
        old_column_id = task.column_id
        task.column_id = column_id
        task.position = position
        if old_column_id:
            history = ActivityLog(
                action=ActivityAction.MOVED,
                description=f"Moved task to new column",
                task_id=task_id,
                user_id=user_id,
                metadata_json=json.dumps({
                    "from_column": str(old_column_id),
                    "to_column": str(column_id),
                    "from_position": old_position,
                    "to_position": position,
                }),
            )
            self.db.add(history)
        self.db.commit()
        self.db.refresh(task)
        return task


class TaskService:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self, user_id: uuid.UUID, project_id: uuid.UUID, title: str,
        description: str | None = None, column_id: uuid.UUID | None = None,
        assignee_id: uuid.UUID | None = None, priority: TaskPriority = TaskPriority.MEDIUM,
        due_date=None, tag_ids: list[uuid.UUID] | None = None,
    ) -> Task:
        project = self.db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise NotFoundError("Project")
        get_workspace_membership(self.db, user_id, project.workspace_id)
        if column_id:
            max_pos = self.db.query(Task).filter(Task.column_id == column_id).count()
        else:
            max_pos = 0
        task = Task(
            title=title, description=description, project_id=project_id,
            column_id=column_id, assignee_id=assignee_id, priority=priority,
            due_date=due_date, position=max_pos, created_by_id=user_id,
        )
        self.db.add(task)
        self.db.flush()
        if tag_ids:
            tags = self.db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
            task.tags = tags
        self._log_activity(task.id, user_id, ActivityAction.CREATED, f"Created task '{title}'")
        if assignee_id:
            self._create_notification(
                assignee_id, "Task Assigned",
                f"You were assigned to '{title}'",
                f"/projects/{project_id}/tasks/{task.id}",
            )
        self.db.commit()
        self.db.refresh(task)
        return task

    def list_tasks(
        self, project_id: uuid.UUID, status: TaskStatus | None = None,
        assignee_id: uuid.UUID | None = None, page: int = 1, per_page: int = 50,
    ) -> tuple[list[Task], int]:
        query = self.db.query(Task).filter(Task.project_id == project_id)
        if status:
            query = query.filter(Task.status == status)
        if assignee_id:
            query = query.filter(Task.assignee_id == assignee_id)
        total = query.count()
        tasks = query.order_by(Task.position).offset((page - 1) * per_page).limit(per_page).all()
        return tasks, total

    def get(self, task_id: uuid.UUID) -> Task:
        task = (
            self.db.query(Task)
            .options(joinedload(Task.comments), joinedload(Task.attachments), joinedload(Task.tags))
            .filter(Task.id == task_id)
            .first()
        )
        if not task:
            raise NotFoundError("Task")
        return task

    def update(self, user_id: uuid.UUID, task_id: uuid.UUID, **kwargs) -> Task:
        task = self.get(task_id)
        tag_ids = kwargs.pop("tag_ids", None)
        for key, value in kwargs.items():
            if value is not None and hasattr(task, key):
                setattr(task, key, value)
        if tag_ids is not None:
            tags = self.db.query(Tag).filter(Tag.id.in_(tag_ids)).all()
            task.tags = tags
        self._log_activity(task_id, user_id, ActivityAction.UPDATED, f"Updated task '{task.title}'")
        self.db.commit()
        self.db.refresh(task)
        return task

    def delete(self, user_id: uuid.UUID, task_id: uuid.UUID) -> None:
        task = self.get(task_id)
        self._log_activity(task_id, user_id, ActivityAction.DELETED, f"Deleted task '{task.title}'")
        self.db.delete(task)
        self.db.commit()

    def add_comment(self, user_id: uuid.UUID, task_id: uuid.UUID, content: str) -> Comment:
        task = self.get(task_id)
        comment = Comment(content=content, task_id=task_id, author_id=user_id)
        self.db.add(comment)
        self._log_activity(task_id, user_id, ActivityAction.COMMENTED, "Added a comment")
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def add_attachment(
        self, user_id: uuid.UUID, task_id: uuid.UUID,
        filename: str, file_path: str, content_type: str, file_size: int,
    ) -> Attachment:
        task = self.get(task_id)
        attachment = Attachment(
            filename=filename, file_path=file_path, content_type=content_type,
            file_size=file_size, task_id=task_id, uploaded_by_id=user_id,
        )
        self.db.add(attachment)
        self._log_activity(task_id, user_id, ActivityAction.ATTACHED, f"Attached '{filename}'")
        self.db.commit()
        self.db.refresh(attachment)
        return attachment

    def get_activity(self, task_id: uuid.UUID) -> list[ActivityLog]:
        return (
            self.db.query(ActivityLog)
            .filter(ActivityLog.task_id == task_id)
            .order_by(ActivityLog.created_at.desc())
            .all()
        )

    def _log_activity(self, task_id: uuid.UUID, user_id: uuid.UUID, action: ActivityAction, description: str) -> None:
        log = ActivityLog(action=action, description=description, task_id=task_id, user_id=user_id)
        self.db.add(log)

    def _create_notification(self, user_id: uuid.UUID, title: str, message: str, link: str | None = None) -> None:
        notification = Notification(title=title, message=message, user_id=user_id, link=link)
        self.db.add(notification)
