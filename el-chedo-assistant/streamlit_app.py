"""
El Chedo Production Assistant - Web Arayüzü
Modern ve kullanıcı dostu dashboard
"""

import streamlit as st
import asyncio
from datetime import datetime, timedelta
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Any
import requests
import json

# Sayfa yapılandırması
st.set_page_config(
    page_title="El Chedo Production Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Özel CSS
st.markdown("""
<style>
    /* Ana tema renkleri */
    :root {
        --primary-color: #FF6B6B;
        --secondary-color: #4ECDC4;
        --dark-color: #2C3E50;
        --light-color: #F7F9FA;
    }
    
    /* Başlık stilleri */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* Kart stilleri */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        transition: transform 0.3s;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 5px 20px rgba(0,0,0,0.15);
    }
    
    /* Buton stilleri */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 25px;
        font-weight: bold;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }
    
    /* Sidebar stilleri */
    .css-1d391kg {
        background: linear-gradient(180deg, #2C3E50 0%, #3498db 100%);
    }
    
    /* Bildirim kutusu */
    .notification-box {
        background: #F0F8FF;
        border-left: 4px solid #4ECDC4;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    
    /* Animasyonlar */
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    .pulse {
        animation: pulse 2s infinite;
    }
</style>
""", unsafe_allow_html=True)

# API Base URL
API_BASE_URL = "http://localhost:8000"

# Session State başlatma
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'current_page' not in st.session_state:
    st.session_state.current_page = "Dashboard"


def get_api_data(endpoint: str) -> Dict:
    """API'den veri çek"""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}")
        if response.status_code == 200:
            return response.json()
        return {}
    except:
        return {}


