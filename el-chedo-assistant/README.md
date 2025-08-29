# 🎬 El Chedo Production Assistant

## Profesyonel İş Yönetim ve Akıllı Asistan Sistemi

El Chedo Production için özel olarak geliştirilmiş, yapay zeka destekli profesyonel iş asistanı. Email yönetimi, toplantı planlama, hatırlatma sistemi ve daha fazlası tek bir platformda!

## ✨ Özellikler

### 📧 **Email Yönetimi**
- Gmail entegrasyonu ile otomatik email okuma
- Yapay zeka ile email analizi ve önceliklendirme
- Önemli emailleri tespit etme
- Fiyat tekliflerini ve toplantı davetlerini otomatik yakalama
- Akıllı email yanıtlama önerileri

### 📅 **Takvim ve Toplantı Yönetimi**
- Google Calendar entegrasyonu
- Akıllı toplantı planlama
- Müsait zaman dilimlerini bulma
- Toplantı hatırlatmaları
- Katılımcı yönetimi

### 🔔 **Hatırlatma Sistemi**
- Çoklu kanal bildirimleri (Email, SMS, Telegram, Sesli)
- Tekrarlayan hatırlatmalar
- Öncelik bazlı bildirimler
- Günlük ve haftalık özetler

### 🎤 **Sesli İletişim**
- Text-to-Speech ile sesli bildirimler
- Telefon araması ile hatırlatmalar
- Sesli günlük brifing
- Türkçe dil desteği

### 🤖 **Yapay Zeka Asistan**
- Google Gemini ile güçlendirilmiş
- Doğal dil işleme
- Akıllı görev önerileri
- Bağlamsal yanıtlar

### 📊 **Modern Dashboard**
- Kullanıcı dostu web arayüzü
- Gerçek zamanlı istatistikler
- İnteraktif grafikler
- Mobil uyumlu tasarım

## 🚀 Hızlı Kurulum

### Gereksinimler
- Python 3.10+
- Google Cloud hesabı (Gmail ve Calendar API'leri için)
- Twilio hesabı (SMS ve sesli aramalar için - opsiyonel)
- Telegram Bot Token (Telegram bildirimleri için - opsiyonel)

### Kurulum Adımları

1. **Projeyi klonlayın veya indirin**
```bash
cd /workspace/el-chedo-assistant
```

2. **Sanal ortam oluşturun ve aktifleştirin**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

3. **Bağımlılıkları yükleyin**
```bash
pip install -r requirements.txt
```

4. **Çevre değişkenlerini ayarlayın**
```bash
cp .env.example .env
# .env dosyasını düzenleyip API anahtarlarınızı ekleyin
```

5. **Uygulamayı başlatın**

**Backend API:**
```bash
python main.py
```

**Web Arayüzü:**
```bash
streamlit run streamlit_app.py
```

## 📝 Yapılandırma

`.env` dosyasında aşağıdaki ayarları yapılandırın:

### Zorunlu Ayarlar
```env
# Google Gemini AI
GOOGLE_GEMINI_API_KEY=your-api-key

# Temel Ayarlar
TIMEZONE=Europe/Istanbul
DEFAULT_LANGUAGE=tr
```

### Opsiyonel Ayarlar
```env
# Gmail (Email okuma için)
GMAIL_CLIENT_ID=your-client-id
GMAIL_CLIENT_SECRET=your-client-secret

# Twilio (SMS ve sesli aramalar için)
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
TWILIO_PHONE_NUMBER=+1234567890

# Telegram (Bildirimler için)
TELEGRAM_BOT_TOKEN=your-bot-token
DEFAULT_TELEGRAM_CHAT_ID=your-chat-id

# Slack (Takım bildirimleri için)
SLACK_BOT_TOKEN=your-token
```

## 💡 Kullanım Örnekleri

### Asistan ile Konuşma
- "Bugünkü toplantılarımı göster"
- "Yarın saat 14:00'te müşteri toplantısı planla"
- "Önemli emailleri analiz et"
- "Pazartesi için proje teslimi hatırlatması kur"
- "Bu haftaki boş zamanlarımı göster"

### Email Yönetimi
1. Dashboard'dan "Email Kontrol" butonuna tıklayın
2. Okunmamış emailleri görüntüleyin
3. Önemli emailleri AI ile analiz edin
4. Otomatik yanıt önerileri alın

### Toplantı Planlama
1. Takvim sekmesine gidin
2. "Toplantı Planla" butonuna tıklayın
3. Detayları girin
4. Otomatik hatırlatmalar kurulacaktır

### Hatırlatma Kurma
1. Hatırlatmalar sekmesine gidin
2. Yeni hatırlatma oluşturun
3. Bildirim kanallarını seçin
4. Tekrar ayarlarını yapın

## 🏗️ Proje Yapısı

```
el-chedo-assistant/
├── app/
│   ├── api/           # API endpoint'leri
│   ├── core/          # Temel yapılandırmalar
│   ├── models/        # Veri modelleri
│   ├── services/      # İş mantığı servisleri
│   └── utils/         # Yardımcı fonksiyonlar
├── main.py            # Ana FastAPI uygulaması
├── streamlit_app.py   # Web arayüzü
├── requirements.txt   # Python bağımlılıkları
├── .env.example       # Örnek yapılandırma
└── README.md          # Bu dosya
```

## 🔧 Geliştirme

### Yeni Özellik Ekleme
1. `app/services/` altında yeni servis oluşturun
2. API endpoint'ini `app/api/` altına ekleyin
3. Web arayüzüne `streamlit_app.py` dosyasından ekleyin

### Test Etme
```bash
pytest tests/
```

## 🤝 Destek

Sorularınız veya önerileriniz için:
- Email: info@elchedoproduction.com
- Telefon: +90 XXX XXX XX XX

## 📄 Lisans

Bu proje El Chedo Production için özel olarak geliştirilmiştir.

## 🙏 Teşekkürler

- Google Gemini AI
- OpenAI teknolojileri
- Streamlit ekibi
- FastAPI topluluğu

---

**El Chedo Production** © 2024 - Tüm hakları saklıdır.

Yapay zeka ile güçlendirilmiş iş yönetimi 🚀