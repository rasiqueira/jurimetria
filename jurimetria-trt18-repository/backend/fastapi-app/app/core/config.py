from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # App
    APP_NAME: str = "Jurimetria TRT 18 - API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = "API completa para análise preditiva de processos trabalhistas"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./jurimetria.db"
    
    # Security
    SECRET_KEY: str = "jurimetria-secret-key-super-secure-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["*"]
    
    # Stripe
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    
    # Email
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = None
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = None
    
    # ML Model
    MODEL_PATH: str = "./modelo_jurimetria_trt18.pkl"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

