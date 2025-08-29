"""
Takvim ve Toplantı Yönetim Servisi
Google Calendar entegrasyonu ile takvim yönetimi
"""

import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pytz
from loguru import logger

from ..core.config import settings
from ..services.ai_service import AIService


class CalendarService:
    """Takvim yönetim servisi"""
    
    def __init__(self):
        self.service = None
        self.ai_service = AIService()
        self.timezone = pytz.timezone(os.getenv("TIMEZONE", "Europe/Istanbul"))
        self._initialize_service()
    
    def _initialize_service(self):
        """Google Calendar servisini başlat"""
        try:
            # TODO: OAuth2 kimlik doğrulaması implementasyonu
            # Şimdilik mock service kullanıyoruz
            self.meetings_cache = []
            self.tasks_cache = []
            logger.info("Takvim servisi başlatıldı (Mock Mode)")
            
        except Exception as e:
            logger.error(f"Takvim servisi başlatma hatası: {str(e)}")
    
    async def schedule_meeting(
        self,
        title: str,
        start_time: datetime,
        end_time: datetime = None,
        participants: List[str] = None,
        description: str = "",
        location: str = "",
        meeting_type: str = "physical",
        reminder_minutes: int = 15
    ) -> Dict[str, Any]:
        """Toplantı planla"""
        try:
            # Varsayılan bitiş zamanı (1 saat)
            if not end_time:
                end_time = start_time + timedelta(hours=1)
            
            # Toplantı objesi oluştur
            meeting = {
                "id": f"meeting_{datetime.now().timestamp()}",
                "title": title,
                "start_time": start_time,
                "end_time": end_time,
                "participants": participants or [],
                "description": description,
                "location": location,
                "meeting_type": meeting_type,
                "reminder_minutes": reminder_minutes,
                "created_at": datetime.now(),
                "status": "scheduled"
            }
            
            # Google Calendar'a ekle (gerçek implementasyon)
            if self.service:
                event = {
                    'summary': title,
                    'location': location,
                    'description': description,
                    'start': {
                        'dateTime': start_time.isoformat(),
                        'timeZone': str(self.timezone),
                    },
                    'end': {
                        'dateTime': end_time.isoformat(),
                        'timeZone': str(self.timezone),
                    },
                    'attendees': [{'email': email} for email in participants] if participants else [],
                    'reminders': {
                        'useDefault': False,
                        'overrides': [
                            {'method': 'email', 'minutes': reminder_minutes},
                            {'method': 'popup', 'minutes': reminder_minutes},
                        ],
                    },
                }
                
                # Calendar API çağrısı
                # event = self.service.events().insert(calendarId='primary', body=event).execute()
                # meeting['calendar_id'] = event.get('id')
            
            # Cache'e ekle
            self.meetings_cache.append(meeting)
            
            logger.info(f"Toplantı planlandı: {title} - {start_time}")
            return meeting
            
        except Exception as e:
            logger.error(f"Toplantı planlama hatası: {str(e)}")
            raise
    
    async def update_meeting(
        self,
        meeting_id: str,
        **updates
    ) -> Optional[Dict[str, Any]]:
        """Toplantıyı güncelle"""
        try:
            # Cache'den bul
            for meeting in self.meetings_cache:
                if meeting['id'] == meeting_id:
                    # Güncellemeleri uygula
                    for key, value in updates.items():
                        if key in meeting:
                            meeting[key] = value
                    
                    # Google Calendar'da güncelle
                    if self.service and 'calendar_id' in meeting:
                        # TODO: Calendar API güncelleme çağrısı
                        pass
                    
                    logger.info(f"Toplantı güncellendi: {meeting_id}")
                    return meeting
            
            return None
            
        except Exception as e:
            logger.error(f"Toplantı güncelleme hatası: {str(e)}")
            return None
    
    async def cancel_meeting(self, meeting_id: str) -> bool:
        """Toplantıyı iptal et"""
        try:
            # Cache'den bul ve durumu güncelle
            for meeting in self.meetings_cache:
                if meeting['id'] == meeting_id:
                    meeting['status'] = 'cancelled'
                    
                    # Google Calendar'dan sil
                    if self.service and 'calendar_id' in meeting:
                        # TODO: Calendar API silme çağrısı
                        pass
                    
                    # Katılımcılara bildirim gönder
                    # TODO: Bildirim servisi entegrasyonu
                    
                    logger.info(f"Toplantı iptal edildi: {meeting_id}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Toplantı iptal etme hatası: {str(e)}")
            return False
    
    async def get_meetings_for_date(self, date: datetime) -> List[Dict[str, Any]]:
        """Belirli bir tarihteki toplantıları getir"""
        try:
            meetings = []
            target_date = date.date()
            
            for meeting in self.meetings_cache:
                if meeting['status'] == 'scheduled':
                    meeting_date = meeting['start_time'].date()
                    if meeting_date == target_date:
                        meetings.append(meeting)
            
            # Zamana göre sırala
            meetings.sort(key=lambda x: x['start_time'])
            
            return meetings
            
        except Exception as e:
            logger.error(f"Toplantıları getirme hatası: {str(e)}")
            return []
    
    async def get_upcoming_meetings(self, days: int = 7) -> List[Dict[str, Any]]:
        """Yaklaşan toplantıları getir"""
        try:
            meetings = []
            now = datetime.now()
            limit_date = now + timedelta(days=days)
            
            for meeting in self.meetings_cache:
                if meeting['status'] == 'scheduled':
                    if now <= meeting['start_time'] <= limit_date:
                        meetings.append(meeting)
            
            # Zamana göre sırala
            meetings.sort(key=lambda x: x['start_time'])
            
            return meetings
            
        except Exception as e:
            logger.error(f"Yaklaşan toplantıları getirme hatası: {str(e)}")
            return []
    
    async def find_available_slots(
        self,
        duration_minutes: int = 60,
        start_date: datetime = None,
        end_date: datetime = None,
        working_hours_only: bool = True
    ) -> List[Dict[str, Any]]:
        """Müsait zaman dilimlerini bul"""
        try:
            if not start_date:
                start_date = datetime.now()
            if not end_date:
                end_date = start_date + timedelta(days=7)
            
            available_slots = []
            current_date = start_date.date()
            
            while current_date <= end_date.date():
                # Çalışma saatlerini belirle
                if working_hours_only:
                    start_hour = int(os.getenv("BUSINESS_START_HOUR", "9"))
                    end_hour = int(os.getenv("BUSINESS_END_HOUR", "18"))
                else:
                    start_hour = 0
                    end_hour = 24
                
                # Hafta sonu kontrolü
                if working_hours_only and not os.getenv("WEEKEND_WORKING", "False") == "True":
                    if current_date.weekday() >= 5:  # Cumartesi veya Pazar
                        current_date += timedelta(days=1)
                        continue
                
                # O günkü toplantıları al
                day_meetings = await self.get_meetings_for_date(
                    datetime.combine(current_date, datetime.min.time())
                )
                
                # Boş slotları bul
                slot_start = datetime.combine(
                    current_date,
                    datetime.min.time().replace(hour=start_hour)
                )
                
                for meeting in day_meetings:
                    # Toplantı öncesi boş slot varsa ekle
                    if (meeting['start_time'] - slot_start).total_seconds() >= duration_minutes * 60:
                        available_slots.append({
                            "date": current_date.strftime("%Y-%m-%d"),
                            "start_time": slot_start,
                            "end_time": meeting['start_time'],
                            "duration_minutes": int((meeting['start_time'] - slot_start).total_seconds() / 60)
                        })
                    
                    # Sonraki slot başlangıcını güncelle
                    slot_start = meeting['end_time']
                
                # Gün sonuna kadar boş slot varsa ekle
                day_end = datetime.combine(
                    current_date,
                    datetime.min.time().replace(hour=end_hour)
                )
                
                if (day_end - slot_start).total_seconds() >= duration_minutes * 60:
                    available_slots.append({
                        "date": current_date.strftime("%Y-%m-%d"),
                        "start_time": slot_start,
                        "end_time": day_end,
                        "duration_minutes": int((day_end - slot_start).total_seconds() / 60)
                    })
                
                current_date += timedelta(days=1)
            
            return available_slots
            
        except Exception as e:
            logger.error(f"Müsait slot bulma hatası: {str(e)}")
            return []
    
    async def create_task(
        self,
        title: str,
        due_date: datetime = None,
        priority: str = "normal",
        description: str = "",
        assignee: str = "",
        tags: List[str] = None
    ) -> Dict[str, Any]:
        """Görev oluştur"""
        try:
            task = {
                "id": f"task_{datetime.now().timestamp()}",
                "title": title,
                "due_date": due_date,
                "priority": priority,
                "description": description,
                "assignee": assignee,
                "tags": tags or [],
                "created_at": datetime.now(),
                "status": "pending",
                "completed_at": None
            }
            
            self.tasks_cache.append(task)
            
            logger.info(f"Görev oluşturuldu: {title}")
            return task
            
        except Exception as e:
            logger.error(f"Görev oluşturma hatası: {str(e)}")
            raise
    
    async def get_tasks_for_date(self, date: datetime) -> List[Dict[str, Any]]:
        """Belirli bir tarihteki görevleri getir"""
        try:
            tasks = []
            target_date = date.date()
            
            for task in self.tasks_cache:
                if task['status'] == 'pending' and task['due_date']:
                    task_date = task['due_date'].date()
                    if task_date == target_date:
                        tasks.append(task)
            
            # Önceliğe göre sırala
            priority_order = {'critical': 0, 'high': 1, 'normal': 2, 'low': 3}
            tasks.sort(key=lambda x: priority_order.get(x['priority'], 2))
            
            return tasks
            
        except Exception as e:
            logger.error(f"Görevleri getirme hatası: {str(e)}")
            return []
    
    async def complete_task(self, task_id: str) -> bool:
        """Görevi tamamla"""
        try:
            for task in self.tasks_cache:
                if task['id'] == task_id:
                    task['status'] = 'completed'
                    task['completed_at'] = datetime.now()
                    
                    logger.info(f"Görev tamamlandı: {task['title']}")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Görev tamamlama hatası: {str(e)}")
            return False
    
    async def get_calendar_summary(self, days: int = 7) -> Dict[str, Any]:
        """Takvim özeti al"""
        try:
            upcoming_meetings = await self.get_upcoming_meetings(days)
            upcoming_tasks = []
            
            # Yaklaşan görevleri al
            limit_date = datetime.now() + timedelta(days=days)
            for task in self.tasks_cache:
                if task['status'] == 'pending' and task['due_date']:
                    if task['due_date'] <= limit_date:
                        upcoming_tasks.append(task)
            
            return {
                "period": f"Önümüzdeki {days} gün",
                "total_meetings": len(upcoming_meetings),
                "total_tasks": len(upcoming_tasks),
                "meetings": upcoming_meetings[:5],  # İlk 5 toplantı
                "tasks": upcoming_tasks[:5],  # İlk 5 görev
                "busiest_day": self._find_busiest_day(upcoming_meetings),
                "free_time_percentage": self._calculate_free_time(upcoming_meetings, days)
            }
            
        except Exception as e:
            logger.error(f"Takvim özeti alma hatası: {str(e)}")
            return {}
    
    def _find_busiest_day(self, meetings: List[Dict]) -> Dict[str, Any]:
        """En yoğun günü bul"""
        if not meetings:
            return {}
        
        day_counts = {}
        for meeting in meetings:
            date = meeting['start_time'].date()
            if date not in day_counts:
                day_counts[date] = 0
            day_counts[date] += 1
        
        busiest_date = max(day_counts, key=day_counts.get)
        return {
            "date": busiest_date.strftime("%Y-%m-%d"),
            "meeting_count": day_counts[busiest_date]
        }
    
    def _calculate_free_time(self, meetings: List[Dict], days: int) -> float:
        """Boş zaman yüzdesini hesapla"""
        total_hours = days * 8  # Günde 8 çalışma saati
        busy_hours = 0
        
        for meeting in meetings:
            duration = (meeting['end_time'] - meeting['start_time']).total_seconds() / 3600
            busy_hours += duration
        
        free_percentage = ((total_hours - busy_hours) / total_hours) * 100
        return round(max(0, free_percentage), 1)