"""
Application configuration settings.
"""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    """Application settings."""
    
    # Database settings - PostgreSQL only
    database_url: Optional[str] = None
    
    # PostgreSQL Database settings (required)
    postgres_user: str = "postgres"
    postgres_password: str = "password"
    postgres_server: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "user_management"
    
    # Security settings
    secret_key: str = "your-secret-key-change-in-production"
    
    # Application settings
    app_debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    model_config = ConfigDict(
        env_file=".env",
        env_prefix="APP_"
    )
    
    @property
    def async_database_url(self) -> str:
        """
        Get the PostgreSQL database URL.
        """
        if self.database_url:
            return self.database_url
        
        # Always use PostgreSQL
        return (f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}@"
                f"{self.postgres_server}:{self.postgres_port}/{self.postgres_db}")


settings = Settings()