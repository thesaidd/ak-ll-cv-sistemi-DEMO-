@echo off
REM Akıllı CV Analiz ve Öneri Sistemi - Windows Deployment Script

echo 🚀 Akıllı CV Analiz ve Öneri Sistemi - Deployment Başlatılıyor...

REM 1. Gereksinimler kontrolü
echo 📋 Gereksinimler kontrol ediliyor...

where docker >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Docker yüklü değil. Lütfen Docker Desktop'ı yükleyin.
    pause
    exit /b 1
)

where docker-compose >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Docker Compose yüklü değil. Lütfen Docker Desktop'ı güncelleyin.
    pause
    exit /b 1
)

echo ✅ Gereksinimler tamamlandı

REM 2. Environment dosyası kontrolü
echo 📋 Environment dosyası kontrol ediliyor...

if not exist .env (
    echo ⚠️  .env dosyası bulunamadı. env.example'dan kopyalanıyor...
    copy env.example .env
    echo ⚠️  Lütfen .env dosyasını düzenleyin ve tekrar çalıştırın.
    pause
    exit /b 1
)

echo ✅ Environment dosyası hazır

REM 3. Veritabanı migration
echo 📋 Veritabanı migration'ları çalıştırılıyor...

REM PostgreSQL container'ını başlat
docker-compose up -d postgres

REM Veritabanının hazır olmasını bekle
echo Veritabanının hazır olması bekleniyor...
timeout /t 10 /nobreak >nul

REM Migration'ları çalıştır
docker-compose exec -T postgres psql -U postgres -d smart_cv_db < database/migrations/001_create_tables.sql

echo ✅ Veritabanı migration'ları tamamlandı

REM 4. Backend build ve deploy
echo 📋 Backend build ediliyor...

docker build -t akilli-cv-backend ./backend

echo ✅ Backend build tamamlandı

REM 5. Frontend build ve deploy
echo 📋 Frontend build ediliyor...

docker build -t akilli-cv-frontend ./frontend

echo ✅ Frontend build tamamlandı

REM 6. Servisleri başlat
echo 📋 Servisler başlatılıyor...

docker-compose up -d

echo ✅ Servisler başlatıldı

REM 7. Health check
echo 📋 Health check yapılıyor...

REM Backend health check
echo Backend health check...
for /l %%i in (1,1,30) do (
    curl -f http://localhost:8000/health >nul 2>nul
    if !errorlevel! equ 0 (
        echo ✅ Backend hazır
        goto :frontend_check
    )
    timeout /t 2 /nobreak >nul
)

echo ❌ Backend health check başarısız
pause
exit /b 1

:frontend_check
REM Frontend health check
echo Frontend health check...
for /l %%i in (1,1,30) do (
    curl -f http://localhost:3000 >nul 2>nul
    if !errorlevel! equ 0 (
        echo ✅ Frontend hazır
        goto :success
    )
    timeout /t 2 /nobreak >nul
)

echo ❌ Frontend health check başarısız
pause
exit /b 1

:success
REM 8. Başarı mesajı
echo ✅ 🎉 Deployment başarıyla tamamlandı!

echo.
echo 📱 Uygulama URL'leri:
echo    Frontend: http://localhost:3000
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.
echo 🔧 Yönetim komutları:
echo    Servisleri durdur: docker-compose down
echo    Logları görüntüle: docker-compose logs -f
echo    Servisleri yeniden başlat: docker-compose restart
echo.
echo 📊 Veritabanı:
echo    Host: localhost:5432
echo    Database: smart_cv_db
echo    Username: postgres
echo    Password: password
echo.

echo ✅ Deployment tamamlandı! Uygulamayı kullanmaya başlayabilirsiniz.
pause
