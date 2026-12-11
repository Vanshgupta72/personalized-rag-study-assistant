from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Central application configuration.

    Values are loaded from environment variables and .env.
    """

    APP_NAME: str = "Personalized RAG Study Assistant"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str

    # Require a sufficiently long secret and reject example placeholders.
    JWT_SECRET: str = Field(min_length=32)
    JWT_EXPIRE_MINUTES: int = Field(default=60, ge=1, le=1440)

    VECTOR_DB_PATH: str = "./data/vector_db"

    LLM_API_KEY: str = ""
    LLM_API_URL: str = "https://api.openai.com/v1/responses"
    LLM_MODEL: str = "gpt-5.6-luna"

    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:1.5b-instruct"
    OLLAMA_TIMEOUT: float = 180.0

    @field_validator("JWT_SECRET")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        # Remove accidental surrounding whitespace before signing tokens.
        value = value.strip()
        if len(value) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 non-whitespace characters.")
        if value.lower().startswith(("change-this", "replace-with", "your-secret")):
            raise ValueError("JWT_SECRET is still an example placeholder; generate a unique secret.")
        return value

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
