from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "InsightForge"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = (
        "sqlite:///./insightforge.db"
    )
    REDIS_URL: str = "redis://localhost:6379/0"
    ASYNC_ANALYSIS: bool = False

    LLM_PROVIDER: str = "none"
    LLM_API_KEY: str | None = None
    LLM_MODEL: str = "gpt-4o-mini"

    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None

    ALERT_EMAIL_FROM: str | None = None
    ALERT_EMAIL_TO: str | None = None

    MAX_UPLOAD_SIZE: int = (
        25 * 1024 * 1024
    )

    ANOMALY_EMAIL_THRESHOLD: str = "high"

    CORS_ORIGINS: str = (
        "http://localhost:5173"
    )
    ALLOWED_HOSTS: str = "localhost,127.0.0.1,testserver,backend"

    UPLOAD_DIR: str = "./storage"
    REPORT_DIRECTORY: str = "./storage/reports"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        return [
            item.strip()
            for item in self.CORS_ORIGINS.split(",")
            if item.strip()
        ]

    @property
    def allowed_hosts(self) -> list[str]:
        return [
            item.strip()
            for item in self.ALLOWED_HOSTS.split(",")
            if item.strip()
        ]

    # Compatibility properties keep the configuration boundary consistent for services.
    @property
    def llm_provider(self): return self.LLM_PROVIDER
    @property
    def llm_api_key(self): return self.LLM_API_KEY
    @property
    def llm_model(self): return self.LLM_MODEL
    @property
    def smtp_host(self): return self.SMTP_HOST
    @property
    def smtp_port(self): return self.SMTP_PORT
    @property
    def smtp_username(self): return self.SMTP_USERNAME
    @property
    def smtp_password(self): return self.SMTP_PASSWORD
    @property
    def alert_email_from(self): return self.ALERT_EMAIL_FROM
    @property
    def alert_email_to(self): return self.ALERT_EMAIL_TO
    @property
    def anomaly_email_threshold(self): return self.ANOMALY_EMAIL_THRESHOLD
    @property
    def report_directory(self): return self.REPORT_DIRECTORY
    @property
    def app_name(self): return self.APP_NAME
    @property
    def environment(self): return self.ENVIRONMENT
    @property
    def max_upload_size(self): return self.MAX_UPLOAD_SIZE


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
