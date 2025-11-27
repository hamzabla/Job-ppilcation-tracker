# app/config.py - Centralized configuration
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings and configuration"""
    
    # App Info
    app_name: str = "Job Application Tracker API"
    app_version: str = "1.0.0"
    app_description: str = "API for tracking job applications and contacts"
    
    # Database
    database_url: str = "sqlite:///./job_tracker.db"
    
    # CORS - Changed from list to str, we'll parse it
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    # API
    api_v1_prefix: str = "/api/v1"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins string into list"""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()