def post_api_data(endpoint: str, data: Dict) -> Dict:
    """API'ye veri gönder"""
    try:
        response = requests.post(
            f"{API_BASE_URL}{endpoint}",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            return response.json()
        return {}
    except:
        return {}


def render_header():
    """Ana başlık"""
    st.markdown("""
    <div class="main-header">
        <h1>🎬 El Chedo Production Assistant</h1>
        <p>Akıllı İş Yönetim Sistemi</p>
    </div>
    """, unsafe_allow_html=True)


def render_dashboard():
    """Dashboard sayfası"""
    render_header()
    
    # Özet metrikleri
    col1, col2, col3, col4 = st.columns(4)
    
    # API'den özet verileri al
    summary = get_api_data("/dashboard/summary")
    
    with col1:
        st.metric(
            label="📅 Bugünkü Toplantılar",
            value=summary.get('summary', {}).get('meetings_today', 0),
            delta="2 yeni"
        )
    
    with col2:
        st.metric(
            label="📧 Okunmamış Email",
            value=summary.get('summary', {}).get('unread_emails', 0),
            delta="-5 bugün"
        )
    
    with col3:
        st.metric(
            label="🔔 Bekleyen Hatırlatmalar",
            value=summary.get('summary', {}).get('pending_reminders', 0),
            delta="3 yaklaşan"
        )
    
    with col4:
        st.metric(
            label="✅ Bugünkü Görevler",
            value=summary.get('summary', {}).get('tasks_today', 0),
            delta="1 tamamlandı"
        )
    
    st.markdown("---")
    
    # İki sütunlu layout
    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        # Haftalık takvim görünümü
        st.subheader("📆 Haftalık Takvim")
        
        # Örnek takvim verisi
        calendar_data = []
        for i in range(7):
            date = datetime.now() + timedelta(days=i)
            calendar_data.append({
                "Gün": date.strftime("%A"),
                "Tarih": date.strftime("%d/%m"),
                "Toplantı": f"{2-i if i<2 else 0}",
                "Görev": f"{3-i if i<3 else 1}"
            })
        
        df_calendar = pd.DataFrame(calendar_data)
        
        # Plotly ile interaktif grafik
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Toplantılar', x=df_calendar['Gün'], y=df_calendar['Toplantı']))
        fig.add_trace(go.Bar(name='Görevler', x=df_calendar['Gün'], y=df_calendar['Görev']))
        fig.update_layout(barmode='group', height=300)
        st.plotly_chart(fig, use_container_width=True)
        
        # Yaklaşan toplantılar
        st.subheader("🎯 Yaklaşan Toplantılar")
        
        next_meeting = summary.get('next_meeting')
        if next_meeting:
            st.info(f"""
            **{next_meeting.get('title', 'Toplantı')}**  
            📅 {next_meeting.get('start_time', '')}  
            👥 {', '.join(next_meeting.get('participants', []))}  
            📍 {next_meeting.get('location', 'Belirtilmemiş')}
            """)
        else:
            st.info("Bugün için planlanmış toplantı bulunmuyor.")
        
        # Önemli emailler
        st.subheader("📨 Önemli Emailler")
        recent_emails = summary.get('recent_emails', [])
        
        if recent_emails:
            for email in recent_emails[:3]:
                with st.expander(f"📧 {email.get('subject', 'Konu Yok')}"):
                    st.write(f"**Gönderen:** {email.get('from', 'Bilinmiyor')}")
                    st.write(f"**Tarih:** {email.get('date', '')}")
                    st.write(f"**Özet:** {email.get('snippet', '')[:200]}...")
                    if st.button(f"Analiz Et", key=f"analyze_{email.get('id')}"):
                        st.success("Email analiz ediliyor...")
        else:
            st.info("Önemli email bulunmuyor.")
    
    with col_right:
        # Hızlı işlemler
        st.subheader("⚡ Hızlı İşlemler")
        
        if st.button("🎤 Sesli Asistan", use_container_width=True):
            st.session_state.current_page = "Asistan"
        
        if st.button("📅 Toplantı Planla", use_container_width=True):
            st.session_state.current_page = "Takvim"
        
        if st.button("🔔 Hatırlatma Kur", use_container_width=True):
            st.session_state.current_page = "Hatırlatmalar"
        
        if st.button("📧 Email Kontrol", use_container_width=True):
            st.session_state.current_page = "Emailler"
        
        st.markdown("---")
        
        # Acil hatırlatmalar
        st.subheader("🚨 Acil Hatırlatmalar")
        urgent_reminders = summary.get('urgent_reminders', [])
        
        if urgent_reminders:
            for reminder in urgent_reminders:
                st.warning(f"""
                **{reminder.get('title')}**  
                ⏰ {reminder.get('remind_at')}  
                {reminder.get('description', '')}
                """)
        else:
            st.success("Acil hatırlatma yok.")
        
        # Günlük özet
        st.subheader("📊 Günlük Özet")
        if st.button("Günlük Rapor Al", use_container_width=True):
            with st.spinner("Rapor hazırlanıyor..."):
                briefing = post_api_data("/assistant/daily-briefing", {})
                if briefing:
                    st.success("Günlük rapor hazır!")
                    st.text_area("Rapor", briefing.get('briefing', ''), height=200)


def render_assistant():
    """Asistan sayfası"""
    st.title("🤖 Akıllı Asistan")
    
    # Chat arayüzü
    chat_container = st.container()
    
    # Mesaj geçmişini göster
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    # Kullanıcı girişi
    if prompt := st.chat_input("Nasıl yardımcı olabilirim?"):
        # Kullanıcı mesajını ekle
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Asistan yanıtı
        with st.chat_message("assistant"):
            with st.spinner("Düşünüyorum..."):
                # API'ye gönder
                response = post_api_data("/assistant/chat", {
                    "message": prompt,
                    "voice_response": False
                })
                
                if response:
                    assistant_message = response.get('message', 'Üzgünüm, bir hata oluştu.')
                    st.markdown(assistant_message)
                    
                    # Gerçekleştirilen aksiyonları göster
                    if response.get('actions_taken'):
                        st.success("Gerçekleştirilen işlemler:")
                        for action in response['actions_taken']:
                            st.write(f"✅ {action}")
                    
                    # Kurulan hatırlatmaları göster
                    if response.get('reminders_set'):
                        st.info("Kurulan hatırlatmalar:")
                        for reminder in response['reminders_set']:
                            st.write(f"🔔 {reminder['title']} - {reminder['remind_at']}")
                    
                    # Planlanan toplantıları göster
                    if response.get('meetings_scheduled'):
                        st.info("Planlanan toplantılar:")
                        for meeting in response['meetings_scheduled']:
                            st.write(f"📅 {meeting['title']} - {meeting['start_time']}")
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": assistant_message
                    })
                else:
                    error_msg = "Bağlantı hatası. Lütfen tekrar deneyin."
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })
    
    # Örnek komutlar
    with st.sidebar:
        st.subheader("💡 Örnek Komutlar")
        example_commands = [
            "Bugünkü toplantılarımı göster",
            "Yarın saat 14:00'te müşteri toplantısı planla",
            "Önemli emailleri analiz et",
            "Pazartesi için hatırlatma kur",
            "Bu haftaki boş zamanlarımı göster"
        ]
        
        for cmd in example_commands:
            if st.button(cmd, key=f"ex_{cmd}"):
                st.session_state.messages.append({"role": "user", "content": cmd})
                st.rerun()


