import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.dependencies import get_current_active_user, get_current_superuser
from app.services.dashboard_service import DashboardService
from app.services.admin_service import AdminService
from app.schemas import UserResponse, OrganizationResponse, AdminUserUpdate
from app.models import User

router = APIRouter(tags=["Dashboard & Admin"])


@router.get("/dashboard/overview")
def dashboard_overview(
    workspace_id: uuid.UUID | None = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return DashboardService(db).get_overview(current_user.id, workspace_id)


@router.get("/dashboard/activity")
def dashboard_activity(
    workspace_id: uuid.UUID | None = None,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return {"data": DashboardService(db).get_activity(current_user.id, workspace_id, limit)}


@router.get("/admin/users")
def admin_list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str | None = None,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db),
):
    users, total = AdminService(db).list_users(page, per_page, search)
    return {
        "data": [UserResponse.model_validate(u) for u in users],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.patch("/admin/users/{user_id}", response_model=UserResponse)
def admin_update_user(
    user_id: uuid.UUID,
    data: AdminUserUpdate,
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db),
):
    return AdminService(db).update_user(user_id, **data.model_dump(exclude_unset=True))


@router.get("/admin/organizations")
def admin_list_organizations(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db),
):
    orgs, total = AdminService(db).list_organizations(page, per_page)
    return {
        "data": [OrganizationResponse.model_validate(o) for o in orgs],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.get("/admin/ai-usage")
def admin_ai_usage(
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db),
):
    return AdminService(db).get_ai_usage_stats()


@router.get("/admin/logs")
def admin_logs(
    current_user: User = Depends(get_current_superuser),
    db: Session = Depends(get_db),
):
    import logging
    return {
        "message": "System logs available via container logging (docker logs)",
        "log_level": logging.getLogger().level,
    }
