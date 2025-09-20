"""
NLP servisleri - CV analizi ve skill extraction
"""

import re
import asyncio
from typing import List, Dict, Any, Tuple
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import json

class NLPService:
    """NLP analiz servisi"""
    
    def __init__(self):
        self.skill_classifier = None
        self.embedding_model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Skill kategorileri
        self.skill_categories = {
            "technical": [
                "python", "javascript", "java", "react", "node.js", "sql", "git",
                "docker", "kubernetes", "aws", "azure", "machine learning", "ai",
                "data analysis", "pandas", "numpy", "tensorflow", "pytorch",
                "web development", "mobile development", "database", "api"
            ],
            "soft": [
                "leadership", "communication", "teamwork", "problem solving",
                "project management", "time management", "creativity", "adaptability",
                "critical thinking", "analytical skills", "presentation", "negotiation"
            ],
            "language": [
                "english", "turkish", "german", "french", "spanish", "italian",
                "chinese", "japanese", "arabic", "russian"
            ],
            "tools": [
                "excel", "powerpoint", "word", "photoshop", "illustrator",
                "figma", "sketch", "jira", "confluence", "slack", "trello"
            ]
        }
        
        # Pozitif ve negatif kelimeler
        self.positive_words = [
            "expert", "experienced", "proficient", "skilled", "advanced",
            "excellent", "strong", "deep", "comprehensive", "extensive",
            "proven", "successful", "achieved", "accomplished", "delivered"
        ]
        
        self.negative_words = [
            "basic", "beginner", "limited", "little", "minimal", "weak",
            "lacking", "insufficient", "poor", "inadequate", "unfamiliar"
        ]

    async def initialize(self):
        """NLP modellerini yükle"""
        try:
            # Skill classification için basit bir pipeline
            self.skill_classifier = pipeline(
                "text-classification",
                model="distilbert-base-uncased",
                device=0 if self.device == "cuda" else -1
            )
            
            # Embedding modeli
            model_name = "sentence-transformers/all-MiniLM-L6-v2"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.embedding_model = AutoModel.from_pretrained(model_name)
            self.embedding_model.to(self.device)
            
            print("NLP modelleri başarıyla yüklendi!")
            
        except Exception as e:
            print(f"NLP model yükleme hatası: {e}")
            # Fallback olarak basit regex tabanlı analiz kullan
            self.skill_classifier = None

    def extract_skills(self, cv_text: str) -> List[Dict[str, Any]]:
        """CV'den skill'leri çıkar"""
        skills = []
        cv_lower = cv_text.lower()
        
        for category, skill_list in self.skill_categories.items():
            for skill in skill_list:
                if skill.lower() in cv_lower:
                    # Skill'in context'ini bul
                    context = self._extract_context(cv_text, skill)
                    confidence = self._calculate_confidence(context, skill)
                    
                    skills.append({
                        "skill": skill.title(),
                        "confidence": confidence,
                        "category": category,
                        "context": context
                    })
        
        # Duplicate'leri kaldır ve confidence'a göre sırala
        unique_skills = {}
        for skill in skills:
            key = skill["skill"].lower()
            if key not in unique_skills or skill["confidence"] > unique_skills[key]["confidence"]:
                unique_skills[key] = skill
        
        return sorted(unique_skills.values(), key=lambda x: x["confidence"], reverse=True)

    def _extract_context(self, text: str, skill: str, window: int = 50) -> str:
        """Skill'in etrafındaki context'i çıkar"""
        skill_lower = skill.lower()
        text_lower = text.lower()
        
        if skill_lower in text_lower:
            start = text_lower.find(skill_lower)
            context_start = max(0, start - window)
            context_end = min(len(text), start + len(skill) + window)
            return text[context_start:context_end].strip()
        
        return ""

    def _calculate_confidence(self, context: str, skill: str) -> float:
        """Skill confidence skorunu hesapla"""
        if not context:
            return 0.5
        
        context_lower = context.lower()
        confidence = 0.5
        
        # Pozitif kelimeler varsa confidence artır
        for pos_word in self.positive_words:
            if pos_word in context_lower:
                confidence += 0.1
        
        # Negatif kelimeler varsa confidence azalt
        for neg_word in self.negative_words:
            if neg_word in context_lower:
                confidence -= 0.1
        
        # Skill'in tekrar sayısı
        skill_count = context_lower.count(skill.lower())
        confidence += min(skill_count * 0.05, 0.2)
        
        return max(0.0, min(1.0, confidence))

    def analyze_strengths_weaknesses(self, cv_text: str, skills: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
        """Güçlü ve zayıf yönleri analiz et"""
        strengths = []
        weaknesses = []
        
        # Skill'lere göre güçlü yönler
        high_confidence_skills = [s for s in skills if s["confidence"] > 0.6]
        for skill in high_confidence_skills:
            if skill["confidence"] > 0.8:
                strengths.append(f"Uzman seviyede {skill['category']} becerisi: {skill['skill']}")
            else:
                strengths.append(f"Güçlü {skill['category']} becerisi: {skill['skill']}")
        
        # CV metninden güçlü yönleri çıkar
        cv_lower = cv_text.lower()
        
        # Pozitif kelimeler ve ifadeler
        positive_patterns = [
            ("experienced", "Deneyimli"),
            ("expert", "Uzman"),
            ("proficient", "Yeterli"),
            ("advanced", "İleri seviye"),
            ("excellent", "Mükemmel"),
            ("strong", "Güçlü"),
            ("deep knowledge", "Derin bilgi"),
            ("comprehensive", "Kapsamlı"),
            ("extensive", "Geniş"),
            ("proven", "Kanıtlanmış"),
            ("successful", "Başarılı"),
            ("achieved", "Başarılmış"),
            ("accomplished", "Tamamlanmış"),
            ("delivered", "Teslim edilmiş"),
            ("led", "Liderlik"),
            ("managed", "Yönetim"),
            ("developed", "Geliştirilmiş"),
            ("implemented", "Uygulanmış"),
            ("optimized", "Optimize edilmiş"),
            ("improved", "İyileştirilmiş")
        ]
        
        for pattern, meaning in positive_patterns:
            if pattern in cv_lower:
                # Context'i bul
                context = self._extract_context(cv_text, pattern)
                if context and len(context) > 10:
                    strengths.append(f"{meaning}: {context[:100]}...")
        
        # Eksik skill'leri tespit et
        all_skills = set()
        for category_skills in self.skill_categories.values():
            all_skills.update(category_skills)
        
        mentioned_skills = {s["skill"].lower() for s in skills}
        missing_skills = all_skills - mentioned_skills
        
        # Popüler eksik skill'ler
        popular_missing = [
            "git", "docker", "kubernetes", "aws", "machine learning",
            "data analysis", "project management", "leadership", "agile",
            "scrum", "ci/cd", "microservices", "api design", "testing",
            "security", "cloud computing", "devops", "monitoring"
        ]
        
        for skill in popular_missing:
            if skill in missing_skills:
                weaknesses.append(f"Geliştirilebilir beceri: {skill.title()}")
        
        # CV uzunluğuna göre ek öneriler
        if len(cv_text) < 500:
            weaknesses.append("CV çok kısa, daha detaylı bilgi ekleyebilirsiniz")
        
        if "education" not in cv_lower and "üniversite" not in cv_lower:
            weaknesses.append("Eğitim bilgileri eksik görünüyor")
        
        if "experience" not in cv_lower and "deneyim" not in cv_lower:
            weaknesses.append("İş deneyimi bilgileri eksik görünüyor")
        
        return strengths[:15], weaknesses[:15]  # İlk 15'i al

    def generate_recommendations(self, strengths: List[str], weaknesses: List[str], skills: List[Dict[str, Any]]) -> List[str]:
        """Öneriler oluştur"""
        recommendations = []
        
        # Skill kategorilerine göre öneriler
        skill_categories = {}
        for skill in skills:
            category = skill["category"]
            if category not in skill_categories:
                skill_categories[category] = []
            skill_categories[category].append(skill)
        
        # Technical skills önerileri
        if "technical" in skill_categories:
            tech_skills = [s["skill"].lower() for s in skill_categories["technical"]]
            if "python" in tech_skills:
                recommendations.append("🐍 Python geliştirici pozisyonları için başvuru yapabilirsiniz")
            if "javascript" in tech_skills or "react" in tech_skills:
                recommendations.append("⚛️ Frontend geliştirici pozisyonları sizin için uygun")
            if "java" in tech_skills:
                recommendations.append("☕ Java geliştirici pozisyonları için başvuru yapabilirsiniz")
        
        # Soft skills önerileri
        if "soft" in skill_categories:
            soft_skills = [s["skill"].lower() for s in skill_categories["soft"]]
            if "leadership" in soft_skills or "management" in soft_skills:
                recommendations.append("👥 Yönetici pozisyonları sizin için uygun olabilir")
            if "communication" in soft_skills:
                recommendations.append("💬 Müşteri ilişkileri pozisyonları düşünebilirsiniz")
        
        # Zayıf yönlere dayalı öneriler
        for weakness in weaknesses:
            if "git" in weakness.lower():
                recommendations.append("📚 Git versiyon kontrol sistemi öğrenmenizi öneriyoruz")
            if "docker" in weakness.lower():
                recommendations.append("🐳 Docker containerization teknolojisini öğrenin")
            if "aws" in weakness.lower():
                recommendations.append("☁️ AWS cloud teknolojilerini öğrenin")
            if "machine learning" in weakness.lower():
                recommendations.append("🤖 Machine Learning ve AI konularında kendinizi geliştirin")
            if "project management" in weakness.lower():
                recommendations.append("📋 Proje yönetimi sertifikaları almayı düşünün")
        
        # Genel öneriler
        if len(skills) < 5:
            recommendations.append("💡 Daha fazla teknik beceri ekleyerek CV'nizi güçlendirebilirsiniz")
        
        if len(strengths) > len(weaknesses):
            recommendations.append("🎯 Güçlü yönlerinizi öne çıkararak daha iyi pozisyonlara başvurabilirsiniz")
        
        # Kariyer önerileri
        total_skills = len(skills)
        if total_skills > 10:
            recommendations.append("🚀 Senior pozisyonlar için başvuru yapabilirsiniz")
        elif total_skills > 5:
            recommendations.append("📈 Mid-level pozisyonlar sizin için uygun")
        else:
            recommendations.append("🌱 Junior pozisyonlardan başlayarak deneyim kazanabilirsiniz")
        
        return recommendations[:8]  # İlk 8 öneriyi al

    def calculate_overall_score(self, skills: List[Dict[str, Any]]) -> float:
        """Genel CV skorunu hesapla"""
        if not skills:
            return 0.0
        
        # Ortalama confidence
        avg_confidence = sum(s["confidence"] for s in skills) / len(skills)
        
        # Skill çeşitliliği bonusu
        categories = set(s["category"] for s in skills)
        diversity_bonus = len(categories) * 0.1
        
        # Yüksek confidence skill'ler bonusu
        high_conf_skills = len([s for s in skills if s["confidence"] > 0.8])
        high_conf_bonus = high_conf_skills * 0.05
        
        score = avg_confidence + diversity_bonus + high_conf_bonus
        return min(1.0, max(0.0, score))

    async def get_embedding(self, text: str) -> np.ndarray:
        """Metin için embedding vektörü oluştur"""
        if not self.embedding_model or not self.tokenizer:
            # Fallback: basit TF-IDF benzeri vektör
            return self._simple_embedding(text)
        
        try:
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = self.embedding_model(**inputs)
                # Mean pooling
                embeddings = outputs.last_hidden_state.mean(dim=1)
                return embeddings.cpu().numpy().flatten()
        except Exception as e:
            print(f"Embedding hatası: {e}")
            return self._simple_embedding(text)

    def _simple_embedding(self, text: str) -> np.ndarray:
        """Basit embedding fallback"""
        # Basit word count vektörü
        words = text.lower().split()
        vocab = list(set(words))
        vector = np.zeros(len(vocab))
        
        for word in words:
            if word in vocab:
                vector[vocab.index(word)] += 1
        
        # Normalize
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        
        return vector

    def calculate_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """İki embedding arasındaki cosine similarity hesapla"""
        try:
            # Reshape for sklearn
            emb1 = embedding1.reshape(1, -1)
            emb2 = embedding2.reshape(1, -1)
            
            similarity = cosine_similarity(emb1, emb2)[0][0]
            return float(similarity)
        except Exception as e:
            print(f"Similarity hesaplama hatası: {e}")
            return 0.0
