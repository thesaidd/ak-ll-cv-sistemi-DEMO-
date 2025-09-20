"""
Veritabanı bağlantısı ve konfigürasyonu
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    """Uygulama ayarları"""
    database_url: str = "postgresql://postgres:password@localhost:5432/smart_cv_db"
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    class Config:
        env_file = ".env"

settings = Settings()

# SQLAlchemy engine oluştur
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

def get_db():
    """Veritabanı session dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
