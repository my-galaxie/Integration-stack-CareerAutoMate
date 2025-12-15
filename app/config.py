import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from cryptography.fernet import Fernet


class Settings(BaseSettings):
    # Supabase
    supabase_url: str
    supabase_key: str
    
    # JWT
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    
    # GitHub OAuth
    github_client_id: str
    github_client_secret: str
    github_redirect_uri: str = "http://localhost:8000/v1/integrations/github/callback"
    
    # Encryption
    encryption_key: str
    
    # Frontend URL for redirects
    frontend_url: str = "http://localhost:3000"
    
    # Dev mode
    dev_mode: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


def get_fernet() -> Fernet:
    """Get Fernet instance for encryption/decryption."""
    settings = get_settings()
    return Fernet(settings.encryption_key.encode())
