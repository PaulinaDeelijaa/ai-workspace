import re
import uuid
from sqlalchemy.orm import Session
from app.models import (
    Organization, OrganizationMember, Workspace, WorkspaceMember,
    Team, TeamMember, Invitation, Project, Board, Column, User,
)
from app.models.enums import Role, InvitationStatus
from app.auth.permissions import require_org_role, require_workspace_role
from app.core.exceptions import ConflictError, NotFoundError
from app.auth.security import generate_token
from datetime import datetime, timedelta, timezone


def slugify(name: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", name.lower())
    slug = re.sub(r"[\s_]+", "-", slug).strip("-")
    return slug[:100]


class OrganizationService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user: User, name: str, description: str | None = None) -> Organization:
        base_slug = slugify(name)
        slug = base_slug
        counter = 1
        while self.db.query(Organization).filter(Organization.slug == slug).first():
            slug = f"{base_slug}-{counter}"
            counter += 1
        org = Organization(name=name, slug=slug, description=description, owner_id=user.id)
        self.db.add(org)
        self.db.flush()
        member = OrganizationMember(organization_id=org.id, user_id=user.id, role=Role.OWNER)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(org)
        return org

    def list_for_user(self, user_id: uuid.UUID) -> list[Organization]:
        return (
            self.db.query(Organization)
            .join(OrganizationMember)
            .filter(OrganizationMember.user_id == user_id)
            .all()
        )

    def get(self, org_id: uuid.UUID) -> Organization:
        org = self.db.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            raise NotFoundError("Organization")
        return org

    def update(self, user_id: uuid.UUID, org_id: uuid.UUID, **kwargs) -> Organization:
        require_org_role(self.db, user_id, org_id, Role.ADMIN)
        org = self.get(org_id)
        for key, value in kwargs.items():
            if value is not None and hasattr(org, key):
                setattr(org, key, value)
        self.db.commit()
        self.db.refresh(org)
        return org

    def delete(self, user_id: uuid.UUID, org_id: uuid.UUID) -> None:
        require_org_role(self.db, user_id, org_id, Role.OWNER)
        org = self.get(org_id)
        self.db.delete(org)
        self.db.commit()


class WorkspaceService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id: uuid.UUID, org_id: uuid.UUID, name: str, description: str | None = None) -> Workspace:
        require_org_role(self.db, user_id, org_id, Role.ADMIN)
        slug = slugify(name)
        ws = Workspace(name=name, slug=slug, description=description, organization_id=org_id)
        self.db.add(ws)
        self.db.flush()
        member = WorkspaceMember(workspace_id=ws.id, user_id=user_id, role=Role.ADMIN)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(ws)
        return ws

    def list_for_user(self, user_id: uuid.UUID, org_id: uuid.UUID | None = None) -> list[Workspace]:
        query = (
            self.db.query(Workspace)
            .join(WorkspaceMember)
            .filter(WorkspaceMember.user_id == user_id)
        )
        if org_id:
            query = query.filter(Workspace.organization_id == org_id)
        return query.all()

    def get(self, workspace_id: uuid.UUID) -> Workspace:
        ws = self.db.query(Workspace).filter(Workspace.id == workspace_id).first()
        if not ws:
            raise NotFoundError("Workspace")
        return ws

    def update(self, user_id: uuid.UUID, workspace_id: uuid.UUID, **kwargs) -> Workspace:
        require_workspace_role(self.db, user_id, workspace_id, Role.ADMIN)
        ws = self.get(workspace_id)
        for key, value in kwargs.items():
            if value is not None and hasattr(ws, key):
                setattr(ws, key, value)
        self.db.commit()
        self.db.refresh(ws)
        return ws

    def delete(self, user_id: uuid.UUID, workspace_id: uuid.UUID) -> None:
        require_workspace_role(self.db, user_id, workspace_id, Role.OWNER)
        ws = self.get(workspace_id)
        self.db.delete(ws)
        self.db.commit()


