"""
Uygulama Yapılandırması
Çevre değişkenleri ve ayarlar
"""

import os
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Uygulama ayarları"""
    
    # Uygulama
    app_name: str = Field(default="El Chedo Production Assistant")
    app_version: str = Field(default="1.0.0")
    debug: bool = Field(default=False)
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    
    # Google Cloud
    google_cloud_project: Optional[str] = Field(default=None)
    google_application_credentials: Optional[str] = Field(default=None)
    google_gemini_api_key: Optional[str] = Field(default=None)
    
    # Gmail
    gmail_client_id: Optional[str] = Field(default=None)
    gmail_client_secret: Optional[str] = Field(default=None)
    gmail_redirect_uri: str = Field(default="http://localhost:8000/auth/callback")
    
    # Veritabanı
    database_url: str = Field(default="sqlite:///./el_chedo.db")
    redis_url: str = Field(default="redis://localhost:6379/0")
    
    # Twilio (SMS ve Sesli)
    twilio_account_sid: Optional[str] = Field(default=None)
    twilio_auth_token: Optional[str] = Field(default=None)
    twilio_phone_number: Optional[str] = Field(default=None)
    default_phone_number: Optional[str] = Field(default=None)
    
    # Telegram
    telegram_bot_token: Optional[str] = Field(default=None)
    default_telegram_chat_id: Optional[str] = Field(default=None)
    
    # Slack
    slack_bot_token: Optional[str] = Field(default=None)
    default_slack_channel: str = Field(default="#general")
    
    # Güvenlik
    secret_key: str = Field(default="your-secret-key-here-change-in-production")
    jwt_secret_key: str = Field(default="your-jwt-secret-key")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)
    
    # Zaman Ayarları
    timezone: str = Field(default="Europe/Istanbul")
    business_start_hour: int = Field(default=9)
    business_end_hour: int = Field(default=18)
    weekend_working: bool = Field(default=False)
    
    # Dil Ayarları
    default_language: str = Field(default="tr")
    tts_language: str = Field(default="tr")
    
    # CORS
    cors_origins: List[str] = Field(default=["*"])
    cors_credentials: bool = Field(default=True)
    cors_methods: List[str] = Field(default=["*"])
    cors_headers: List[str] = Field(default=["*"])
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()