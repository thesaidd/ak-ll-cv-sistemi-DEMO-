"""
CV analiz router
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, CVAnalysis
from app.schemas import (
    CVUploadResponse, CVAnalysisRequest, CVAnalysisResponse,
    AnalysisHistoryResponse
)
from app.services.pdf_service import PDFService
from app.services.nlp_service import NLPService
from app.services.job_matching_service import JobMatchingService
from app.routers.auth import get_current_user
import json

router = APIRouter()
pdf_service = PDFService()

# Global NLP service (main.py'den gelecek)
nlp_service = None
job_matching_service = None

def get_nlp_service():
    """NLP service dependency"""
    import app.main as main_module
    if main_module.nlp_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="NLP servisi henüz hazır değil"
        )
    return main_module.nlp_service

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

@router.post("/upload", response_model=CVUploadResponse)
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """CV PDF dosyası yükle"""
    try:
        # Dosya validasyonu
        is_valid, error_msg = pdf_service.validate_pdf_file(file.filename, file.size)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        
        # Dosya içeriğini oku
        file_content = await file.read()
        
        # PDF'den metin çıkar
        success, cv_text, error_msg = pdf_service.extract_text_from_pdf(file_content)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        
        # CV analizini veritabanına kaydet
        cv_analysis = CVAnalysis(
            user_id=current_user.id,
            cv_text=cv_text,
            analysis_result=None,
            job_matches=None
        )
        
        db.add(cv_analysis)
        db.commit()
        db.refresh(cv_analysis)
        
        return CVUploadResponse(
            message="CV başarıyla yüklendi",
            cv_text=cv_text[:500] + "..." if len(cv_text) > 500 else cv_text,
            analysis_id=cv_analysis.id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CV yükleme hatası: {str(e)}"
        )

@router.post("/analyze", response_model=CVAnalysisResponse)
async def analyze_cv(
    request: CVAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    nlp_service: NLPService = Depends(get_nlp_service),
    job_service: JobMatchingService = Depends(get_job_matching_service)
):
    """CV analizi yap"""
    try:
        # Skill'leri çıkar
        skills = nlp_service.extract_skills(request.cv_text)
        
        # Güçlü/zayıf yönleri analiz et
        strengths, weaknesses = nlp_service.analyze_strengths_weaknesses(request.cv_text, skills)
        
        # Öneriler oluştur
        recommendations = nlp_service.generate_recommendations(strengths, weaknesses, skills)
        
        # Genel skor hesapla
        overall_score = nlp_service.calculate_overall_score(skills)
        
        # İş eşleştirmesi yap
        job_matches = await job_service.match_jobs(request.cv_text, db, limit=5)
        
        # Analiz sonucunu hazırla
        analysis_result = {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "skills": [
                {
                    "skill": skill["skill"],
                    "confidence": skill["confidence"],
                    "category": skill["category"]
                }
                for skill in skills
            ],
            "overall_score": overall_score,
            "recommendations": recommendations,
            "job_matches": job_matches
        }
        
        # Veritabanına kaydet
        cv_analysis = CVAnalysis(
            user_id=current_user.id,
            cv_text=request.cv_text,
            analysis_result=analysis_result,
            job_matches=job_matches
        )
        
        db.add(cv_analysis)
        db.commit()
        db.refresh(cv_analysis)
        
        return CVAnalysisResponse(
            analysis_id=cv_analysis.id,
            strengths=strengths,
            weaknesses=weaknesses,
            skills=[
                {
                    "skill": skill["skill"],
                    "confidence": skill["confidence"],
                    "category": skill["category"]
                }
                for skill in skills
            ],
            overall_score=overall_score,
            recommendations=recommendations
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CV analiz hatası: {str(e)}"
        )

@router.get("/history", response_model=List[AnalysisHistoryResponse])
async def get_analysis_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Kullanıcının analiz geçmişini getir"""
    try:
        analyses = db.query(CVAnalysis).filter(
            CVAnalysis.user_id == current_user.id
        ).order_by(CVAnalysis.created_at.desc()).limit(20).all()
        
        history = []
        for analysis in analyses:
            analysis_data = analysis.analysis_result or {}
            
            history.append(AnalysisHistoryResponse(
                id=analysis.id,
                created_at=analysis.created_at,
                overall_score=analysis_data.get("overall_score", 0.0),
                strengths_count=len(analysis_data.get("strengths", [])),
                weaknesses_count=len(analysis_data.get("weaknesses", [])),
                job_matches_count=len(analysis_data.get("job_matches", []))
            ))
        
        return history
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Geçmiş getirme hatası: {str(e)}"
        )

@router.get("/analysis/{analysis_id}", response_model=CVAnalysisResponse)
async def get_analysis_detail(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Belirli bir analizin detaylarını getir"""
    try:
        analysis = db.query(CVAnalysis).filter(
            CVAnalysis.id == analysis_id,
            CVAnalysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analiz bulunamadı"
            )
        
        analysis_data = analysis.analysis_result or {}
        
        return CVAnalysisResponse(
            analysis_id=analysis.id,
            strengths=analysis_data.get("strengths", []),
            weaknesses=analysis_data.get("weaknesses", []),
            skills=analysis_data.get("skills", []),
            overall_score=analysis_data.get("overall_score", 0.0),
            recommendations=analysis_data.get("recommendations", [])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analiz detay getirme hatası: {str(e)}"
        )

@router.delete("/analysis/{analysis_id}")
async def delete_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analizi sil"""
    try:
        analysis = db.query(CVAnalysis).filter(
            CVAnalysis.id == analysis_id,
            CVAnalysis.user_id == current_user.id
        ).first()
        
        if not analysis:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Analiz bulunamadı"
            )
        
        db.delete(analysis)
        db.commit()
        
        return {"message": "Analiz başarıyla silindi"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analiz silme hatası: {str(e)}"
        )
