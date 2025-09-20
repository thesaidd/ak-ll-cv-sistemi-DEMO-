#!/bin/bash

# Akıllı CV Analiz ve Öneri Sistemi - Deployment Script
# Bu script projeyi production ortamına deploy etmek için kullanılır

set -e

echo "🚀 Akıllı CV Analiz ve Öneri Sistemi - Deployment Başlatılıyor..."

# Renk kodları
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonksiyonlar
print_step() {
    echo -e "${BLUE}📋 $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# 1. Gereksinimler kontrolü
print_step "Gereksinimler kontrol ediliyor..."

# Docker kontrolü
if ! command -v docker &> /dev/null; then
    print_error "Docker yüklü değil. Lütfen Docker'ı yükleyin."
    exit 1
fi

# Docker Compose kontrolü
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose yüklü değil. Lütfen Docker Compose'u yükleyin."
    exit 1
fi

print_success "Gereksinimler tamamlandı"

# 2. Environment dosyası kontrolü
print_step "Environment dosyası kontrol ediliyor..."

if [ ! -f .env ]; then
    print_warning ".env dosyası bulunamadı. env.example'dan kopyalanıyor..."
    cp env.example .env
    print_warning "Lütfen .env dosyasını düzenleyin ve tekrar çalıştırın."
    exit 1
fi

print_success "Environment dosyası hazır"

# 3. Veritabanı migration
print_step "Veritabanı migration'ları çalıştırılıyor..."

# PostgreSQL container'ını başlat
docker-compose up -d postgres

# Veritabanının hazır olmasını bekle
echo "Veritabanının hazır olması bekleniyor..."
sleep 10

# Migration'ları çalıştır
docker-compose exec -T postgres psql -U postgres -d smart_cv_db < database/migrations/001_create_tables.sql

print_success "Veritabanı migration'ları tamamlandı"

# 4. Backend build ve deploy
print_step "Backend build ediliyor..."

# Backend image'ını build et
docker build -t akilli-cv-backend ./backend

print_success "Backend build tamamlandı"

# 5. Frontend build ve deploy
print_step "Frontend build ediliyor..."

# Frontend image'ını build et
docker build -t akilli-cv-frontend ./frontend

print_success "Frontend build tamamlandı"

# 6. Servisleri başlat
print_step "Servisler başlatılıyor..."

# Tüm servisleri başlat
docker-compose up -d

print_success "Servisler başlatıldı"

# 7. Health check
print_step "Health check yapılıyor..."

# Backend health check
echo "Backend health check..."
for i in {1..30}; do
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        print_success "Backend hazır"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Backend health check başarısız"
        exit 1
    fi
    sleep 2
done

# Frontend health check
echo "Frontend health check..."
for i in {1..30}; do
    if curl -f http://localhost:3000 > /dev/null 2>&1; then
        print_success "Frontend hazır"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Frontend health check başarısız"
        exit 1
    fi
    sleep 2
done

# 8. Başarı mesajı
print_success "🎉 Deployment başarıyla tamamlandı!"

echo ""
echo "📱 Uygulama URL'leri:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "🔧 Yönetim komutları:"
echo "   Servisleri durdur: docker-compose down"
echo "   Logları görüntüle: docker-compose logs -f"
echo "   Servisleri yeniden başlat: docker-compose restart"
echo ""
echo "📊 Veritabanı:"
echo "   Host: localhost:5432"
echo "   Database: smart_cv_db"
echo "   Username: postgres"
echo "   Password: password"
echo ""

print_success "Deployment tamamlandı! Uygulamayı kullanmaya başlayabilirsiniz."
