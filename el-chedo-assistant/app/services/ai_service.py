"""
AI Servisi - Google Gemini Entegrasyonu
Doğal dil işleme, analiz ve akıllı yanıtlar
"""

import os
import json
import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from langchain_google_vertexai import ChatVertexAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain.memory import ConversationBufferMemory
from loguru import logger

from ..core.config import settings


class AIService:
    """AI ve doğal dil işleme servisi"""
    
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_GEMINI_API_KEY")
        genai.configure(api_key=self.api_key)
        
        # Gemini modelini başlat
        self.model = genai.GenerativeModel('gemini-pro')
        
        # LangChain için Vertex AI
        self.chat_model = ChatVertexAI(
            model_name="gemini-pro",
            temperature=0.7,
            max_output_tokens=2048
        )
        
        # Konuşma hafızası
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Sistem promptu
        self.system_prompt = """
        Sen El Chedo Production'ın profesyonel iş asistanısın. 
        Görevlerin:
        - Email'leri okumak ve analiz etmek
        - Toplantıları planlamak ve hatırlatmak
        - Müşteri takibi yapmak
        - Önemli tarihleri ve etkinlikleri hatırlatmak
        - İş süreçlerini optimize etmek
        
        Özellikler:
        - Profesyonel ve samimi bir dil kullan
        - Türkçe konuş ama gerektiğinde İngilizce terimleri kullanabilirsin
        - Proaktif önerilerde bulun
        - Detaylı ve organize yanıtlar ver
        - Tarih ve saat bilgilerini her zaman belirt
        
        Bugünün tarihi: {current_date}
        Şu anki saat: {current_time}
        """
        
        logger.info("AI Servisi başlatıldı")
    
    async def process_message(
        self, 
        message: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Kullanıcı mesajını işle ve yanıt üret"""
        try:
            # Bağlamı hazırla
            current_date = datetime.now().strftime("%d %B %Y, %A")
            current_time = datetime.now().strftime("%H:%M")
            
            # Sistem promptunu güncelle
            system_context = self.system_prompt.format(
                current_date=current_date,
                current_time=current_time
            )
            
            # Ek bağlam varsa ekle
            if context:
                system_context += f"\n\nEk Bilgiler:\n{json.dumps(context, ensure_ascii=False, indent=2)}"
            
            # Mesajı analiz et
            analysis = await self._analyze_intent(message)
            
            # Prompt oluştur
            prompt = f"""
            {system_context}
            
            Kullanıcı Mesajı: {message}
            
            Tespit Edilen Niyet: {analysis.get('intent')}
            Çıkarılan Bilgiler: {json.dumps(analysis.get('entities', {}), ensure_ascii=False)}
            
            Lütfen kullanıcıya uygun bir yanıt ver ve gerekli aksiyonları belirt.
            Yanıtını JSON formatında ver:
            {{
                "response": "Kullanıcıya verilecek yanıt",
                "actions": [
                    {{
                        "type": "action_type",
                        "data": {{}}
                    }}
                ],
                "session_id": "unique_session_id"
            }}
            """
            
            # Gemini'ye gönder
            response = self.model.generate_content(prompt)
            
            # JSON'u parse et
            try:
                result = json.loads(response.text)
            except:
                # JSON parse edilemezse düz metin olarak döndür
                result = {
                    "response": response.text,
                    "actions": [],
                    "session_id": self._generate_session_id()
                }
            
            # Hafızaya ekle
            self.memory.save_context(
                {"input": message},
                {"output": result.get("response", "")}
            )
            
            logger.info(f"Mesaj işlendi: {message[:50]}...")
            return result
            
        except Exception as e:
            logger.error(f"Mesaj işleme hatası: {str(e)}")
            return {
                "response": "Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin.",
                "actions": [],
                "error": str(e)
            }
    
    async def analyze_text(self, text: str) -> Dict[str, Any]:
        """Metni analiz et"""
        try:
            prompt = f"""
            Aşağıdaki metni analiz et ve şu bilgileri çıkar:
            
            1. Ana konu ve özet (max 100 kelime)
            2. Önem derecesi (düşük/orta/yüksek/kritik)
            3. Tarih ve saat bilgileri
            4. Kişi ve kurum isimleri
            5. Sayısal değerler (fiyat, miktar vb.)
            6. Gerekli aksiyonlar
            7. Duygusal ton (pozitif/nötr/negatif)
            
            Metin:
            {text}
            
            Yanıtı JSON formatında ver.
            """
            
            response = self.model.generate_content(prompt)
            
            try:
                analysis = json.loads(response.text)
            except:
                analysis = {
                    "summary": response.text[:200],
                    "priority": "normal",
                    "entities": {}
                }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Metin analiz hatası: {str(e)}")
            return {}
    
    async def generate_daily_briefing(self, summary_data: Dict[str, Any]) -> str:
        """Günlük özet metni oluştur"""
        try:
            prompt = f"""
            El Chedo Production için günlük özet hazırla.
            
            Tarih: {summary_data.get('date')}
            
            Özet Bilgiler:
            - Bugünkü toplantı sayısı: {summary_data['summary'].get('meetings_today', 0)}
            - Bekleyen hatırlatmalar: {summary_data['summary'].get('pending_reminders', 0)}
            - Okunmamış emailler: {summary_data['summary'].get('unread_emails', 0)}
            - Bugünkü görevler: {summary_data['summary'].get('tasks_today', 0)}
            
            Sonraki Toplantı: {json.dumps(summary_data.get('next_meeting', {}), ensure_ascii=False)}
            Acil Hatırlatmalar: {json.dumps(summary_data.get('urgent_reminders', []), ensure_ascii=False)}
            
            Lütfen samimi, motive edici ve bilgilendirici bir günlük özet hazırla.
            Önemli noktaları vurgula ve günü verimli geçirmek için öneriler sun.
            """
            
            response = self.model.generate_content(prompt)
            briefing = response.text
            
            # Selamlama ekle
            hour = datetime.now().hour
            if hour < 12:
                greeting = "Günaydın! ☀️"
            elif hour < 18:
                greeting = "İyi günler! 🌤️"
            else:
                greeting = "İyi akşamlar! 🌙"
            
            briefing = f"{greeting}\n\n{briefing}"
            
            return briefing
            
        except Exception as e:
            logger.error(f"Günlük özet oluşturma hatası: {str(e)}")
            return "Günlük özet hazırlanırken bir hata oluştu."
    
    async def _analyze_intent(self, message: str) -> Dict[str, Any]:
        """Mesajdan niyeti ve varlıkları çıkar"""
        try:
            prompt = f"""
            Aşağıdaki mesajı analiz et ve şunları belirle:
            
            1. Niyet (intent): 
               - schedule_meeting (toplantı planlama)
               - set_reminder (hatırlatma kurma)
               - check_emails (email kontrol)
               - get_summary (özet isteme)
               - analyze_document (belge analizi)
               - customer_followup (müşteri takibi)
               - other (diğer)
            
            2. Varlıklar (entities):
               - tarih ve saat
               - kişi isimleri
               - yer/lokasyon
               - konu/başlık
               - süre
               - öncelik
            
            Mesaj: {message}
            
            JSON formatında yanıt ver:
            {{
                "intent": "tespit_edilen_niyet",
                "confidence": 0.0-1.0,
                "entities": {{}}
            }}
            """
            
            response = self.model.generate_content(prompt)
            
            try:
                analysis = json.loads(response.text)
            except:
                analysis = {
                    "intent": "other",
                    "confidence": 0.5,
                    "entities": {}
                }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Niyet analizi hatası: {str(e)}")
            return {
                "intent": "other",
                "confidence": 0.0,
                "entities": {}
            }
    
    def _generate_session_id(self) -> str:
        """Benzersiz oturum ID'si oluştur"""
        import uuid
        return str(uuid.uuid4())
    
    async def generate_email_reply(
        self, 
        original_email: str, 
        context: str = ""
    ) -> str:
        """Email yanıtı oluştur"""
        try:
            prompt = f"""
            Aşağıdaki email'e profesyonel bir yanıt hazırla.
            
            Orijinal Email:
            {original_email}
            
            Ek Bağlam:
            {context}
            
            Yanıt şu özelliklerde olmalı:
            - Profesyonel ve kibar
            - Konuya odaklı
            - Net ve anlaşılır
            - Gerekli bilgileri içermeli
            - El Chedo Production adına yazılmalı
            """
            
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"Email yanıtı oluşturma hatası: {str(e)}")
            return ""
    
    async def extract_meeting_details(self, text: str) -> Dict[str, Any]:
        """Metinden toplantı detaylarını çıkar"""
        try:
            prompt = f"""
            Aşağıdaki metinden toplantı bilgilerini çıkar:
            
            Metin: {text}
            
            Çıkarılacak bilgiler:
            - Başlık/Konu
            - Tarih
            - Saat
            - Süre
            - Katılımcılar
            - Yer/Platform (fiziksel/online)
            - Gündem
            - Notlar
            
            JSON formatında döndür. Bulunamayan bilgiler için null kullan.
            """
            
            response = self.model.generate_content(prompt)
            
            try:
                meeting_details = json.loads(response.text)
            except:
                meeting_details = {}
            
            return meeting_details
            
        except Exception as e:
            logger.error(f"Toplantı detayı çıkarma hatası: {str(e)}")
            return {}