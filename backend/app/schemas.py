"""
Pydantic şemaları (API request/response modelleri)
"""

from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

# Authentication schemas
class UserCreate(BaseModel):
    """Kullanıcı oluşturma şeması"""
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    """Kullanıcı giriş şeması"""
    email: EmailStr
    password: str

class Token(BaseModel):
    """JWT token şeması"""
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    """Kullanıcı yanıt şeması"""
    id: int
    email: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# CV Analysis schemas
class CVUploadResponse(BaseModel):
    """CV yükleme yanıt şeması"""
    message: str
    cv_text: str
    analysis_id: int

class CVAnalysisRequest(BaseModel):
    """CV analiz isteği şeması"""
    cv_text: str

class SkillAnalysis(BaseModel):
    """Skill analiz şeması"""
    skill: str
    confidence: float
    category: str  # technical, soft, language, etc.

class CVAnalysisResponse(BaseModel):
    """CV analiz yanıt şeması"""
    analysis_id: int
    strengths: List[str]
    weaknesses: List[str]
    skills: List[SkillAnalysis]
    overall_score: float
    recommendations: List[str]

# Job Matching schemas
class JobPostingResponse(BaseModel):
    """İş ilanı yanıt şeması"""
    id: int
    title: str
    description: str
    required_skills: List[str]
    company: Optional[str]
    location: Optional[str]
    salary_range: Optional[str]
    experience_level: Optional[str]
    match_score: float

class JobMatchRequest(BaseModel):
    """İş eşleştirme isteği şeması"""
    cv_text: str
    analysis_id: Optional[int] = None

class JobMatchResponse(BaseModel):
    """İş eşleştirme yanıt şeması"""
    matches: List[JobPostingResponse]
    total_matches: int

# History schemas
class AnalysisHistoryResponse(BaseModel):
    """Analiz geçmişi yanıt şeması"""
    id: int
    created_at: datetime
    overall_score: float
    strengths_count: int
    weaknesses_count: int
    job_matches_count: int

# Error schemas
class ErrorResponse(BaseModel):
    """Hata yanıt şeması"""
    detail: str
    error_code: Optional[str] = None
