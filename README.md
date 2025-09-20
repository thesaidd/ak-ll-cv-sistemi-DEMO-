# Akıllı CV Analiz ve Öneri Sistemi

Bu proje, kullanıcıların PDF CV'lerini yükleyip analiz edebileceği, güçlü/eksik yönlerini görebileceği ve iş ilanlarıyla eşleştirme önerileri alabileceği bir web uygulamasıdır.

## 🚀 Özellikler

- **CV Upload**: PDF formatında CV yükleme (drag & drop)
- **Akıllı Analiz**: NLP ile CV içeriğini analiz etme
- **Güçlü/Eksik Yönler**: Detaylı analiz raporu
- **İş Eşleştirme**: CV ile uyumlu iş ilanları önerme
- **Dashboard**: Görsel analiz ve raporlama
- **Kullanıcı Yönetimi**: JWT tabanlı authentication

## 🛠️ Teknolojiler

### Frontend
- Next.js 14
- TailwindCSS
- Recharts (grafikler)
- React Hook Form

### Backend
- FastAPI (Python)
- SQLAlchemy (ORM)
- PyPDF2 (PDF parsing)
- HuggingFace Transformers (NLP)
- JWT Authentication

### Database
- PostgreSQL
- Supabase (production)

## 📁 Proje Yapısı

```
akıllı-cv/
├── frontend/                 # Next.js frontend
│   ├── components/
│   ├── pages/
│   ├── styles/
│   └── utils/
├── backend/                  # FastAPI backend
│   ├── app/
│   ├── models/
│   ├── services/
│   └── requirements.txt
├── database/                 # Database scripts
│   ├── migrations/
│   └── jobs.json
├── docker-compose.yml
└── README.md
```

## 🚀 Hızlı Başlangıç

### Gereksinimler
- Node.js 18+
- Python 3.9+
- PostgreSQL (opsiyonel - SQLite da kullanılabilir)
- Docker & Docker Compose (önerilen)

### Yöntem 1: Docker ile (Önerilen)

1. **Repository'yi klonlayın**
```bash
git clone https://github.com/KULLANICI_ADINIZ/akilli-cv-analiz-sistemi.git
cd akilli-cv-analiz-sistemi
```

2. **Environment dosyasını oluşturun**
```bash
cp env.example .env
# .env dosyasını düzenleyin
```

3. **Deploy scriptini çalıştırın**
```bash
# Linux/Mac
./deploy.sh

# Windows
deploy.bat
```

### Yöntem 2: Manuel Kurulum

1. **Backend kurulumu**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

2. **Frontend kurulumu**
```bash
cd frontend
npm install
npm run dev
```

3. **Database kurulumu**
```bash
# PostgreSQL veritabanı oluşturun
createdb smart_cv_db

# Migration'ları çalıştırın
cd database
psql smart_cv_db < migrations/001_create_tables.sql
```

## 📊 API Endpoints

### Authentication
- `POST /auth/register` - Kullanıcı kaydı
- `POST /auth/login` - Giriş yapma

### CV Analiz
- `POST /upload_cv` - CV yükleme
- `POST /analyze_cv` - CV analizi
- `GET /history` - Analiz geçmişi

### İş Eşleştirme
- `POST /match_jobs` - İş ilanı eşleştirme

## 🚀 Deployment

### Frontend (Vercel)
1. Vercel hesabınıza giriş yapın
2. GitHub repository'nizi bağlayın
3. Build settings: `npm run build`
4. Deploy edin

### Backend (Render)
1. Render hesabınıza giriş yapın
2. New Web Service seçin
3. GitHub repository'nizi bağlayın
4. Environment variables'ları ayarlayın
5. Deploy edin

### Database (Supabase)
1. Supabase projesi oluşturun
2. Database URL'ini alın
3. Environment variables'a ekleyin

## 🔧 Environment Variables

### Backend
```
DATABASE_URL=postgresql://user:password@localhost/smart_cv_db
JWT_SECRET_KEY=your-secret-key
HUGGINGFACE_API_TOKEN=your-hf-token
```

### Frontend
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📝 Kullanım

1. Uygulamaya kayıt olun veya giriş yapın
2. Dashboard'da "CV Yükle" butonuna tıklayın
3. PDF CV'nizi sürükleyip bırakın
4. Analiz sonuçlarını görüntüleyin
5. İş ilanı önerilerini inceleyin

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit edin (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing-feature`)
5. Pull Request oluşturun

## 📄 Lisans

Bu proje MIT lisansı altında lisanslanmıştır.