class TeamService:
    def __init__(self, db: Session):
        self.db = db

    def create(self, user_id: uuid.UUID, workspace_id: uuid.UUID, name: str, description: str | None = None) -> Team:
        require_workspace_role(self.db, user_id, workspace_id, Role.ADMIN)
        team = Team(name=name, description=description, workspace_id=workspace_id)
        self.db.add(team)
        self.db.flush()
        member = TeamMember(team_id=team.id, user_id=user_id, role=Role.ADMIN)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(team)
        return team

    def list_by_workspace(self, workspace_id: uuid.UUID) -> list[Team]:
        return self.db.query(Team).filter(Team.workspace_id == workspace_id).all()

    def add_member(self, user_id: uuid.UUID, team_id: uuid.UUID, member_user_id: uuid.UUID) -> TeamMember:
        team = self.db.query(Team).filter(Team.id == team_id).first()
        if not team:
            raise NotFoundError("Team")
        require_workspace_role(self.db, user_id, team.workspace_id, Role.ADMIN)
        existing = self.db.query(TeamMember).filter(
            TeamMember.team_id == team_id, TeamMember.user_id == member_user_id
        ).first()
        if existing:
            raise ConflictError("User is already a team member")
        member = TeamMember(team_id=team_id, user_id=member_user_id)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    def remove_member(self, user_id: uuid.UUID, team_id: uuid.UUID, member_user_id: uuid.UUID) -> None:
        team = self.db.query(Team).filter(Team.id == team_id).first()
        if not team:
            raise NotFoundError("Team")
        require_workspace_role(self.db, user_id, team.workspace_id, Role.ADMIN)
        member = self.db.query(TeamMember).filter(
            TeamMember.team_id == team_id, TeamMember.user_id == member_user_id
        ).first()
        if not member:
            raise NotFoundError("Team member")
        self.db.delete(member)
        self.db.commit()


class InvitationService:
    def __init__(self, db: Session):
        self.db = db

    def create(
        self, user_id: uuid.UUID, email: str, org_id: uuid.UUID,
        workspace_id: uuid.UUID | None = None, role: Role = Role.MEMBER,
    ) -> Invitation:
        require_org_role(self.db, user_id, org_id, Role.ADMIN)
        existing = self.db.query(Invitation).filter(
            Invitation.email == email,
            Invitation.organization_id == org_id,
            Invitation.status == InvitationStatus.PENDING,
        ).first()
        if existing:
            raise ConflictError("Invitation already pending for this email")
        invitation = Invitation(
            email=email,
            organization_id=org_id,
            workspace_id=workspace_id,
            role=role,
            token=generate_token(),
            invited_by_id=user_id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        self.db.add(invitation)
        self.db.commit()
        self.db.refresh(invitation)
        return invitation

    def accept(self, user: User, invitation_id: uuid.UUID) -> Invitation:
        invitation = self.db.query(Invitation).filter(Invitation.id == invitation_id).first()
        if not invitation:
            raise NotFoundError("Invitation")
        if invitation.status != InvitationStatus.PENDING:
            raise ConflictError("Invitation is no longer valid")
        if invitation.expires_at < datetime.now(timezone.utc):
            invitation.status = InvitationStatus.EXPIRED
            self.db.commit()
            raise ConflictError("Invitation has expired")
        if invitation.email != user.email:
            raise ConflictError("Invitation email does not match")
        org_member = OrganizationMember(
            organization_id=invitation.organization_id,
            user_id=user.id,
            role=invitation.role,
        )
        self.db.add(org_member)
        if invitation.workspace_id:
            ws_member = WorkspaceMember(
                workspace_id=invitation.workspace_id,
                user_id=user.id,
                role=invitation.role,
            )
            self.db.add(ws_member)
        invitation.status = InvitationStatus.ACCEPTED
        self.db.commit()
        self.db.refresh(invitation)
        return invitation

    def revoke(self, user_id: uuid.UUID, invitation_id: uuid.UUID) -> None:
        invitation = self.db.query(Invitation).filter(Invitation.id == invitation_id).first()
        if not invitation:
            raise NotFoundError("Invitation")
        require_org_role(self.db, user_id, invitation.organization_id, Role.ADMIN)
        invitation.status = InvitationStatus.REVOKED
        self.db.commit()
