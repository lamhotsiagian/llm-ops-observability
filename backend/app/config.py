import logging
from pathlib import Path

from loguru import logger
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent

LOGS_DIR = BASE_DIR / "logs"
if not LOGS_DIR.exists():
    LOGS_DIR.mkdir()

logging.basicConfig(
    level=logging.INFO,  # For displaying the default model calling logs
)

logger.add(
    sink=LOGS_DIR / "api_{time:YYYYMMDD}.log",
    level="INFO",
    rotation="00:00",
    retention="7 days",
    compression="zip",
)


class Settings(BaseSettings):
    api_key: str = Field(default="", alias="OPENAI_API_KEY")
    tavily_api_key: str = Field(default="")
    model_provider: str = Field(default="ollama")
    model_names: list[str] = Field(default=["llama3.2"])
    model_base_url: str | None = Field(default="http://localhost:11434")
    embeddings_model_name: str = Field(default="nomic-embed-text")
    embeddings_base_url: str | None = Field(default="http://localhost:11434")
    token_bearer_url: str
    jwt_secret: str
    jwt_algorithm: str
    access_token_expiry_mins: int
    refresh_token_expiry_days: int
    postgres_host: str
    postgres_port: int
    postgres_user: str
    postgres_password: str
    postgres_database: str
    pgvector_collection_name: str
    
    # Langfuse Observability Settings
    langfuse_public_key: str = Field(default="", alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(default="", alias="LANGFUSE_SECRET_KEY")
    langfuse_host: str = Field(default="https://us.cloud.langfuse.com", alias="LANGFUSE_HOST")

    # OpenLLMetry / Traceloop Settings (OpenTelemetry Portability)
    openllmetry_enabled: bool = Field(default=True, alias="OPENLLMETRY_ENABLED")
    traceloop_api_key: str = Field(default="", alias="TRACELOOP_API_KEY")
    traceloop_base_url: str = Field(default="https://api.traceloop.com", alias="TRACELOOP_BASE_URL")
    otel_exporter_otlp_endpoint: str = Field(default="", alias="OTEL_EXPORTER_OTLP_ENDPOINT")

    # DeepEval Settings (Evaluation Framework)
    deepeval_threshold: float = Field(default=0.7, alias="DEEPEVAL_THRESHOLD")
    deepeval_telemetry_opt_out: bool = Field(default=True, alias="DEEPEVAL_TELEMETRY_OPT_OUT")

    # Demo data: seed multiple users on startup when the DB is empty.
    seed_demo_data: bool = Field(default=True)

    @property
    def database_uri(self) -> str:
        """Generate PostgreSQL connection string for sqlalchemy."""
        return f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_database}"

    @property
    def checkpointer_uri(self) -> str:
        """Generate PostgreSQL connection string for checkpointer."""
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_database}?sslmode=disable"

    @property
    def pgvector_connection(self) -> str:
        """Generate PostgreSQL connection string for PGVector."""
        return f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_database}"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="allow")


settings = Settings()  # type: ignore
