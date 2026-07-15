from app.core.celery_app import celery_app
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()


@celery_app.task(name="app.services.email_service.send_email")
def send_email(to: str, subject: str, body: str) -> bool:
    if not settings.smtp_user:
        logger.info("Email (dev mode): to=%s subject=%s body=%s", to, subject, body)
        return True
    try:
        import smtplib
        from email.mime.text import MIMEText
        msg = MIMEText(body, "html")
        msg["Subject"] = subject
        msg["From"] = settings.email_from
        msg["To"] = to
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
        return True
    except Exception as e:
        logger.error("Failed to send email: %s", str(e))
        return False


def send_verification_email(email: str, token: str) -> None:
    link = f"{settings.frontend_url}/verify-email?token={token}"
    body = f"<p>Click <a href='{link}'>here</a> to verify your email.</p>"
    try:
        send_email.delay(email, "Verify your email - AI Workspace", body)
    except Exception:
        send_email(email, "Verify your email - AI Workspace", body)


def send_password_reset_email(email: str, token: str) -> None:
    link = f"{settings.frontend_url}/reset-password?token={token}"
    body = f"<p>Click <a href='{link}'>here</a> to reset your password. Link expires in 1 hour.</p>"
    try:
        send_email.delay(email, "Reset your password - AI Workspace", body)
    except Exception:
        send_email(email, "Reset your password - AI Workspace", body)


def send_invitation_email(email: str, org_name: str, token: str) -> None:
    link = f"{settings.frontend_url}/invitations/accept?token={token}"
    body = (
        f"<p>You've been invited to join <strong>{org_name}</strong>. "
        f"<a href='{link}'>Accept invitation</a></p>"
    )
    try:
        send_email.delay(email, f"Invitation to join {org_name} - AI Workspace", body)
    except Exception:
        send_email(email, f"Invitation to join {org_name} - AI Workspace", body)
