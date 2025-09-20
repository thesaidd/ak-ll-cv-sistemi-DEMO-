"""
Akıllı CV Analiz ve Öneri Sistemi - FastAPI Backend
Ana uygulama dosyası
"""

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import uvicorn

from app.database import engine, Base
from app.routers import auth, cv_analysis, job_matching
from app.services.nlp_service import NLPService
from app.services.job_matching_service import JobMatchingService

# Global service instances
nlp_service = None
job_matching_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Uygulama başlangıç ve bitiş olayları"""
    global nlp_service
    
    # Başlangıçta servisleri yükle
    print("NLP modeli yükleniyor...")
    nlp_service = NLPService()
    await nlp_service.initialize()
    print("NLP modeli yüklendi!")
    
    print("Job matching servisi başlatılıyor...")
    job_matching_service = JobMatchingService(nlp_service)
    print("Job matching servisi hazır!")
    
    # Veritabanı tablolarını oluştur
    Base.metadata.create_all(bind=engine)
    
    yield
    
    # Uygulama kapanırken temizlik
    print("Uygulama kapatılıyor...")

# FastAPI uygulaması oluştur
app = FastAPI(
    title="Akıllı CV Analiz ve Öneri Sistemi",
    description="PDF CV analizi ve iş ilanı eşleştirme API'si",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-frontend-domain.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router'ları ekle
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(cv_analysis.router, prefix="/cv", tags=["CV Analysis"])
app.include_router(job_matching.router, prefix="/jobs", tags=["Job Matching"])

@app.get("/")
async def root():
    """Ana endpoint"""
    return {
        "message": "Akıllı CV Analiz ve Öneri Sistemi API'sine hoş geldiniz!",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Sağlık kontrolü"""
    return {"status": "healthy", "service": "smart-cv-api"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
