import uuid
from sqlalchemy.orm import Session
from app.models import OrganizationMember, WorkspaceMember, Role
from app.models.enums import Role as RoleEnum
from app.core.exceptions import ForbiddenError, NotFoundError


ROLE_HIERARCHY = {
    RoleEnum.OWNER: 3,
    RoleEnum.ADMIN: 2,
    RoleEnum.MEMBER: 1,
}


def has_min_role(user_role: RoleEnum, required_role: RoleEnum) -> bool:
    return ROLE_HIERARCHY.get(user_role, 0) >= ROLE_HIERARCHY.get(required_role, 0)


def get_org_membership(db: Session, user_id: uuid.UUID, org_id: uuid.UUID) -> OrganizationMember:
    membership = (
        db.query(OrganizationMember)
        .filter(
            OrganizationMember.user_id == user_id,
            OrganizationMember.organization_id == org_id,
        )
        .first()
    )
    if not membership:
        raise ForbiddenError("Not a member of this organization")
    return membership


def get_workspace_membership(db: Session, user_id: uuid.UUID, workspace_id: uuid.UUID) -> WorkspaceMember:
    membership = (
        db.query(WorkspaceMember)
        .filter(
            WorkspaceMember.user_id == user_id,
            WorkspaceMember.workspace_id == workspace_id,
        )
        .first()
    )
    if not membership:
        raise ForbiddenError("Not a member of this workspace")
    return membership


def require_org_role(db: Session, user_id: uuid.UUID, org_id: uuid.UUID, min_role: RoleEnum) -> OrganizationMember:
    membership = get_org_membership(db, user_id, org_id)
    if not has_min_role(membership.role, min_role):
        raise ForbiddenError(f"Requires {min_role.value} role or higher")
    return membership


def require_workspace_role(db: Session, user_id: uuid.UUID, workspace_id: uuid.UUID, min_role: RoleEnum) -> WorkspaceMember:
    membership = get_workspace_membership(db, user_id, workspace_id)
    if not has_min_role(membership.role, min_role):
        raise ForbiddenError(f"Requires {min_role.value} role or higher")
    return membership
