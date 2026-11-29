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


settings = Settings()
