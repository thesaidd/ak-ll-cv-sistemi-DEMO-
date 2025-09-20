"""
İş ilanı eşleştirme router
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User
from app.schemas import JobMatchRequest, JobMatchResponse, JobPostingResponse
from app.services.job_matching_service import JobMatchingService
from app.routers.auth import get_current_user

router = APIRouter()

def get_job_matching_service():
    """Job matching service dependency"""
    import app.main as main_module
    if main_module.nlp_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="NLP servisi henüz hazır değil"
        )
    # Job matching servisini direkt oluştur
    from app.services.job_matching_service import JobMatchingService
    return JobMatchingService(main_module.nlp_service)

@router.post("/match", response_model=JobMatchResponse)
async def match_jobs(
    request: JobMatchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    job_service: JobMatchingService = Depends(get_job_matching_service)
):
    """CV ile iş ilanlarını eşleştir"""
    try:
        # İş eşleştirmesi yap
        matches = await job_service.match_jobs(request.cv_text, db, limit=10)
        
        # Response formatına çevir
        job_responses = []
        for match in matches:
            job_responses.append(JobPostingResponse(
                id=match["id"],
                title=match["title"],
                description=match["description"],
                required_skills=match["required_skills"],
                company=match["company"],
                location=match["location"],
                salary_range=match["salary_range"],
                experience_level=match["experience_level"],
                match_score=match["match_score"]
            ))
        
        return JobMatchResponse(
            matches=job_responses,
            total_matches=len(job_responses)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"İş eşleştirme hatası: {str(e)}"
        )

@router.get("/recommendations/{analysis_id}", response_model=JobMatchResponse)
async def get_job_recommendations(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    job_service: JobMatchingService = Depends(get_job_matching_service)
):
    """Analiz ID'sine göre iş önerileri getir"""
    try:
        # Analiz sahipliğini kontrol et
        from app.models import CVAnalysis
        analysis = db.query(CVAnalysis).filter(
            CVAnalysis.id == analysis_id,
            CVAnalysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analiz bulunamadı"
            )
        
        # İş önerilerini getir
        matches = await job_service.get_job_recommendations(analysis_id, db)
        
        # Response formatına çevir
        job_responses = []
        for match in matches:
            job_responses.append(JobPostingResponse(
                id=match["id"],
                title=match["title"],
                description=match["description"],
                required_skills=match["required_skills"],
                company=match["company"],
                location=match["location"],
                salary_range=match["salary_range"],
                experience_level=match["experience_level"],
                match_score=match["match_score"]
            ))
        
        return JobMatchResponse(
            matches=job_responses,
            total_matches=len(job_responses)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"İş önerileri getirme hatası: {str(e)}"
        )

@router.get("/stats")
async def get_job_statistics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    job_service: JobMatchingService = Depends(get_job_matching_service)
):
    """İş ilanı istatistikleri"""
    try:
        stats = job_service.get_job_statistics(db)
        return stats
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"İstatistik getirme hatası: {str(e)}"
        )

@router.get("/jobs", response_model=List[JobPostingResponse])
async def get_all_jobs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 20,
    offset: int = 0
):
    """Tüm iş ilanlarını listele"""
    try:
        from app.models import JobPosting
        
        jobs = db.query(JobPosting).offset(offset).limit(limit).all()
        
        job_responses = []
        for job in jobs:
            job_responses.append(JobPostingResponse(
                id=job.id,
                title=job.title,
                description=job.description,
                required_skills=job.required_skills,
                company=job.company,
                location=job.location,
                salary_range=job.salary_range,
                experience_level=job.experience_level,
                match_score=0.0  # Liste görünümünde skor yok
            ))
        
        return job_responses
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"İş ilanları getirme hatası: {str(e)}"
        )
