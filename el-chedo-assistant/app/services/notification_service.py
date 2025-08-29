"""
Bildirim Servisi
Çoklu kanal üzerinden bildirim gönderme (Email, SMS, Sesli, Push)
"""

import os
import asyncio
from datetime import datetime
from typing import List, Dict, Any, Optional
from gtts import gTTS
import pyttsx3
from twilio.rest import Client
from telegram import Bot
from slack_sdk import WebClient
from loguru import logger
import tempfile
import base64

from ..core.config import settings


class NotificationService:
    """Çoklu kanal bildirim servisi"""
    
    def __init__(self):
        # Twilio (SMS ve Sesli arama)
        self.twilio_client = None
        self.twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
        if os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN"):
            self.twilio_client = Client(
                os.getenv("TWILIO_ACCOUNT_SID"),
                os.getenv("TWILIO_AUTH_TOKEN")
            )
        
        # Telegram
        self.telegram_bot = None
        if os.getenv("TELEGRAM_BOT_TOKEN"):
            self.telegram_bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
        
        # Slack
        self.slack_client = None
        if os.getenv("SLACK_BOT_TOKEN"):
            self.slack_client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))
        
        # Text-to-Speech motoru
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)  # Konuşma hızı
        self.tts_engine.setProperty('volume', 1.0)  # Ses seviyesi
        
        # Türkçe ses için ayarlar
        voices = self.tts_engine.getProperty('voices')
        for voice in voices:
            if 'turkish' in voice.name.lower() or 'tr' in voice.id.lower():
                self.tts_engine.setProperty('voice', voice.id)
                break
        
        logger.info("Bildirim servisi başlatıldı")
    
    async def send_notification(
        self,
        message: str,
        channels: List[str] = None,
        priority: str = "normal",
        metadata: Dict = None
    ) -> Dict[str, bool]:
        """Tüm kanallara bildirim gönder"""
        results = {}
        
        if not channels:
            channels = ["email", "sms", "push"]
        
        tasks = []
        if "email" in channels:
            tasks.append(self.send_email_notification(
                subject=f"El Chedo Production - {priority.upper()} Bildirim",
                body=message,
                metadata=metadata
            ))
        
        if "sms" in channels:
            tasks.append(self.send_sms_notification(message, metadata))
        
        if "telegram" in channels:
            tasks.append(self.send_telegram_notification(message, metadata))
        
        if "slack" in channels:
            tasks.append(self.send_slack_notification(message, metadata))
        
        if "voice" in channels:
            tasks.append(self.send_voice_notification(message, metadata))
        
        if "push" in channels:
            tasks.append(self.send_push_notification(
                title="El Chedo Production",
                body=message,
                metadata=metadata
            ))
        
        # Tüm bildirimleri paralel gönder
        if tasks:
            results_list = await asyncio.gather(*tasks, return_exceptions=True)
            for i, channel in enumerate(channels):
                results[channel] = not isinstance(results_list[i], Exception)
        
        return results
    
    async def send_email_notification(
        self,
        subject: str,
        body: str,
        to: str = None,
        metadata: Dict = None
    ) -> bool:
        """Email bildirimi gönder"""
        try:
            # TODO: Email servisi entegrasyonu
            # Şimdilik sadece log
            logger.info(f"Email gönderildi: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Email gönderme hatası: {str(e)}")
            return False
    
    async def send_sms_notification(
        self,
        message: str,
        to: str = None,
        metadata: Dict = None
    ) -> bool:
        """SMS bildirimi gönder"""
        try:
            if not self.twilio_client:
                logger.warning("Twilio yapılandırılmamış")
                return False
            
            # Varsayılan numara
            if not to:
                to = os.getenv("DEFAULT_PHONE_NUMBER", "+905551234567")
            
            # SMS gönder
            sms = self.twilio_client.messages.create(
                body=message[:160],  # SMS karakter limiti
                from_=self.twilio_phone,
                to=to
            )
            
            logger.info(f"SMS gönderildi: {sms.sid}")
            return True
            
        except Exception as e:
            logger.error(f"SMS gönderme hatası: {str(e)}")
            return False
    
    async def send_voice_notification(
        self,
        message: str,
        to: str = None,
        language: str = "tr",
        metadata: Dict = None
    ) -> bool:
        """Sesli bildirim gönder (TTS + Telefon)"""
        try:
            # TTS ile ses dosyası oluştur
            audio_file = await self.generate_voice_file(message, language)
            
            if self.twilio_client and to:
                # Twilio ile sesli arama yap
                call = self.twilio_client.calls.create(
                    twiml=f'<Response><Play>{audio_file}</Play></Response>',
                    from_=self.twilio_phone,
                    to=to or os.getenv("DEFAULT_PHONE_NUMBER")
                )
                logger.info(f"Sesli arama başlatıldı: {call.sid}")
            else:
                # Lokal olarak çal
                self.tts_engine.say(message)
                self.tts_engine.runAndWait()
                logger.info("Sesli bildirim (lokal) tamamlandı")
            
            return True
            
        except Exception as e:
            logger.error(f"Sesli bildirim hatası: {str(e)}")
            return False
    
    async def send_telegram_notification(
        self,
        message: str,
        chat_id: str = None,
        metadata: Dict = None
    ) -> bool:
        """Telegram bildirimi gönder"""
        try:
            if not self.telegram_bot:
                logger.warning("Telegram bot yapılandırılmamış")
                return False
            
            # Varsayılan chat ID
            if not chat_id:
                chat_id = os.getenv("DEFAULT_TELEGRAM_CHAT_ID")
            
            if not chat_id:
                logger.warning("Telegram chat ID belirtilmemiş")
                return False
            
            # Mesajı gönder
            await self.telegram_bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode='Markdown'
            )
            
            logger.info(f"Telegram mesajı gönderildi: {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Telegram gönderme hatası: {str(e)}")
            return False
    
    async def send_slack_notification(
        self,
        message: str,
        channel: str = None,
        metadata: Dict = None
    ) -> bool:
        """Slack bildirimi gönder"""
        try:
            if not self.slack_client:
                logger.warning("Slack yapılandırılmamış")
                return False
            
            # Varsayılan kanal
            if not channel:
                channel = os.getenv("DEFAULT_SLACK_CHANNEL", "#general")
            
            # Mesajı gönder
            response = self.slack_client.chat_postMessage(
                channel=channel,
                text=message,
                username="El Chedo Assistant",
                icon_emoji=":robot_face:"
            )
            
            logger.info(f"Slack mesajı gönderildi: {channel}")
            return True
            
        except Exception as e:
            logger.error(f"Slack gönderme hatası: {str(e)}")
            return False
    
    async def send_push_notification(
        self,
        title: str,
        body: str,
        metadata: Dict = None
    ) -> bool:
        """Push notification gönder (Web/Mobil)"""
        try:
            # TODO: Firebase Cloud Messaging veya OneSignal entegrasyonu
            logger.info(f"Push notification: {title}")
            return True
            
        except Exception as e:
            logger.error(f"Push notification hatası: {str(e)}")
            return False
    
    async def generate_voice_file(
        self,
        text: str,
        language: str = "tr"
    ) -> str:
        """Metinden ses dosyası oluştur"""
        try:
            # Geçici dosya oluştur
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                # gTTS ile ses oluştur
                tts = gTTS(text=text, lang=language, slow=False)
                tts.save(tmp_file.name)
                
                logger.info(f"Ses dosyası oluşturuldu: {tmp_file.name}")
                return tmp_file.name
                
        except Exception as e:
            logger.error(f"Ses dosyası oluşturma hatası: {str(e)}")
            return ""
    
    async def generate_voice_response(
        self,
        text: str,
        callback_url: str = None
    ):
        """Asenkron ses yanıtı oluştur"""
        try:
            # Ses dosyasını oluştur
            audio_file = await self.generate_voice_file(text)
            
            if audio_file and callback_url:
                # TODO: Callback URL'e ses dosyasını gönder
                pass
            
            logger.info("Ses yanıtı oluşturuldu")
            
        except Exception as e:
            logger.error(f"Ses yanıtı oluşturma hatası: {str(e)}")
    
    async def send_daily_summary(self, summary: str):
        """Günlük özet gönder"""
        try:
            # Tüm kanallara gönder
            await self.send_notification(
                message=summary,
                channels=["email", "telegram", "slack"],
                priority="normal",
                metadata={"type": "daily_summary"}
            )
            
            logger.info("Günlük özet gönderildi")
            
        except Exception as e:
            logger.error(f"Günlük özet gönderme hatası: {str(e)}")
    
    async def send_weekly_summary(self, summary: str):
        """Haftalık özet gönder"""
        try:
            # Email olarak gönder
            await self.send_email_notification(
                subject="El Chedo Production - Haftalık Özet",
                body=summary,
                metadata={"type": "weekly_summary"}
            )
            
            logger.info("Haftalık özet gönderildi")
            
        except Exception as e:
            logger.error(f"Haftalık özet gönderme hatası: {str(e)}")
    
    async def send_urgent_alert(
        self,
        title: str,
        message: str,
        metadata: Dict = None
    ):
        """Acil uyarı gönder"""
        try:
            # Tüm kanallara acil bildirim
            await self.send_notification(
                message=f"🚨 ACİL: {title}\n\n{message}",
                channels=["sms", "telegram", "slack", "voice"],
                priority="critical",
                metadata=metadata
            )
            
            logger.warning(f"Acil uyarı gönderildi: {title}")
            
        except Exception as e:
            logger.error(f"Acil uyarı gönderme hatası: {str(e)}")
    
    async def send_meeting_reminder(
        self,
        meeting: Dict[str, Any],
        minutes_before: int = 15
    ):
        """Toplantı hatırlatması gönder"""
        try:
            message = f"""
            📅 Toplantı Hatırlatması
            
            Konu: {meeting.get('title')}
            Zaman: {meeting.get('start_time').strftime('%H:%M')}
            Yer: {meeting.get('location', 'Belirtilmemiş')}
            Katılımcılar: {', '.join(meeting.get('participants', []))}
            
            Toplantınız {minutes_before} dakika sonra başlayacak!
            """
            
            await self.send_notification(
                message=message,
                channels=["push", "telegram"],
                priority="high",
                metadata={"meeting_id": meeting.get('id')}
            )
            
            logger.info(f"Toplantı hatırlatması gönderildi: {meeting.get('title')}")
            
        except Exception as e:
            logger.error(f"Toplantı hatırlatması gönderme hatası: {str(e)}")
    
    async def send_daily_briefing(
        self,
        briefing_text: str,
        channels: List[str] = None
    ):
        """Günlük brifing gönder"""
        try:
            if not channels:
                channels = ["email", "voice"]
            
            # Sabah brifingi olarak gönder
            await self.send_notification(
                message=briefing_text,
                channels=channels,
                priority="normal",
                metadata={"type": "daily_briefing", "time": datetime.now().isoformat()}
            )
            
            logger.info("Günlük brifing gönderildi")
            
        except Exception as e:
            logger.error(f"Günlük brifing gönderme hatası: {str(e)}")