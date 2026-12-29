from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "VideoMind AI"
    app_env: str = "local"
    default_language: str = "zh-CN"
    log_level: str = "INFO"

    api_v1_prefix: str = "/api/v1"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    backend_cors_origins: str = "http://localhost:3000"

    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 10080

    auth_mode: str = "demo"
    invite_only: bool = False
    preview_read_only: bool = False
    in_process_worker: bool = False
    invited_user_ids: str = ""

    @property
    def invited_subjects(self) -> frozenset[str]:
        return frozenset(item.strip() for item in self.invited_user_ids.split(",") if item.strip())

    supabase_url: str = ""
    supabase_anon_key: str = ""
    file_storage_backend: str = "local"
    supabase_storage_service_key: str = ""
    supabase_storage_bucket: str = "videomind-private"

    database_url: str = "postgresql+psycopg://videomind:videomind_dev_password@postgres:5432/videomind"
    database_transaction_pooler: bool = False
    auto_create_database_tables: bool = True

    vector_store_backend: str = "chroma"
    chroma_mode: str = "embedded"
    chroma_persist_dir: str = "/app/storage/chroma"
    chroma_host: str = "chroma"
    chroma_port: int = 8000
    chroma_collection: str = "videomind_videos"

    demo_user_email: str = "demo@videomind.ai"
    demo_user_password_hash: str = "phase2-demo-user"

    llm_provider: str = "deepseek"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-flash"

    deepseek_api_key: str = ""
    user_api_key_encryption_key: str = ""

    embedding_provider: str = "local_hash"
    embedding_dimensions: int = 384
    embedding_model: str = "BAAI/bge-small-zh-v1.5"

    asr_provider: str = "disabled"
    openai_api_key: str = ""
    openai_whisper_model: str = "whisper-1"
    local_whisper_model: str = "base"
    local_whisper_device: str = "cpu"
    local_whisper_compute_type: str = "int8"
    recover_interrupted_tasks_on_startup: bool = True
    max_active_video_tasks_per_user: int = Field(default=2, ge=1, le=100)
    max_chat_requests_per_minute: int = Field(default=20, ge=1, le=1000)
    max_video_task_requests_per_minute: int = Field(default=10, ge=1, le=1000)

    max_ingress_requests_per_peer_per_minute: int = Field(default=300, ge=1)
    max_ingress_requests_per_minute: int = Field(default=3000, ge=1)

    video_storage_dir: str = "/app/storage/videos"
    audio_storage_dir: str = "/app/storage/audio"
    transcript_storage_dir: str = "/app/storage/transcripts"
    note_storage_dir: str = "/app/storage/notes"
    max_upload_mb: int = 1024
    max_user_upload_mb: int = Field(default=5120, ge=1)
    max_user_storage_mb: int = Field(default=10240, ge=1)
    max_media_stage_mb: int = Field(default=2048, ge=1)
    min_media_free_space_mb: int = Field(default=1024, ge=0)
    media_reservation_dir: str = ""
    video_download_timeout_seconds: int = 1800
    audio_extraction_timeout_seconds: int = 900
    video_cookie_file: str = ""
    video_http_proxy: str = ""
    video_user_agent: str = (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def uses_supabase_auth(self) -> bool:
        mode = self.auth_mode.lower()
        if mode == "supabase":
            return True
        if mode == "demo" and not self.is_production:
            return False
        raise RuntimeError("AUTH_MODE 必须为 supabase；demo 仅允许在非生产环境使用")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