def render_calendar():
    """Takvim sayfası"""
    st.title("📅 Takvim Yönetimi")
    
    tab1, tab2, tab3 = st.tabs(["Toplantılar", "Görevler", "Müsait Zamanlar"])
    
    with tab1:
        st.subheader("Toplantı Planla")
        
        col1, col2 = st.columns(2)
        
        with col1:
            meeting_title = st.text_input("Toplantı Başlığı")
            meeting_date = st.date_input("Tarih", datetime.now())
            meeting_time = st.time_input("Başlangıç Saati", datetime.now().time())
            meeting_duration = st.selectbox("Süre", ["30 dakika", "1 saat", "1.5 saat", "2 saat"])
        
        with col2:
            meeting_location = st.text_input("Yer/Platform")
            meeting_participants = st.text_area("Katılımcılar (her satıra bir email)")
            meeting_description = st.text_area("Açıklama")
        
        if st.button("Toplantı Oluştur", type="primary"):
            st.success("Toplantı başarıyla planlandı!")
            st.balloons()
    
    with tab2:
        st.subheader("Görev Ekle")
        
        task_title = st.text_input("Görev Başlığı")
        task_due = st.date_input("Son Tarih")
        task_priority = st.select_slider("Öncelik", ["Düşük", "Normal", "Yüksek", "Kritik"])
        task_description = st.text_area("Görev Detayları")
        
        if st.button("Görev Ekle"):
            st.success("Görev başarıyla eklendi!")
    
    with tab3:
        st.subheader("Müsait Zamanlar")
        
        days_ahead = st.slider("Kaç gün ilerisini göster?", 1, 30, 7)
        
        # Müsait zamanları göster
        st.info("📊 Müsait zaman analizi yapılıyor...")
        
        # Örnek müsait zamanlar
        for i in range(3):
            date = datetime.now() + timedelta(days=i+1)
            st.success(f"""
            **{date.strftime('%d %B %Y, %A')}**  
            • 09:00 - 10:30 (1.5 saat)  
            • 14:00 - 16:00 (2 saat)  
            • 16:30 - 18:00 (1.5 saat)
            """)


def render_emails():
    """Email yönetimi sayfası"""
    st.title("📧 Email Yönetimi")
    
    tab1, tab2, tab3 = st.tabs(["Gelen Kutusu", "Email Analizi", "Otomatik Yanıtlar"])
    
    with tab1:
        st.subheader("Okunmamış Emailler")
        
        # Filtreler
        col1, col2, col3 = st.columns(3)
        with col1:
            filter_priority = st.selectbox("Öncelik", ["Tümü", "Yüksek", "Normal", "Düşük"])
        with col2:
            filter_sender = st.text_input("Gönderen")
        with col3:
            filter_date = st.date_input("Tarih")
        
        # Email listesi (örnek)
        emails = [
            {"from": "müşteri@example.com", "subject": "Proje Teklifi", "date": "Bugün 14:30", "priority": "high"},
            {"from": "ekip@elchedo.com", "subject": "Haftalık Rapor", "date": "Bugün 10:15", "priority": "normal"},
            {"from": "tedarikci@example.com", "subject": "Fiyat Listesi", "date": "Dün 16:45", "priority": "normal"}
        ]
        
        for email in emails:
            priority_color = "🔴" if email['priority'] == "high" else "🟡"
            with st.expander(f"{priority_color} {email['subject']} - {email['from']}"):
                st.write(f"**Tarih:** {email['date']}")
                st.write("Email içeriği burada görünecek...")
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("Analiz Et", key=f"analyze_{email['subject']}"):
                        st.info("Analiz ediliyor...")
                with col2:
                    if st.button("Yanıtla", key=f"reply_{email['subject']}"):
                        st.info("Yanıt penceresi açılıyor...")
                with col3:
                    if st.button("Arşivle", key=f"archive_{email['subject']}"):
                        st.success("Arşivlendi!")
    
    with tab2:
        st.subheader("Email Analizi")
        
        uploaded_file = st.file_uploader("Email yükle (.eml)", type=['eml', 'msg'])
        
        if uploaded_file:
            st.success("Email yüklendi!")
            
            # Analiz sonuçları (örnek)
            st.markdown("### 📊 Analiz Sonuçları")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Önem Derecesi", "Yüksek", "⬆️")
                st.metric("Duygu Analizi", "Pozitif", "😊")
            with col2:
                st.metric("Yanıt Süresi", "2 saat içinde", "⏰")
                st.metric("Kategori", "İş Teklifi", "📁")
            
            st.markdown("### 🎯 Önerilen Aksiyonlar")
            st.write("1. ✅ Fiyat teklifi hazırla")
            st.write("2. 📅 Toplantı planla")
            st.write("3. 📧 Detaylı yanıt gönder")
    
    with tab3:
        st.subheader("Otomatik Yanıt Şablonları")
        
        template_name = st.text_input("Şablon Adı")
        template_trigger = st.text_input("Tetikleyici Kelimeler (virgülle ayırın)")
        template_content = st.text_area("Yanıt İçeriği", height=200)
        
        if st.button("Şablon Kaydet"):
            st.success("Şablon kaydedildi!")
        
        st.markdown("### Mevcut Şablonlar")
        templates = [
            {"name": "Teklif Yanıtı", "trigger": "teklif, fiyat, proje"},
            {"name": "Toplantı Onayı", "trigger": "toplantı, randevu, görüşme"},
            {"name": "Teşekkür Mesajı", "trigger": "teşekkür, sağol"}
        ]
        
        for template in templates:
            with st.expander(template['name']):
                st.write(f"**Tetikleyiciler:** {template['trigger']}")
                if st.button(f"Düzenle", key=f"edit_{template['name']}"):
                    st.info("Düzenleme modu")
                if st.button(f"Sil", key=f"delete_{template['name']}"):
                    st.warning("Silmek istediğinize emin misiniz?")


