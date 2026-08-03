from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RAG Resume Optimizer"
    app_env: str = "local"
    database_url: str = "sqlite:///./resume_rag.db"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60 * 24
    chroma_persist_dir: str = ".chroma"
    chroma_collection: str = "resume_knowledge"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    chat_model: str = "gpt-4.1-mini"
    embedding_model: str = "text-embedding-3-small"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
