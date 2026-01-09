"""Configuration management for Doc2Deal backend."""
import os
from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App settings
    app_name: str = "Doc2Deal"
    debug: bool = False
    
    # Supabase
    supabase_url: str = ""
    supabase_key: str = ""
    
    # Cerebras API keys (comma-separated for load balancing)
    cerebras_api_keys: str = ""
    cerebras_model: str = "qwen-3-235b-a22b-instruct-2507"
    cerebras_max_tokens: int = 65536
    
    # File upload limits
    max_file_size_mb: int = 50
    
    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:3001"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024
    
    @property
    def cerebras_keys_list(self) -> List[str]:
        """Get list of Cerebras API keys for load balancing."""
        if not self.cerebras_api_keys:
            return []
        return [k.strip() for k in self.cerebras_api_keys.split(",") if k.strip()]
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get list of allowed CORS origins."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
