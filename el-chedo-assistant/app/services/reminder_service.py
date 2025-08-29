"""
Hatırlatma Servisi
Zamanlanmış hatırlatmalar ve bildirimler
"""

import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.cron import CronTrigger
from loguru import logger
import json
import uuid

from ..core.database import get_db
from ..models.reminder import Reminder
from .notification_service import NotificationService


class ReminderService:
    """Hatırlatma yönetim servisi"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.notification_service = NotificationService()
        self.reminders_cache = {}
        logger.info("Hatırlatma servisi başlatıldı")
    
    async def start_scheduler(self):
        """Zamanlayıcıyı başlat"""
        try:
            # Mevcut hatırlatmaları yükle
            await self._load_existing_reminders()
            
            # Günlük özet için cron job ekle
            self.scheduler.add_job(
                self._send_daily_summary,
                CronTrigger(hour=8, minute=0),  # Her gün sabah 8:00
                id="daily_summary",
                name="Günlük Özet"
            )
            
            # Haftalık özet için cron job ekle
            self.scheduler.add_job(
                self._send_weekly_summary,
                CronTrigger(day_of_week=0, hour=9, minute=0),  # Her Pazartesi 9:00
                id="weekly_summary",
                name="Haftalık Özet"
            )
            
            self.scheduler.start()
            logger.info("Zamanlayıcı başlatıldı")
            
        except Exception as e:
            logger.error(f"Zamanlayıcı başlatma hatası: {str(e)}")
    
    async def stop_scheduler(self):
        """Zamanlayıcıyı durdur"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Zamanlayıcı durduruldu")
    
    async def create_reminder(
        self,
        title: str,
        description: str = "",
        remind_at: datetime = None,
        notification_type: str = "all",
        repeat_type: str = "once",
        priority: str = "normal",
        metadata: Dict = None
    ) -> Reminder:
        """Yeni hatırlatma oluştur"""
        try:
            # Hatırlatma ID'si oluştur
            reminder_id = str(uuid.uuid4())
            
            # Varsayılan zaman (1 saat sonra)
            if not remind_at:
                remind_at = datetime.now() + timedelta(hours=1)
            
            # Hatırlatma objesi oluştur
            reminder = Reminder(
                id=reminder_id,
                title=title,
                description=description,
                remind_at=remind_at,
                notification_type=notification_type,
                repeat_type=repeat_type,
                priority=priority,
                metadata=metadata or {},
                created_at=datetime.now(),
                is_active=True
            )
            
            # Veritabanına kaydet
            # TODO: Veritabanı implementasyonu
            self.reminders_cache[reminder_id] = reminder
            
            # Zamanlayıcıya ekle
            if repeat_type == "once":
                self.scheduler.add_job(
                    self._send_reminder,
                    DateTrigger(run_date=remind_at),
                    args=[reminder_id],
                    id=f"reminder_{reminder_id}",
                    name=title
                )
            elif repeat_type == "daily":
                self.scheduler.add_job(
                    self._send_reminder,
                    CronTrigger(
                        hour=remind_at.hour,
                        minute=remind_at.minute
                    ),
                    args=[reminder_id],
                    id=f"reminder_{reminder_id}",
                    name=title
                )
            elif repeat_type == "weekly":
                self.scheduler.add_job(
                    self._send_reminder,
                    CronTrigger(
                        day_of_week=remind_at.weekday(),
                        hour=remind_at.hour,
                        minute=remind_at.minute
                    ),
                    args=[reminder_id],
                    id=f"reminder_{reminder_id}",
                    name=title
                )
            elif repeat_type == "monthly":
                self.scheduler.add_job(
                    self._send_reminder,
                    CronTrigger(
                        day=remind_at.day,
                        hour=remind_at.hour,
                        minute=remind_at.minute
                    ),
                    args=[reminder_id],
                    id=f"reminder_{reminder_id}",
                    name=title
                )
            
            logger.info(f"Hatırlatma oluşturuldu: {title} - {remind_at}")
            return reminder
            
        except Exception as e:
            logger.error(f"Hatırlatma oluşturma hatası: {str(e)}")
            raise
    
    async def update_reminder(
        self,
        reminder_id: str,
        **updates
    ) -> Optional[Reminder]:
        """Hatırlatmayı güncelle"""
        try:
            reminder = self.reminders_cache.get(reminder_id)
            if not reminder:
                return None
            
            # Güncellemeleri uygula
            for key, value in updates.items():
                if hasattr(reminder, key):
                    setattr(reminder, key, value)
            
            # Zamanlayıcıyı güncelle
            if 'remind_at' in updates:
                # Eski job'ı sil
                try:
                    self.scheduler.remove_job(f"reminder_{reminder_id}")
                except:
                    pass
                
                # Yeni job ekle
                self.scheduler.add_job(
                    self._send_reminder,
                    DateTrigger(run_date=updates['remind_at']),
                    args=[reminder_id],
                    id=f"reminder_{reminder_id}",
                    name=reminder.title
                )
            
            logger.info(f"Hatırlatma güncellendi: {reminder_id}")
            return reminder
            
        except Exception as e:
            logger.error(f"Hatırlatma güncelleme hatası: {str(e)}")
            return None
    
    async def delete_reminder(self, reminder_id: str) -> bool:
        """Hatırlatmayı sil"""
        try:
            # Cache'den sil
            if reminder_id in self.reminders_cache:
                del self.reminders_cache[reminder_id]
            
            # Zamanlayıcıdan sil
            try:
                self.scheduler.remove_job(f"reminder_{reminder_id}")
            except:
                pass
            
            logger.info(f"Hatırlatma silindi: {reminder_id}")
            return True
            
        except Exception as e:
            logger.error(f"Hatırlatma silme hatası: {str(e)}")
            return False
    
    async def get_pending_reminders(self) -> List[Dict[str, Any]]:
        """Bekleyen hatırlatmaları getir"""
        try:
            pending = []
            now = datetime.now()
            
            for reminder_id, reminder in self.reminders_cache.items():
                if reminder.is_active and reminder.remind_at > now:
                    pending.append({
                        "id": reminder.id,
                        "title": reminder.title,
                        "description": reminder.description,
                        "remind_at": reminder.remind_at.isoformat(),
                        "priority": reminder.priority,
                        "time_remaining": str(reminder.remind_at - now)
                    })
            
            # Zamana göre sırala
            pending.sort(key=lambda x: x['remind_at'])
            
            return pending
            
        except Exception as e:
            logger.error(f"Bekleyen hatırlatmaları getirme hatası: {str(e)}")
            return []
    
    async def get_upcoming_reminders(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Yaklaşan hatırlatmaları getir"""
        try:
            upcoming = []
            now = datetime.now()
            limit_time = now + timedelta(hours=hours)
            
            for reminder_id, reminder in self.reminders_cache.items():
                if reminder.is_active and now < reminder.remind_at <= limit_time:
                    upcoming.append({
                        "id": reminder.id,
                        "title": reminder.title,
                        "description": reminder.description,
                        "remind_at": reminder.remind_at.isoformat(),
                        "priority": reminder.priority,
                        "hours_remaining": (reminder.remind_at - now).total_seconds() / 3600
                    })
            
            return upcoming
            
        except Exception as e:
            logger.error(f"Yaklaşan hatırlatmaları getirme hatası: {str(e)}")
            return []
    
    async def _send_reminder(self, reminder_id: str):
        """Hatırlatma bildirimini gönder"""
        try:
            reminder = self.reminders_cache.get(reminder_id)
            if not reminder:
                return
            
            # Bildirim mesajını hazırla
            message = f"""
            🔔 HATIRLATMA: {reminder.title}
            
            {reminder.description}
            
            Öncelik: {reminder.priority.upper()}
            Zaman: {datetime.now().strftime("%H:%M")}
            """
            
            # Bildirimleri gönder
            if reminder.notification_type in ["all", "email"]:
                await self.notification_service.send_email_notification(
                    subject=f"Hatırlatma: {reminder.title}",
                    body=message
                )
            
            if reminder.notification_type in ["all", "sms"]:
                await self.notification_service.send_sms_notification(message)
            
            if reminder.notification_type in ["all", "push"]:
                await self.notification_service.send_push_notification(
                    title=reminder.title,
                    body=reminder.description
                )
            
            if reminder.notification_type in ["all", "voice"]:
                await self.notification_service.send_voice_notification(message)
            
            # Tek seferlik hatırlatmayı deaktif et
            if reminder.repeat_type == "once":
                reminder.is_active = False
            
            logger.info(f"Hatırlatma gönderildi: {reminder.title}")
            
        except Exception as e:
            logger.error(f"Hatırlatma gönderme hatası: {str(e)}")
    
    async def _send_daily_summary(self):
        """Günlük özet gönder"""
        try:
            logger.info("Günlük özet hazırlanıyor...")
            
            # Bugünkü hatırlatmaları al
            todays_reminders = await self.get_upcoming_reminders(hours=16)
            
            if todays_reminders:
                summary = "📅 Bugünkü Hatırlatmalar:\n\n"
                for reminder in todays_reminders:
                    time_str = datetime.fromisoformat(reminder['remind_at']).strftime("%H:%M")
                    summary += f"• {time_str} - {reminder['title']}\n"
                
                # Bildirimi gönder
                await self.notification_service.send_daily_summary(summary)
            
        except Exception as e:
            logger.error(f"Günlük özet gönderme hatası: {str(e)}")
    
    async def _send_weekly_summary(self):
        """Haftalık özet gönder"""
        try:
            logger.info("Haftalık özet hazırlanıyor...")
            
            # Bu haftaki hatırlatmaları al
            weekly_reminders = await self.get_upcoming_reminders(hours=168)
            
            if weekly_reminders:
                summary = "📊 Haftalık Özet:\n\n"
                
                # Günlere göre grupla
                by_day = {}
                for reminder in weekly_reminders:
                    date = datetime.fromisoformat(reminder['remind_at']).date()
                    if date not in by_day:
                        by_day[date] = []
                    by_day[date].append(reminder)
                
                # Özeti oluştur
                for date in sorted(by_day.keys()):
                    summary += f"\n{date.strftime('%d %B %Y, %A')}:\n"
                    for reminder in by_day[date]:
                        time_str = datetime.fromisoformat(reminder['remind_at']).strftime("%H:%M")
                        summary += f"  • {time_str} - {reminder['title']}\n"
                
                # Bildirimi gönder
                await self.notification_service.send_weekly_summary(summary)
            
        except Exception as e:
            logger.error(f"Haftalık özet gönderme hatası: {str(e)}")
    
    async def _load_existing_reminders(self):
        """Mevcut hatırlatmaları yükle"""
        try:
            # TODO: Veritabanından hatırlatmaları yükle
            # Şimdilik örnek hatırlatmalar ekleyelim
            
            # Günlük standup hatırlatması
            await self.create_reminder(
                title="Günlük Standup Toplantısı",
                description="Ekip ile günlük durum değerlendirmesi",
                remind_at=datetime.now().replace(hour=9, minute=30),
                repeat_type="daily",
                priority="high"
            )
            
            # Öğle yemeği hatırlatması
            await self.create_reminder(
                title="Öğle Yemeği Molası",
                description="Yemek molası zamanı",
                remind_at=datetime.now().replace(hour=12, minute=30),
                repeat_type="daily",
                priority="low"
            )
            
            logger.info("Mevcut hatırlatmalar yüklendi")
            
        except Exception as e:
            logger.error(f"Hatırlatmaları yükleme hatası: {str(e)}")


class Reminder:
    """Hatırlatma modeli"""
    
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.title = kwargs.get('title')
        self.description = kwargs.get('description', '')
        self.remind_at = kwargs.get('remind_at')
        self.notification_type = kwargs.get('notification_type', 'all')
        self.repeat_type = kwargs.get('repeat_type', 'once')
        self.priority = kwargs.get('priority', 'normal')
        self.metadata = kwargs.get('metadata', {})
        self.created_at = kwargs.get('created_at', datetime.now())
        self.is_active = kwargs.get('is_active', True)