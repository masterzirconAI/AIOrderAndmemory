from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MIE_", env_file=".env", extra="ignore")

    env: str = "development"
    app_name: str = "ZirconAI MIE"
    api_prefix: str = "/api/v1"
    max_request_tokens: int = 8_000
    default_max_cost_eur: float = 0.25
    enable_paid_providers: bool = False
    log_level: str = "INFO"
    deployment_mode: str = "hybrid"
    redis_url: str | None = None

    supabase_project_ref: str | None = Field(
        default=None, validation_alias="SUPABASE_PROJECT_REF"
    )
    supabase_url: str | None = Field(default=None, validation_alias="SUPABASE_URL")
    supabase_publishable_key: SecretStr | None = Field(
        default=None, validation_alias="SUPABASE_PUBLISHABLE_KEY"
    )
    supabase_request_timeout_seconds: int = Field(
        default=15, validation_alias="SUPABASE_REQUEST_TIMEOUT_SECONDS", ge=1, le=120
    )

    @property
    def supabase_configured(self) -> bool:
        key = (
            self.supabase_publishable_key.get_secret_value().strip()
            if self.supabase_publishable_key is not None
            else ""
        )
        return bool((self.supabase_url or "").strip() and key)


settings = Settings()
