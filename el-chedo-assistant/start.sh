#!/bin/bash

# El Chedo Production Assistant - Başlatma Scripti

echo "🎬 El Chedo Production Assistant Başlatılıyor..."
echo "================================================"

# Sanal ortamı kontrol et
if [ ! -d "venv" ]; then
    echo "📦 Sanal ortam oluşturuluyor..."
    python3 -m venv venv
fi

# Sanal ortamı aktifleştir
echo "🔧 Sanal ortam aktifleştiriliyor..."
source venv/bin/activate

# Bağımlılıkları kontrol et
echo "📚 Bağımlılıklar kontrol ediliyor..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# .env dosyasını kontrol et
if [ ! -f ".env" ]; then
    echo "⚠️  .env dosyası bulunamadı!"
    echo "📝 .env.example dosyasından kopyalanıyor..."
    cp .env.example .env
    echo "✏️  Lütfen .env dosyasını düzenleyip API anahtarlarınızı ekleyin!"
    echo "   Sonra scripti tekrar çalıştırın."
    exit 1
fi

# Backend'i arka planda başlat
echo "🚀 Backend API başlatılıyor..."
python main.py &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"

# Biraz bekle
sleep 3

# Frontend'i başlat
echo "🎨 Web arayüzü başlatılıyor..."
streamlit run streamlit_app.py --server.port 8501 &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"

echo ""
echo "✅ El Chedo Production Assistant başarıyla başlatıldı!"
echo ""
echo "🌐 Web Arayüzü: http://localhost:8501"
echo "🔌 API: http://localhost:8000"
echo "📚 API Dokümantasyonu: http://localhost:8000/docs"
echo ""
echo "Durdurmak için Ctrl+C tuşlarına basın."
echo "================================================"

# Çıkış sinyalini yakala
trap "echo ''; echo '🛑 Uygulama kapatılıyor...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

# Uygulamaları bekle
wait