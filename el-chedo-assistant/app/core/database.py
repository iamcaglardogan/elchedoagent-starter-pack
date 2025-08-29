"""
Veritabanı Yapılandırması
SQLAlchemy ile veritabanı yönetimi
"""

from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import asyncio
from loguru import logger

from .config import settings

# Veritabanı motoru
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# Session yapılandırması
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base model
Base = declarative_base()
metadata = MetaData()


def get_db() -> Generator[Session, None, None]:
    """Veritabanı oturumu döndür"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_db():
    """Veritabanını başlat"""
    try:
        # Tabloları oluştur
        Base.metadata.create_all(bind=engine)
        logger.info("Veritabanı başarıyla başlatıldı")
    except Exception as e:
        logger.error(f"Veritabanı başlatma hatası: {str(e)}")
        raise


async def close_db():
    """Veritabanı bağlantısını kapat"""
    try:
        engine.dispose()
        logger.info("Veritabanı bağlantısı kapatıldı")
    except Exception as e:
        logger.error(f"Veritabanı kapatma hatası: {str(e)}")