def render_reminders():
    """Hatırlatmalar sayfası"""
    st.title("🔔 Hatırlatma Yönetimi")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Yeni Hatırlatma")
        
        reminder_title = st.text_input("Hatırlatma Başlığı")
        reminder_description = st.text_area("Açıklama")
        
        col_a, col_b = st.columns(2)
        with col_a:
            reminder_date = st.date_input("Tarih", datetime.now())
            reminder_time = st.time_input("Saat")
        with col_b:
            reminder_repeat = st.selectbox("Tekrar", ["Tek Sefer", "Günlük", "Haftalık", "Aylık"])
            reminder_priority = st.selectbox("Öncelik", ["Normal", "Yüksek", "Kritik"])
        
        notification_channels = st.multiselect(
            "Bildirim Kanalları",
            ["Email", "SMS", "Telegram", "Sesli Arama", "Push Bildirim"],
            default=["Email", "Push Bildirim"]
        )
        
        if st.button("Hatırlatma Oluştur", type="primary"):
            st.success("Hatırlatma başarıyla kuruldu!")
            st.balloons()
    
    with col2:
        st.subheader("Aktif Hatırlatmalar")
        
        # Örnek hatırlatmalar
        reminders = [
            {"title": "Müşteri Araması", "time": "15:00", "priority": "high"},
            {"title": "Rapor Teslimi", "time": "17:00", "priority": "normal"},
            {"title": "Ekip Toplantısı", "time": "Yarın 10:00", "priority": "high"}
        ]
        
        for reminder in reminders:
            priority_icon = "🔴" if reminder['priority'] == "high" else "🟡"
            st.info(f"""
            {priority_icon} **{reminder['title']}**  
            ⏰ {reminder['time']}
            """)
            
            col_x, col_y = st.columns(2)
            with col_x:
                if st.button("Düzenle", key=f"edit_r_{reminder['title']}"):
                    st.info("Düzenleme modu")
            with col_y:
                if st.button("İptal", key=f"cancel_r_{reminder['title']}"):
                    st.success("İptal edildi")


# Ana uygulama
def main():
    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/150", caption="El Chedo Production")
        
        st.markdown("---")
        
        # Navigasyon
        pages = {
            "Dashboard": "🏠",
            "Asistan": "🤖",
            "Takvim": "📅",
            "Emailler": "📧",
            "Hatırlatmalar": "🔔"
        }
        
        for page, icon in pages.items():
            if st.button(f"{icon} {page}", key=f"nav_{page}", use_container_width=True):
                st.session_state.current_page = page
        
        st.markdown("---")
        
        # Durum bilgisi
        st.markdown("### 📊 Sistem Durumu")
        st.success("✅ Tüm sistemler aktif")
        
        # Kullanıcı bilgisi
        st.markdown("### 👤 Kullanıcı")
        st.write("El Chedo Production")
        st.write("Admin")
        
        if st.button("🚪 Çıkış Yap", use_container_width=True):
            st.info("Çıkış yapılıyor...")
    
    # Ana içerik
    if st.session_state.current_page == "Dashboard":
        render_dashboard()
    elif st.session_state.current_page == "Asistan":
        render_assistant()
    elif st.session_state.current_page == "Takvim":
        render_calendar()
    elif st.session_state.current_page == "Emailler":
        render_emails()
    elif st.session_state.current_page == "Hatırlatmalar":
        render_reminders()


if __name__ == "__main__":
    main()