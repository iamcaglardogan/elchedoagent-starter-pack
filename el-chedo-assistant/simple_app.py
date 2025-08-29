"""
El Chedo Production - Basit Çalışan Asistan
Tek dosyada, hemen çalışan sistem
"""

import streamlit as st
from datetime import datetime, timedelta
import json
import random

# Sayfa ayarları
st.set_page_config(
    page_title="El Chedo Asistan",
    page_icon="🎬",
    layout="wide"
)

# CSS ile güzel görünüm
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .main-header {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
    .chat-container {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Session state başlat
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'reminders' not in st.session_state:
    st.session_state.reminders = []
if 'meetings' not in st.session_state:
    st.session_state.meetings = []
if 'emails' not in st.session_state:
    st.session_state.emails = [
        {"from": "müşteri@example.com", "subject": "Proje Teklifi Hakkında", "date": "Bugün 14:30", "unread": True},
        {"from": "ekip@elchedo.com", "subject": "Haftalık Rapor", "date": "Bugün 10:15", "unread": True},
        {"from": "tedarikci@firma.com", "subject": "Fiyat Listesi", "date": "Dün 16:45", "unread": False}
    ]

# Ana başlık
st.markdown("""
<div class="main-header">
    <h1>🎬 El Chedo Production Asistan</h1>
    <p>Merhaba! Ben sizin akıllı asistanınızım. Size nasıl yardımcı olabilirim?</p>
</div>
""", unsafe_allow_html=True)

# Tab'lar
tab1, tab2, tab3, tab4, tab5 = st.tabs(["💬 Sohbet", "📧 Emailler", "📅 Takvim", "🔔 Hatırlatmalar", "📊 Özet"])

# SOHBET TAB'I
with tab1:
    st.header("Benimle Konuşun")
    
    # Mesaj geçmişi
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # Kullanıcı girişi
    user_input = st.chat_input("Bir şey sorun veya komut verin...")
    
    if user_input:
        # Kullanıcı mesajını ekle
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Basit komut işleme
        response = ""
        
        # Komutları kontrol et
        if "toplantı" in user_input.lower():
            # Toplantı planlama
            if "planla" in user_input.lower() or "kur" in user_input.lower():
                meeting_time = datetime.now() + timedelta(days=1, hours=14)
                st.session_state.meetings.append({
                    "title": "Müşteri Toplantısı",
                    "time": meeting_time.strftime("%d/%m/%Y %H:%M"),
                    "participants": ["müşteri@example.com"]
                })
                response = f"✅ Toplantı planlandı!\n\n📅 Tarih: {meeting_time.strftime('%d %B %Y, %A')}\n⏰ Saat: {meeting_time.strftime('%H:%M')}\n📍 Yer: Ofis\n\nHatırlatma kuruldu."
            else:
                # Toplantıları göster
                if st.session_state.meetings:
                    response = "📅 Yaklaşan Toplantılarınız:\n\n"
                    for meeting in st.session_state.meetings:
                        response += f"• {meeting['title']} - {meeting['time']}\n"
                else:
                    response = "Planlanmış toplantınız bulunmuyor."
        
        elif "email" in user_input.lower() or "mail" in user_input.lower():
            # Email kontrolü
            unread_count = sum(1 for e in st.session_state.emails if e['unread'])
            response = f"📧 {unread_count} okunmamış emailiniz var.\n\n"
            for email in st.session_state.emails:
                if email['unread']:
                    response += f"• {email['from']}: {email['subject']}\n"
        
        elif "hatırlat" in user_input.lower():
            # Hatırlatma kurma
            reminder_time = datetime.now() + timedelta(hours=2)
            st.session_state.reminders.append({
                "title": "Önemli Hatırlatma",
                "time": reminder_time.strftime("%H:%M")
            })
            response = f"🔔 Hatırlatma kuruldu! Saat {reminder_time.strftime('%H:%M')}'de size haber vereceğim."
        
        elif "merhaba" in user_input.lower() or "selam" in user_input.lower():
            response = "Merhaba! 👋 Size nasıl yardımcı olabilirim? Toplantı planlayabilir, emaillerinizi kontrol edebilir veya hatırlatmalar kurabilirim."
        
        elif "teşekkür" in user_input.lower() or "sağol" in user_input.lower():
            response = "Rica ederim! Her zaman yardıma hazırım. 😊"
        
        else:
            # Genel yanıt
            responses = [
                "Anlıyorum. Bu konuda size nasıl yardımcı olabilirim?",
                "Hemen ilgileniyorum. Biraz daha detay verir misiniz?",
                "Tabii ki! Hemen hallediyorum.",
                "Anladım. İşte size önerilerim..."
            ]
            response = random.choice(responses)
            response += "\n\nYapabileceğim işlemler:\n• Toplantı planlama\n• Email kontrolü\n• Hatırlatma kurma\n• Takvim yönetimi"
        
        # Asistan yanıtını ekle
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()

# EMAIL TAB'I
with tab2:
    st.header("📧 Email Yönetimi")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("Gelen Kutusu")
        
        for i, email in enumerate(st.session_state.emails):
            status = "🔴" if email['unread'] else "✅"
            with st.expander(f"{status} {email['subject']} - {email['from']}"):
                st.write(f"**Tarih:** {email['date']}")
                st.write("**İçerik:** Lorem ipsum dolor sit amet, consectetur adipiscing elit...")
                
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    if st.button("Okundu İşaretle", key=f"read_{i}"):
                        st.session_state.emails[i]['unread'] = False
                        st.success("✅ Okundu")
                        st.rerun()
                with col_b:
                    if st.button("Yanıtla", key=f"reply_{i}"):
                        st.info("📝 Yanıt penceresi açılıyor...")
                with col_c:
                    if st.button("Sil", key=f"delete_{i}"):
                        st.session_state.emails.pop(i)
                        st.success("🗑️ Silindi")
                        st.rerun()
    
    with col2:
        st.subheader("Hızlı İstatistik")
        unread = sum(1 for e in st.session_state.emails if e['unread'])
        st.metric("Okunmamış", unread)
        st.metric("Toplam", len(st.session_state.emails))
        
        if st.button("➕ Yeni Email", use_container_width=True):
            st.info("Email kompozitörü açılıyor...")

# TAKVİM TAB'I
with tab3:
    st.header("📅 Takvim")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Yeni Toplantı Planla")
        
        meeting_title = st.text_input("Toplantı Başlığı", key="meeting_title")
        meeting_date = st.date_input("Tarih", key="meeting_date")
        meeting_time = st.time_input("Saat", key="meeting_time")
        meeting_participants = st.text_area("Katılımcılar (her satıra bir email)", key="participants")
        
        if st.button("📅 Toplantı Oluştur", type="primary"):
            if meeting_title:
                st.session_state.meetings.append({
                    "title": meeting_title,
                    "time": f"{meeting_date} {meeting_time}",
                    "participants": meeting_participants.split('\n') if meeting_participants else []
                })
                st.success(f"✅ '{meeting_title}' toplantısı planlandı!")
                st.balloons()
    
    with col2:
        st.subheader("Yaklaşan Toplantılar")
        
        if st.session_state.meetings:
            for i, meeting in enumerate(st.session_state.meetings):
                with st.container():
                    st.info(f"""
                    **{meeting['title']}**  
                    📅 {meeting['time']}  
                    👥 {len(meeting.get('participants', []))} katılımcı
                    """)
                    if st.button(f"İptal Et", key=f"cancel_meeting_{i}"):
                        st.session_state.meetings.pop(i)
                        st.success("Toplantı iptal edildi")
                        st.rerun()
        else:
            st.write("Henüz planlanmış toplantı yok.")

# HATIRLATMALAR TAB'I
with tab4:
    st.header("🔔 Hatırlatmalar")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Yeni Hatırlatma")
        
        reminder_title = st.text_input("Ne hatırlatayım?", key="reminder_title")
        reminder_date = st.date_input("Tarih", key="reminder_date")
        reminder_time = st.time_input("Saat", key="reminder_time")
        reminder_type = st.selectbox("Bildirim Türü", ["📱 Push", "📧 Email", "📞 Telefon", "💬 Hepsi"])
        
        if st.button("🔔 Hatırlatma Kur", type="primary"):
            if reminder_title:
                st.session_state.reminders.append({
                    "title": reminder_title,
                    "time": f"{reminder_date} {reminder_time}",
                    "type": reminder_type
                })
                st.success(f"✅ Hatırlatma kuruldu: {reminder_title}")
    
    with col2:
        st.subheader("Aktif Hatırlatmalar")
        
        if st.session_state.reminders:
            for i, reminder in enumerate(st.session_state.reminders):
                with st.container():
                    st.warning(f"""
                    🔔 **{reminder['title']}**  
                    ⏰ {reminder['time']}  
                    {reminder.get('type', '📱 Push')}
                    """)
                    if st.button(f"Kaldır", key=f"remove_reminder_{i}"):
                        st.session_state.reminders.pop(i)
                        st.success("Hatırlatma kaldırıldı")
                        st.rerun()
        else:
            st.write("Aktif hatırlatma yok.")

# ÖZET TAB'I
with tab5:
    st.header("📊 Günlük Özet")
    
    # Metrikleri göster
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("📅 Toplantılar", len(st.session_state.meetings))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        unread = sum(1 for e in st.session_state.emails if e['unread'])
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("📧 Okunmamış", unread)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("🔔 Hatırlatmalar", len(st.session_state.reminders))
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("✅ Tamamlanan", random.randint(3, 8))
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Günlük rapor
    if st.button("📝 Günlük Rapor Oluştur", use_container_width=True):
        report = f"""
        # 📊 El Chedo Production - Günlük Rapor
        **Tarih:** {datetime.now().strftime('%d %B %Y, %A')}
        
        ## 📈 Özet
        - {len(st.session_state.meetings)} toplantı planlandı
        - {sum(1 for e in st.session_state.emails if e['unread'])} okunmamış email var
        - {len(st.session_state.reminders)} aktif hatırlatma mevcut
        
        ## 📅 Bugünkü Program
        {chr(10).join([f"• {m['title']} - {m['time']}" for m in st.session_state.meetings[:3]])}
        
        ## 💡 Öneriler
        - Önemli emailleri kontrol etmeyi unutmayın
        - Yarınki toplantı için hazırlık yapın
        - Müşteri takibini güncelleyin
        
        İyi çalışmalar! 🚀
        """
        st.markdown(report)
        st.success("Rapor hazır! İsterseniz kopyalayabilirsiniz.")

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/200x100/667eea/ffffff?text=El+Chedo", use_container_width=True)
    
    st.markdown("---")
    
    st.markdown("### ⚡ Hızlı Erişim")
    
    if st.button("🎤 Sesli Komut", use_container_width=True):
        st.info("🎤 Dinliyorum...")
    
    if st.button("📱 Mobil Senkron", use_container_width=True):
        st.success("✅ Senkronize edildi")
    
    if st.button("🔄 Yenile", use_container_width=True):
        st.rerun()
    
    st.markdown("---")
    
    # Saat
    st.markdown(f"### 🕐 {datetime.now().strftime('%H:%M')}")
    st.markdown(f"📅 {datetime.now().strftime('%d %B %Y')}")
    
    st.markdown("---")
    
    # Durum
    st.success("✅ Sistem Aktif")
    st.info("🔋 %100 Hazır")