from fastapi import APIRouter

from app.config import settings as app_settings

router = APIRouter(
    prefix="/settings",
    tags=["Settings"],
)


@router.get("")
def get_settings():
    """Return safe, non-secret application settings."""

    return {
        "app_name": app_settings.app_name,
        "environment": app_settings.environment,
        "max_upload_size": app_settings.max_upload_size,
        "anomaly_email_threshold": app_settings.anomaly_email_threshold,
        "llm_provider": app_settings.llm_provider,
        "llm_model": app_settings.llm_model,
        "email_configured": bool(
            app_settings.smtp_host
            and app_settings.alert_email_from
        ),
    }