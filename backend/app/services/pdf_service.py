"""
PDF işleme servisleri
"""

import PyPDF2
import io
from typing import Optional, Tuple
import re

class PDFService:
    """PDF dosya işleme servisi"""
    
    def __init__(self):
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.allowed_extensions = ['.pdf']
    
    def extract_text_from_pdf(self, file_content: bytes) -> Tuple[bool, str, str]:
        """
        PDF'den metin çıkar
        
        Args:
            file_content: PDF dosya içeriği (bytes)
            
        Returns:
            Tuple[success, text, error_message]
        """
        try:
            # Dosya boyutu kontrolü
            if len(file_content) > self.max_file_size:
                return False, "", "Dosya boyutu çok büyük (max 10MB)"
            
            # PDF okuma
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            
            # Sayfa sayısı kontrolü
            if len(pdf_reader.pages) == 0:
                return False, "", "PDF dosyası boş"
            
            if len(pdf_reader.pages) > 20:
                return False, "", "PDF çok fazla sayfa içeriyor (max 20 sayfa)"
            
            # Metin çıkarma
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                try:
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                except Exception as e:
                    print(f"Sayfa {page_num} okuma hatası: {e}")
                    continue
            
            # Metin temizleme
            cleaned_text = self._clean_text(text)
            
            if len(cleaned_text.strip()) < 50:
                return False, "", "PDF'den yeterli metin çıkarılamadı"
            
            return True, cleaned_text, ""
            
        except PyPDF2.errors.PdfReadError:
            return False, "", "Geçersiz PDF dosyası"
        except Exception as e:
            return False, "", f"PDF okuma hatası: {str(e)}"
    
    def _clean_text(self, text: str) -> str:
        """Metni temizle ve düzenle"""
        if not text:
            return ""
        
        # Gereksiz boşlukları temizle
        text = re.sub(r'\s+', ' ', text)
        
        # Özel karakterleri temizle
        text = re.sub(r'[^\w\s\.\,\;\:\!\?\-\(\)]', ' ', text)
        
        # Çoklu nokta ve virgül temizle
        text = re.sub(r'\.{2,}', '.', text)
        text = re.sub(r',{2,}', ',', text)
        
        # Satır sonlarını düzenle
        text = re.sub(r'\n+', '\n', text)
        
        # Başlangıç ve sondaki boşlukları temizle
        text = text.strip()
        
        return text
    
    def validate_pdf_file(self, filename: str, file_size: int) -> Tuple[bool, str]:
        """
        PDF dosya validasyonu
        
        Args:
            filename: Dosya adı
            file_size: Dosya boyutu (bytes)
            
        Returns:
            Tuple[is_valid, error_message]
        """
        # Dosya uzantısı kontrolü
        if not filename.lower().endswith('.pdf'):
            return False, "Sadece PDF dosyaları kabul edilir"
        
        # Dosya boyutu kontrolü
        if file_size > self.max_file_size:
            return False, f"Dosya boyutu çok büyük (max {self.max_file_size // (1024*1024)}MB)"
        
        if file_size < 1024:  # 1KB'den küçük
            return False, "Dosya boyutu çok küçük"
        
        return True, ""
    
    def extract_metadata(self, file_content: bytes) -> dict:
        """PDF metadata çıkar"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            metadata = pdf_reader.metadata
            
            if metadata:
                return {
                    "title": metadata.get("/Title", ""),
                    "author": metadata.get("/Author", ""),
                    "creator": metadata.get("/Creator", ""),
                    "creation_date": str(metadata.get("/CreationDate", "")),
                    "modification_date": str(metadata.get("/ModDate", ""))
                }
            else:
                return {}
                
        except Exception as e:
            print(f"Metadata çıkarma hatası: {e}")
            return {}
    
    def get_text_statistics(self, text: str) -> dict:
        """Metin istatistikleri"""
        if not text:
            return {}
        
        words = text.split()
        sentences = re.split(r'[.!?]+', text)
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        return {
            "character_count": len(text),
            "word_count": len(words),
            "sentence_count": len([s for s in sentences if s.strip()]),
            "paragraph_count": len(paragraphs),
            "average_words_per_sentence": len(words) / max(len(sentences), 1),
            "reading_time_minutes": len(words) / 200  # Ortalama 200 kelime/dakika
        }
