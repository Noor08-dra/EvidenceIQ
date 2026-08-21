import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration and environment settings."""

    # Server Settings
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    ENVIRONMENT: str = "development"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Supabase Configuration
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""
    EVIDENCE_BUCKET: str = "evidence"

    # Evidence Upload Validation
    MAX_EVIDENCE_FILE_SIZE_MB: int = 15
    ALLOWED_EVIDENCE_EXTENSIONS: str = "png,jpg,jpeg,webp,pdf,doc,docx,txt,csv,json,eml"
    ALLOWED_EVIDENCE_MIME_TYPES: str = (
        "image/png,image/jpeg,image/webp,application/pdf,application/msword,"
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document,"
        "text/plain,text/csv,application/json,message/rfc822"
    )

    # AI Integration
    ANTHROPIC_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.6-flash"

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )

    @property
    def cors_origins(self) -> List[str]:
        """Parse comma-separated allowed origins into a list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]

    @property
    def is_supabase_configured(self) -> bool:
        """Check if essential Supabase credentials are provided."""
        return bool(self.SUPABASE_URL and (self.SUPABASE_ANON_KEY or self.SUPABASE_SERVICE_ROLE_KEY))

    @property
    def max_evidence_file_size_bytes(self) -> int:
        """Maximum allowed evidence file size in bytes."""
        return max(self.MAX_EVIDENCE_FILE_SIZE_MB, 1) * 1024 * 1024

    @property
    def allowed_evidence_extensions(self) -> set[str]:
        """Allowed file extensions for evidence uploads."""
        return {
            ext.strip().lower()
            for ext in self.ALLOWED_EVIDENCE_EXTENSIONS.split(",")
            if ext.strip()
        }

    @property
    def allowed_evidence_mime_types(self) -> set[str]:
        """Allowed MIME content types for evidence uploads."""
        return {
            mime.strip().lower()
            for mime in self.ALLOWED_EVIDENCE_MIME_TYPES.split(",")
            if mime.strip()
        }


settings = Settings()
