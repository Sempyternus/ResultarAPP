from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

# backend/resultarapp/config.py -> raíz del repo
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    """Configuración desde variables de entorno o `.env` de la raíz (no versionado)."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    postgres_host: str = "127.0.0.1"
    postgres_port: int = 5435
    postgres_db: str = "resultarapp"
    postgres_user: str = "resultarapp"
    postgres_password: SecretStr = SecretStr("")

    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )
