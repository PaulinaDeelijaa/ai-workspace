import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.dependencies import get_current_active_user
from app.services.organization_service import OrganizationService, WorkspaceService, TeamService, InvitationService
from app.services.email_service import send_invitation_email
from app.schemas import (
    OrganizationCreate, OrganizationUpdate, OrganizationResponse,
    WorkspaceCreate, WorkspaceUpdate, WorkspaceResponse,
    TeamCreate, TeamMemberAdd, TeamResponse,
    InvitationCreate, InvitationResponse,
)
from app.models import User

router = APIRouter(tags=["Organizations & Workspaces"])


@router.get("/organizations", response_model=list[OrganizationResponse])
def list_organizations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return OrganizationService(db).list_for_user(current_user.id)


@router.post("/organizations", response_model=OrganizationResponse, status_code=201)
def create_organization(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return OrganizationService(db).create(current_user, data.name, data.description)


@router.get("/organizations/{org_id}", response_model=OrganizationResponse)
def get_organization(
    org_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return OrganizationService(db).get(org_id)


@router.patch("/organizations/{org_id}", response_model=OrganizationResponse)
def update_organization(
    org_id: uuid.UUID,
    data: OrganizationUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return OrganizationService(db).update(
        current_user.id, org_id, **data.model_dump(exclude_unset=True)
    )


@router.delete("/organizations/{org_id}", status_code=204)
def delete_organization(
    org_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    OrganizationService(db).delete(current_user.id, org_id)


@router.get("/workspaces", response_model=list[WorkspaceResponse])
def list_workspaces(
    organization_id: uuid.UUID | None = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return WorkspaceService(db).list_for_user(current_user.id, organization_id)


@router.post("/workspaces", response_model=WorkspaceResponse, status_code=201)
def create_workspace(
    data: WorkspaceCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return WorkspaceService(db).create(
        current_user.id, data.organization_id, data.name, data.description
    )


@router.patch("/workspaces/{workspace_id}", response_model=WorkspaceResponse)
def update_workspace(
    workspace_id: uuid.UUID,
    data: WorkspaceUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return WorkspaceService(db).update(
        current_user.id, workspace_id, **data.model_dump(exclude_unset=True)
    )


@router.delete("/workspaces/{workspace_id}", status_code=204)
def delete_workspace(
    workspace_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    WorkspaceService(db).delete(current_user.id, workspace_id)


@router.get("/teams", response_model=list[TeamResponse])
def list_teams(
    workspace_id: uuid.UUID = Query(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return TeamService(db).list_by_workspace(workspace_id)


@router.post("/teams", response_model=TeamResponse, status_code=201)
def create_team(
    data: TeamCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return TeamService(db).create(
        current_user.id, data.workspace_id, data.name, data.description
    )


@router.post("/teams/{team_id}/members", status_code=201)
def add_team_member(
    team_id: uuid.UUID,
    data: TeamMemberAdd,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    member = TeamService(db).add_member(current_user.id, team_id, data.user_id)
    return {"message": "Member added", "id": str(member.id)}


@router.delete("/teams/{team_id}/members/{user_id}", status_code=204)
def remove_team_member(
    team_id: uuid.UUID,
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    TeamService(db).remove_member(current_user.id, team_id, user_id)


@router.post("/invitations", response_model=InvitationResponse, status_code=201)
def create_invitation(
    data: InvitationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    invitation = InvitationService(db).create(
        current_user.id, data.email, data.organization_id, data.workspace_id, data.role
    )
    org = OrganizationService(db).get(data.organization_id)
    send_invitation_email(data.email, org.name, invitation.token)
    return invitation


@router.post("/invitations/{invitation_id}/accept", response_model=InvitationResponse)
def accept_invitation(
    invitation_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    return InvitationService(db).accept(current_user, invitation_id)


@router.delete("/invitations/{invitation_id}", status_code=204)
def revoke_invitation(
    invitation_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    InvitationService(db).revoke(current_user.id, invitation_id)
