import uuid
from fastapi import APIRouter, Depends, Response, Request
from fastapi.responses import RedirectResponse, StreamingResponse
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config
from app.db.session import get_db
from app.auth.dependencies import get_current_user, get_current_active_user
from app.services.auth_service import AuthService
from app.services.email_service import send_verification_email, send_password_reset_email
from app.schemas import (
    RegisterRequest, LoginRequest, TokenResponse, RefreshRequest,
    VerifyEmailRequest, ForgotPasswordRequest, ResetPasswordRequest, UserResponse,
)
from app.core.config import get_settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()

oauth = OAuth()
if settings.google_client_id:
    oauth.register(
        name="google",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    user, verify_token = service.register(data.email, data.password, data.full_name)
    send_verification_email(user.email, verify_token)
    _, access_token, _ = service.login(data.email, data.password)
    response = TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )
    return response


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    service = AuthService(db)
    user, access_token, refresh_token = service.login(data.email, data.password)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 86400,
    )
    return TokenResponse(access_token=access_token, user=UserResponse.model_validate(user))


@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        AuthService(db).logout(refresh_token)
    response = Response()
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(request: Request, data: RefreshRequest | None = None, db: Session = Depends(get_db)):
    token = (data.refresh_token if data else None) or request.cookies.get("refresh_token")
    if not token:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No refresh token")
    service = AuthService(db)
    access_token, new_refresh = service.refresh_access_token(token)
    from app.models import User
    payload = __import__("app.auth.security", fromlist=["decode_token"]).decode_token(access_token)
    user = db.query(User).filter(User.id == uuid.UUID(payload["sub"])).first()
    response = TokenResponse(access_token=access_token, user=UserResponse.model_validate(user))
    return response


@router.post("/verify-email")
def verify_email(data: VerifyEmailRequest, db: Session = Depends(get_db)):
    user = AuthService(db).verify_email(data.token)
    return {"message": "Email verified", "user": UserResponse.model_validate(user)}


@router.post("/forgot-password")
def forgot_password(data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    token = AuthService(db).forgot_password(data.email)
    if token:
        send_password_reset_email(data.email, token)
    return {"message": "If the email exists, a reset link has been sent"}


@router.post("/reset-password")
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    user = AuthService(db).reset_password(data.token, data.new_password)
    return {"message": "Password reset successful", "user": UserResponse.model_validate(user)}


@router.get("/google")
async def google_login(request: Request):
    if not settings.google_client_id:
        from fastapi import HTTPException
        raise HTTPException(status_code=501, detail="Google OAuth not configured")
    redirect_uri = settings.google_redirect_uri
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/google/callback")
async def google_callback(request: Request, db: Session = Depends(get_db)):
    token = await oauth.google.authorize_access_token(request)
    user_info = token.get("userinfo", {})
    service = AuthService(db)
    user = service.get_or_create_google_user(
        google_id=user_info["sub"],
        email=user_info["email"],
        full_name=user_info.get("name", user_info["email"]),
    )
    access_token = __import__("app.auth.security", fromlist=["create_access_token"]).create_access_token(
        {"sub": str(user.id)}
    )
    refresh_token = service._create_refresh_token(user.id)
    db.commit()
    redirect = RedirectResponse(url=f"{settings.frontend_url}/auth/callback?token={access_token}")
    redirect.set_cookie("refresh_token", refresh_token, httponly=True, samesite="lax")
    return redirect


@router.get("/me", response_model=UserResponse)
def get_me(current_user=Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
