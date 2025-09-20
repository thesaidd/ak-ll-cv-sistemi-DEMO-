"""
İş ilanı eşleştirme servisleri
"""

import json
import os
from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models import JobPosting, CVAnalysis
from app.services.nlp_service import NLPService
import numpy as np

class JobMatchingService:
    """İş ilanı eşleştirme servisi"""
    
    def __init__(self, nlp_service: NLPService):
        self.nlp_service = nlp_service
        self.jobs_data_path = "database/jobs.json"
    
    async def load_jobs_from_json(self, db: Session) -> List[Dict[str, Any]]:
        """JSON dosyasından iş ilanlarını yükle ve veritabanına kaydet"""
        try:
            # Jobs dosyasının yolunu düzelt
            import os
            current_dir = os.path.dirname(os.path.abspath(__file__))
            jobs_path = os.path.join(current_dir, "..", "..", "..", "database", "jobs.json")
            
            if not os.path.exists(jobs_path):
                print(f"Jobs dosyası bulunamadı: {jobs_path}")
                return []
            
            with open(jobs_path, 'r', encoding='utf-8') as f:
                jobs_data = json.load(f)
            
            # Veritabanına kaydet
            saved_jobs = []
            for job_data in jobs_data:
                # Zaten var mı kontrol et
                existing_job = db.query(JobPosting).filter(
                    JobPosting.title == job_data["title"]
                ).first()
                
                if not existing_job:
                    # Embedding oluştur
                    job_text = f"{job_data['title']} {job_data['description']} {' '.join(job_data['required_skills'])}"
                    embedding = await self.nlp_service.get_embedding(job_text)
                    
                    job = JobPosting(
                        title=job_data["title"],
                        description=job_data["description"],
                        required_skills=job_data["required_skills"],
                        company=job_data.get("company", ""),
                        location=job_data.get("location", ""),
                        salary_range=job_data.get("salary_range", ""),
                        experience_level=job_data.get("experience_level", ""),
                        embedding=embedding.tolist()
                    )
                    
                    db.add(job)
                    saved_jobs.append(job)
            
            db.commit()
            print(f"{len(saved_jobs)} yeni iş ilanı veritabanına kaydedildi")
            return [self._job_to_dict(job) for job in saved_jobs]
            
        except Exception as e:
            print(f"Jobs yükleme hatası: {e}")
            return []
    
    def _job_to_dict(self, job: JobPosting) -> Dict[str, Any]:
        """Job modelini dictionary'ye çevir"""
        return {
            "id": job.id,
            "title": job.title,
            "description": job.description,
            "required_skills": job.required_skills,
            "company": job.company,
            "location": job.location,
            "salary_range": job.salary_range,
            "experience_level": job.experience_level,
            "embedding": job.embedding
        }
    
    async def match_jobs(self, cv_text: str, db: Session, limit: int = 10) -> List[Dict[str, Any]]:
        """CV ile iş ilanlarını eşleştir"""
        try:
            # CV embedding'i oluştur
            cv_embedding = await self.nlp_service.get_embedding(cv_text)
            
            # Tüm iş ilanlarını al
            jobs = db.query(JobPosting).all()
            
            if not jobs:
                # Eğer veritabanında iş ilanı yoksa JSON'dan yükle
                await self.load_jobs_from_json(db)
                jobs = db.query(JobPosting).all()
            
            matches = []
            
            for job in jobs:
                if job.embedding:
                    # Cosine similarity hesapla
                    job_embedding = np.array(job.embedding)
                    similarity = self.nlp_service.calculate_similarity(cv_embedding, job_embedding)
                    
                    # Skill eşleşmesi bonusu
                    skill_bonus = self._calculate_skill_match_bonus(cv_text, job.required_skills)
                    
                    # Final skor
                    final_score = (similarity * 0.7) + (skill_bonus * 0.3)
                    
                    matches.append({
                        "job": self._job_to_dict(job),
                        "similarity_score": similarity,
                        "skill_match_bonus": skill_bonus,
                        "final_score": final_score
                    })
            
            # Skora göre sırala
            matches.sort(key=lambda x: x["final_score"], reverse=True)
            
            # Sonuçları formatla
            results = []
            for match in matches[:limit]:
                job_data = match["job"]
                results.append({
                    "id": job_data["id"],
                    "title": job_data["title"],
                    "description": job_data["description"],
                    "required_skills": job_data["required_skills"],
                    "company": job_data["company"],
                    "location": job_data["location"],
                    "salary_range": job_data["salary_range"],
                    "experience_level": job_data["experience_level"],
                    "match_score": round(match["final_score"], 3),
                    "similarity_score": round(match["similarity_score"], 3),
                    "skill_match_bonus": round(match["skill_match_bonus"], 3)
                })
            
            return results
            
        except Exception as e:
            print(f"Job matching hatası: {e}")
            return []
    
    def _calculate_skill_match_bonus(self, cv_text: str, required_skills: List[str]) -> float:
        """Skill eşleşme bonusu hesapla"""
        if not required_skills:
            return 0.0
        
        cv_lower = cv_text.lower()
        matched_skills = 0
        
        for skill in required_skills:
            if skill.lower() in cv_lower:
                matched_skills += 1
        
        return matched_skills / len(required_skills)
    
    async def get_job_recommendations(self, analysis_id: int, db: Session) -> List[Dict[str, Any]]:
        """Analiz ID'sine göre iş önerileri getir"""
        try:
            # Analizi getir
            analysis = db.query(CVAnalysis).filter(CVAnalysis.id == analysis_id).first()
            if not analysis:
                return []
            
            # CV metni ile eşleştirme yap
            matches = await self.match_jobs(analysis.cv_text, db)
            
            # Sonuçları analiz kaydına ekle
            analysis.job_matches = matches
            db.commit()
            
            return matches
            
        except Exception as e:
            print(f"Job recommendations hatası: {e}")
            return []
    
    def get_job_statistics(self, db: Session) -> Dict[str, Any]:
        """İş ilanı istatistikleri"""
        try:
            total_jobs = db.query(JobPosting).count()
            
            # Kategori istatistikleri
            categories = {}
            for job in db.query(JobPosting).all():
                for skill in job.required_skills:
                    category = self._categorize_skill(skill)
                    if category not in categories:
                        categories[category] = 0
                    categories[category] += 1
            
            return {
                "total_jobs": total_jobs,
                "skill_categories": categories,
                "average_skills_per_job": sum(len(job.required_skills) for job in db.query(JobPosting).all()) / max(total_jobs, 1)
            }
            
        except Exception as e:
            print(f"Job statistics hatası: {e}")
            return {}
    
    def _categorize_skill(self, skill: str) -> str:
        """Skill'i kategorize et"""
        skill_lower = skill.lower()
        
        technical_keywords = ["python", "javascript", "java", "react", "node", "sql", "git", "docker", "aws", "machine learning"]
        if any(keyword in skill_lower for keyword in technical_keywords):
            return "Technical"
        
        soft_keywords = ["leadership", "communication", "teamwork", "management", "problem solving"]
        if any(keyword in skill_lower for keyword in soft_keywords):
            return "Soft Skills"
        
        language_keywords = ["english", "turkish", "german", "french", "spanish"]
        if any(keyword in skill_lower for keyword in language_keywords):
            return "Languages"
        
        return "Other"
