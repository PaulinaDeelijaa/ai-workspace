import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models import (
    Project, ProjectMember, Task, ActivityLog, AIUsageLog, User,
)
from app.models.enums import TaskStatus, ProjectStatus


class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_overview(self, user_id: uuid.UUID, workspace_id: uuid.UUID | None = None) -> dict:
        project_query = (
            self.db.query(Project)
            .join(ProjectMember)
            .filter(ProjectMember.user_id == user_id)
        )
        if workspace_id:
            project_query = project_query.filter(Project.workspace_id == workspace_id)
        projects = project_query.all()
        project_ids = [p.id for p in projects]

        total_projects = len(projects)
        active_projects = sum(1 for p in projects if p.status == ProjectStatus.ACTIVE)

        task_query = self.db.query(Task).filter(Task.project_id.in_(project_ids)) if project_ids else None
        total_tasks = task_query.count() if task_query else 0
        completed_tasks = (
            task_query.filter(Task.status == TaskStatus.DONE).count() if task_query else 0
        )
        in_progress_tasks = (
            task_query.filter(Task.status == TaskStatus.IN_PROGRESS).count() if task_query else 0
        )

        overdue_tasks = 0
        if task_query:
            overdue_tasks = task_query.filter(
                Task.due_date < datetime.now(timezone.utc).date(),
                Task.status != TaskStatus.DONE,
            ).count()

        ai_usage = (
            self.db.query(
                func.sum(AIUsageLog.total_tokens).label("total_tokens"),
                func.sum(AIUsageLog.estimated_cost).label("total_cost"),
                func.count(AIUsageLog.id).label("total_requests"),
            )
            .filter(AIUsageLog.user_id == user_id)
            .first()
        )

        return {
            "projects": {
                "total": total_projects,
                "active": active_projects,
                "archived": total_projects - active_projects,
            },
            "tasks": {
                "total": total_tasks,
                "completed": completed_tasks,
                "in_progress": in_progress_tasks,
                "overdue": overdue_tasks,
                "completion_rate": round(completed_tasks / total_tasks * 100, 1) if total_tasks else 0,
            },
            "ai_usage": {
                "total_tokens": ai_usage.total_tokens or 0 if ai_usage else 0,
                "total_cost": round(ai_usage.total_cost or 0, 4) if ai_usage else 0,
                "total_requests": ai_usage.total_requests or 0 if ai_usage else 0,
            },
        }

    def get_activity(self, user_id: uuid.UUID, workspace_id: uuid.UUID | None = None, limit: int = 50) -> list[dict]:
        project_query = (
            self.db.query(Project.id)
            .join(ProjectMember)
            .filter(ProjectMember.user_id == user_id)
        )
        if workspace_id:
            project_query = project_query.filter(Project.workspace_id == workspace_id)
        project_ids = [p.id for p in project_query.all()]

        if not project_ids:
            return []

        logs = (
            self.db.query(ActivityLog, User, Task)
            .join(User, ActivityLog.user_id == User.id)
            .join(Task, ActivityLog.task_id == Task.id)
            .filter(Task.project_id.in_(project_ids))
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "id": str(log.id),
                "action": log.action.value,
                "description": log.description,
                "user": {"id": str(user.id), "full_name": user.full_name},
                "task": {"id": str(task.id), "title": task.title},
                "created_at": log.created_at.isoformat(),
            }
            for log, user, task in logs
        ]
