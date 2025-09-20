"""
SQLAlchemy modelleri
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class User(Base):
    """Kullanıcı modeli"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # İlişkiler
    cv_analyses = relationship("CVAnalysis", back_populates="user")

class CVAnalysis(Base):
    """CV analiz modeli"""
    __tablename__ = "cv_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    cv_text = Column(Text, nullable=False)
    analysis_result = Column(JSON, nullable=True)  # Güçlü/eksik yönler, skorlar
    job_matches = Column(JSON, nullable=True)  # İş eşleştirme sonuçları
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # İlişkiler
    user = relationship("User", back_populates="cv_analyses")

class JobPosting(Base):
    """İş ilanı modeli"""
    __tablename__ = "job_postings"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, nullable=False)  # Skill listesi
    company = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    salary_range = Column(String(100), nullable=True)
    experience_level = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Embedding vektörü (cosine similarity için)
    embedding = Column(JSON, nullable=True)
