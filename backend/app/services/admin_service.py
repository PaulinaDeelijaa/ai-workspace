import uuid
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models import User, Organization, AIUsageLog
from app.core.exceptions import NotFoundError


class AdminService:
    def __init__(self, db: Session):
        self.db = db

    def list_users(self, page: int = 1, per_page: int = 20, search: str | None = None) -> tuple[list[User], int]:
        query = self.db.query(User)
        if search:
            query = query.filter(
                (User.email.ilike(f"%{search}%")) | (User.full_name.ilike(f"%{search}%"))
            )
        total = query.count()
        users = query.order_by(User.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        return users, total

    def update_user(self, user_id: uuid.UUID, **kwargs) -> User:
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundError("User")
        for key, value in kwargs.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def list_organizations(self, page: int = 1, per_page: int = 20) -> tuple[list[Organization], int]:
        query = self.db.query(Organization)
        total = query.count()
        orgs = query.order_by(Organization.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        return orgs, total

    def get_ai_usage_stats(self) -> dict:
        stats = (
            self.db.query(
                func.sum(AIUsageLog.total_tokens).label("total_tokens"),
                func.sum(AIUsageLog.estimated_cost).label("total_cost"),
                func.count(AIUsageLog.id).label("total_requests"),
                func.count(func.distinct(AIUsageLog.user_id)).label("unique_users"),
            )
            .first()
        )
        by_model = (
            self.db.query(
                AIUsageLog.model,
                func.sum(AIUsageLog.total_tokens).label("tokens"),
                func.count(AIUsageLog.id).label("requests"),
            )
            .group_by(AIUsageLog.model)
            .all()
        )
        return {
            "total_tokens": stats.total_tokens or 0,
            "total_cost": round(stats.total_cost or 0, 4),
            "total_requests": stats.total_requests or 0,
            "unique_users": stats.unique_users or 0,
            "by_model": [
                {"model": m.model, "tokens": m.tokens, "requests": m.requests}
                for m in by_model
            ],
        }
