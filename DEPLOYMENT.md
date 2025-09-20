# 🚀 Deployment Rehberi

Bu dokümanda "Akıllı CV Analiz ve Öneri Sistemi" projesini farklı platformlara deploy etme adımları bulunmaktadır.

## 📋 Ön Gereksinimler

- Git
- Docker & Docker Compose
- Node.js 18+ (manuel kurulum için)
- Python 3.9+ (manuel kurulum için)
- PostgreSQL (manuel kurulum için)

## 🐳 Docker ile Local Deployment

### 1. Projeyi Klonlayın
```bash
git clone <repository-url>
cd akıllı-cv
```

### 2. Environment Dosyasını Hazırlayın
```bash
# Linux/Mac
cp env.example .env

# Windows
copy env.example .env
```

`.env` dosyasını düzenleyin:
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/smart_cv_db
JWT_SECRET_KEY=your-super-secret-key-change-in-production
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Deploy Scriptini Çalıştırın
```bash
# Linux/Mac
./deploy.sh

# Windows
deploy.bat
```

### 4. Uygulamayı Test Edin
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## ☁️ Production Deployment

### Frontend - Vercel

1. **Vercel hesabınıza giriş yapın**
   - https://vercel.com

2. **Projeyi import edin**
   - "New Project" butonuna tıklayın
   - GitHub repository'nizi seçin
   - "Import" butonuna tıklayın

3. **Build ayarlarını yapın**
   - Framework Preset: Next.js
   - Root Directory: `frontend`
   - Build Command: `npm run build`
   - Output Directory: `.next`

4. **Environment Variables ekleyin**
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url.com
   ```

5. **Deploy edin**
   - "Deploy" butonuna tıklayın

### Backend - Render

1. **Render hesabınıza giriş yapın**
   - https://render.com

2. **Yeni Web Service oluşturun**
   - "New +" butonuna tıklayın
   - "Web Service" seçin
   - GitHub repository'nizi bağlayın

3. **Build ayarlarını yapın**
   - Name: `akilli-cv-backend`
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

4. **Environment Variables ekleyin**
   ```
   DATABASE_URL=postgresql://user:password@host:port/database
   JWT_SECRET_KEY=your-super-secret-key
   HUGGINGFACE_API_TOKEN=your-hf-token
   ```

5. **Deploy edin**
   - "Create Web Service" butonuna tıklayın

### Database - Supabase

1. **Supabase projesi oluşturun**
   - https://supabase.com
   - "New Project" butonuna tıklayın
   - Proje adını girin ve region seçin

2. **Database URL'ini alın**
   - Settings > Database > Connection string
   - URI formatını kopyalayın

3. **Migration'ları çalıştırın**
   - SQL Editor'da `database/migrations/001_create_tables.sql` içeriğini çalıştırın

4. **Jobs dataset'ini yükleyin**
   - Table Editor'da `job_postings` tablosuna `database/jobs.json` verilerini import edin

## 🔧 Environment Variables

### Backend (.env)
```env
# Database
DATABASE_URL=postgresql://user:password@host:port/database

# JWT
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Optional APIs
HUGGINGFACE_API_TOKEN=your-hf-token
OPENAI_API_KEY=your-openai-key
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

## 📊 Monitoring ve Logs

### Vercel (Frontend)
- Dashboard'da deployment logs'ları görüntüleyebilirsiniz
- Analytics ve performance metrikleri mevcuttur

### Render (Backend)
- Dashboard'da service logs'ları görüntüleyebilirsiniz
- CPU, Memory ve Network metrikleri mevcuttur

### Supabase (Database)
- Dashboard'da database logs'ları görüntüleyebilirsiniz
- Query performance ve connection metrikleri mevcuttur

## 🔄 CI/CD Pipeline

### GitHub Actions (Opsiyonel)

`.github/workflows/deploy.yml`:
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
          working-directory: ./frontend
          
      - name: Deploy to Render
        run: |
          curl -X POST \
            -H "Authorization: Bearer ${{ secrets.RENDER_API_KEY }}" \
            -H "Content-Type: application/json" \
            -d '{"serviceId": "${{ secrets.RENDER_SERVICE_ID }}"}' \
            https://api.render.com/v1/services/${{ secrets.RENDER_SERVICE_ID }}/deploys
```

## 🚨 Troubleshooting

### Yaygın Sorunlar

1. **Database Connection Error**
   - DATABASE_URL'in doğru olduğundan emin olun
   - Database'in erişilebilir olduğunu kontrol edin

2. **CORS Error**
   - Backend'de CORS origins'i frontend URL'i ile güncelleyin

3. **Build Error**
   - Node.js ve Python versiyonlarını kontrol edin
   - Dependencies'lerin güncel olduğundan emin olun

4. **Memory Issues**
   - Render'da daha yüksek plan seçin
   - Docker container'larında memory limit'leri artırın

### Log Kontrolü

```bash
# Docker logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Render logs
render logs --service your-service-name

# Vercel logs
vercel logs
```

## 📈 Performance Optimization

### Backend
- Redis cache ekleyin
- Database connection pooling kullanın
- Static file serving için CDN kullanın

### Frontend
- Image optimization
- Code splitting
- CDN kullanın

### Database
- Index'leri optimize edin
- Query'leri optimize edin
- Connection pooling kullanın

## 🔒 Security

### Production Checklist
- [ ] JWT secret key'i güçlü ve unique
- [ ] Database credentials güvenli
- [ ] CORS origins doğru yapılandırılmış
- [ ] HTTPS kullanılıyor
- [ ] Environment variables güvenli
- [ ] API rate limiting aktif
- [ ] Input validation yapılıyor

## 📞 Support

Sorunlarınız için:
- GitHub Issues: [Repository Issues](https://github.com/your-repo/issues)
- Email: support@example.com
- Documentation: [Project Docs](https://your-docs-url.com)
