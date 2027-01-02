from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    admin_token: str = ""
    allow_unauthenticated_admin: bool = False
    database_path: str = "storage/support.sqlite3"
    chroma_path: str = "storage/chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    enable_sentence_transformers: bool = False
    api_base_url: str = "http://127.0.0.1:8000"

    @property
    def db_path(self) -> Path:
        path = Path(self.database_path)
        return path if path.is_absolute() else ROOT / path

    @property
    def vector_path(self) -> Path:
        path = Path(self.chroma_path)
        return path if path.is_absolute() else ROOT / path

    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
