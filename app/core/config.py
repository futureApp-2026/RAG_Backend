from pydantic import field_validator
from pydantic_settings import BaseSettings
from typing import List
import json


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    UPLOAD_DIR: str = "uploads/"
    API_PREFIX: str = "/api"
    DEBUG: bool = False
    ALLOWED_HOSTS: List[str] = ["localhost"]
    ALLOWED_ORIGINS: List[str] = []
    OPENAI_API_KEY: str
    
    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    @field_validator("ALLOWED_HOSTS", "ALLOWED_ORIGINS")
    def parse_list_fields(cls, v):
        """Parse list fields from comma-separated strings or JSON."""
        if isinstance(v, str):
            try:
                # First try to parse as JSON
                return json.loads(v)
            except json.JSONDecodeError:
                # If not JSON, parse as comma-separated string
                # Split by comma, strip whitespace, filter out empty strings
                return [item.strip() for item in v.split(",") if item.strip()]
        elif isinstance(v, list):
            return v
        return []
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


# Create settings instance
settings = Settings()