from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application configuration. All values can be overridden
    via environment variables or a .env file (see .env.example).
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Core
    APP_NAME: str = "Atlas AI"
    ENV: str = "development"
    SECRET_KEY: str = "change-me-in-production-please"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://atlas:atlas@localhost:5432/atlas"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000"

    # LLM Provider - Groq (OpenAI-compatible chat completions API)
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # Execution
    MAX_RETRIES: int = 3
    RETRY_BASE_DELAY_SECONDS: float = 2.0
    NODE_TIMEOUT_SECONDS: int = 60

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
