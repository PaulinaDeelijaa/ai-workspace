from datetime import datetime, timezone
import uuid
from sqlalchemy.orm import Session
from app.models import (
    User, RefreshToken, EmailVerificationToken, PasswordResetToken,
)
from app.auth.security import (
    hash_password, verify_password, create_access_token,
    create_refresh_token_value, generate_token,
    get_refresh_token_expiry, get_verification_token_expiry, get_reset_token_expiry,
)
from app.core.exceptions import ConflictError, UnauthorizedError, NotFoundError
from app.core.logging import logger


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, email: str, password: str, full_name: str) -> tuple[User, str]:
        if self.db.query(User).filter(User.email == email).first():
            raise ConflictError("Email already registered")
        user = User(
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
        )
        self.db.add(user)
        self.db.flush()
        token = self._create_verification_token(user.id)
        self.db.commit()
        self.db.refresh(user)
        return user, token

    def login(self, email: str, password: str) -> tuple[User, str, str]:
        user = self.db.query(User).filter(User.email == email).first()
        if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("Account is suspended")
        access_token = create_access_token({"sub": str(user.id)})
        refresh_token = self._create_refresh_token(user.id)
        self.db.commit()
        return user, access_token, refresh_token

    def refresh_access_token(self, refresh_token_value: str) -> tuple[str, str]:
        token = (
            self.db.query(RefreshToken)
            .filter(
                RefreshToken.token == refresh_token_value,
                RefreshToken.is_revoked == False,
            )
            .first()
        )
        if not token or token.expires_at < datetime.now(timezone.utc):
            raise UnauthorizedError("Invalid or expired refresh token")
        user = self.db.query(User).filter(User.id == token.user_id).first()
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or inactive")
        token.is_revoked = True
        access_token = create_access_token({"sub": str(user.id)})
        new_refresh = self._create_refresh_token(user.id)
        self.db.commit()
        return access_token, new_refresh

    def logout(self, refresh_token_value: str) -> None:
        token = self.db.query(RefreshToken).filter(RefreshToken.token == refresh_token_value).first()
        if token:
            token.is_revoked = True
            self.db.commit()

    def verify_email(self, token_value: str) -> User:
        token = (
            self.db.query(EmailVerificationToken)
            .filter(EmailVerificationToken.token == token_value, EmailVerificationToken.used == False)
            .first()
        )
        if not token or token.expires_at < datetime.now(timezone.utc):
            raise UnauthorizedError("Invalid or expired verification token")
        user = self.db.query(User).filter(User.id == token.user_id).first()
        if not user:
            raise NotFoundError("User")
        user.is_verified = True
        token.used = True
        self.db.commit()
        return user

    def forgot_password(self, email: str) -> str | None:
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            return None
        token_value = generate_token()
        token = PasswordResetToken(
            token=token_value,
            user_id=user.id,
            expires_at=get_reset_token_expiry(),
        )
        self.db.add(token)
        self.db.commit()
        return token_value

    def reset_password(self, token_value: str, new_password: str) -> User:
        token = (
            self.db.query(PasswordResetToken)
            .filter(PasswordResetToken.token == token_value, PasswordResetToken.used == False)
            .first()
        )
        if not token or token.expires_at < datetime.now(timezone.utc):
            raise UnauthorizedError("Invalid or expired reset token")
        user = self.db.query(User).filter(User.id == token.user_id).first()
        if not user:
            raise NotFoundError("User")
        user.hashed_password = hash_password(new_password)
        token.used = True
        self.db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update({"is_revoked": True})
        self.db.commit()
        return user

    def get_or_create_google_user(self, google_id: str, email: str, full_name: str) -> User:
        user = self.db.query(User).filter(
            (User.google_id == google_id) | (User.email == email)
        ).first()
        if user:
            if not user.google_id:
                user.google_id = google_id
            user.is_verified = True
            self.db.commit()
            return user
        user = User(
            email=email,
            full_name=full_name,
            google_id=google_id,
            is_verified=True,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def _create_refresh_token(self, user_id: uuid.UUID) -> str:
        token_value = create_refresh_token_value()
        token = RefreshToken(
            token=token_value,
            user_id=user_id,
            expires_at=get_refresh_token_expiry(),
        )
        self.db.add(token)
        return token_value

    def _create_verification_token(self, user_id: uuid.UUID) -> str:
        token_value = generate_token()
        token = EmailVerificationToken(
            token=token_value,
            user_id=user_id,
            expires_at=get_verification_token_expiry(),
        )
        self.db.add(token)
        return token_value
