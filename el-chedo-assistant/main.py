"""
El Chedo Production Assistant - Ana Uygulama
Profesyonel iş asistanı ve yönetim sistemi
"""

import os
import asyncio
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from loguru import logger
import uvicorn
from dotenv import load_dotenv

# Modülleri import et
from app.core.config import settings
from app.core.database import init_db, get_db
from app.services.email_service import EmailService
from app.services.calendar_service import CalendarService
from app.services.reminder_service import ReminderService
from app.services.ai_service import AIService
from app.services.notification_service import NotificationService
from app.api import auth, emails, calendar, reminders, chat
from app.models import User, Meeting, Task, Reminder

# Çevre değişkenlerini yükle
load_dotenv()

# FastAPI uygulamasını oluştur
app = FastAPI(
    title="El Chedo Production Assistant",
    description="Profesyonel iş asistanı ve yönetim sistemi",
    version="1.0.0",
)

# CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servisleri başlat
email_service = EmailService()
calendar_service = CalendarService()
reminder_service = ReminderService()
ai_service = AIService()
notification_service = NotificationService()


class AssistantRequest(BaseModel):
    """Asistan isteği modeli"""
    message: str = Field(..., description="Kullanıcı mesajı")
    context: Optional[Dict[str, Any]] = Field(None, description="Ek bağlam bilgisi")
    voice_response: bool = Field(False, description="Sesli yanıt isteniyor mu?")


class AssistantResponse(BaseModel):
    """Asistan yanıt modeli"""
    message: str = Field(..., description="Asistan yanıtı")
    actions_taken: List[str] = Field(default_factory=list, description="Gerçekleştirilen işlemler")
    reminders_set: List[Dict] = Field(default_factory=list, description="Kurulan hatırlatmalar")
    meetings_scheduled: List[Dict] = Field(default_factory=list, description="Planlanan toplantılar")
    voice_url: Optional[str] = Field(None, description="Sesli yanıt URL'i")


@app.on_event("startup")
async def startup_event():
    """Uygulama başlangıcında çalışacak işlemler"""
    logger.info("El Chedo Production Assistant başlatılıyor...")
    
    # Veritabanını başlat
    await init_db()
    
    # Hatırlatma servisini başlat
    await reminder_service.start_scheduler()
    
    # Email izlemeyi başlat
    await email_service.start_monitoring()
    
    logger.info("Tüm servisler başarıyla başlatıldı!")


@app.on_event("shutdown")
async def shutdown_event():
    """Uygulama kapanırken çalışacak işlemler"""
    logger.info("El Chedo Production Assistant kapatılıyor...")
    
    # Servisleri durdur
    await reminder_service.stop_scheduler()
    await email_service.stop_monitoring()
    
    logger.info("Tüm servisler güvenli bir şekilde kapatıldı.")


@app.get("/")
async def root():
    """Ana sayfa endpoint'i"""
    return {
        "name": "El Chedo Production Assistant",
        "version": "1.0.0",
        "status": "active",
        "message": "Merhaba! Ben El Chedo Production'ın akıllı asistanıyım. Size nasıl yardımcı olabilirim?",
        "features": [
            "Email yönetimi ve analizi",
            "Toplantı planlama",
            "Hatırlatma sistemi",
            "Müşteri takibi",
            "Sesli iletişim",
            "Akıllı takvim yönetimi"
        ]
    }


@app.post("/assistant/chat", response_model=AssistantResponse)
async def chat_with_assistant(
    request: AssistantRequest,
    background_tasks: BackgroundTasks
):
    """Ana asistan sohbet endpoint'i"""
    try:
        logger.info(f"Yeni asistan isteği: {request.message[:100]}...")
        
        # AI ile mesajı işle
        ai_response = await ai_service.process_message(
            message=request.message,
            context=request.context
        )
        
        # Yanıttan eylemleri çıkar
        actions = ai_response.get("actions", [])
        response_data = {
            "message": ai_response.get("response", ""),
            "actions_taken": [],
            "reminders_set": [],
            "meetings_scheduled": []
        }
        
        # Eylemleri işle
        for action in actions:
            action_type = action.get("type")
            
            if action_type == "schedule_meeting":
                # Toplantı planla
                meeting_data = action.get("data", {})
                meeting = await calendar_service.schedule_meeting(
                    title=meeting_data.get("title"),
                    start_time=meeting_data.get("start_time"),
                    end_time=meeting_data.get("end_time"),
                    participants=meeting_data.get("participants", []),
                    description=meeting_data.get("description")
                )
                response_data["meetings_scheduled"].append({
                    "id": meeting.id,
                    "title": meeting.title,
                    "start_time": meeting.start_time.isoformat(),
                    "end_time": meeting.end_time.isoformat()
                })
                response_data["actions_taken"].append(f"Toplantı planlandı: {meeting.title}")
                
            elif action_type == "set_reminder":
                # Hatırlatma kur
                reminder_data = action.get("data", {})
                reminder = await reminder_service.create_reminder(
                    title=reminder_data.get("title"),
                    description=reminder_data.get("description"),
                    remind_at=reminder_data.get("remind_at"),
                    notification_type=reminder_data.get("notification_type", "all")
                )
                response_data["reminders_set"].append({
                    "id": reminder.id,
                    "title": reminder.title,
                    "remind_at": reminder.remind_at.isoformat()
                })
                response_data["actions_taken"].append(f"Hatırlatma kuruldu: {reminder.title}")
                
            elif action_type == "check_emails":
                # Emailleri kontrol et
                unread_emails = await email_service.get_unread_emails()
                response_data["actions_taken"].append(f"{len(unread_emails)} okunmamış email bulundu")
                
            elif action_type == "analyze_email":
                # Email analiz et
                email_id = action.get("data", {}).get("email_id")
                if email_id:
                    analysis = await email_service.analyze_email(email_id)
                    response_data["actions_taken"].append(f"Email analiz edildi: {analysis.get('summary')}")
        
        # Sesli yanıt iste niyorsa oluştur
        if request.voice_response:
            background_tasks.add_task(
                notification_service.generate_voice_response,
                text=response_data["message"],
                callback_url=f"/assistant/voice/{ai_response.get('session_id')}"
            )
            response_data["voice_url"] = f"/assistant/voice/{ai_response.get('session_id')}"
        
        return AssistantResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Asistan hatası: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/dashboard/summary")
async def get_dashboard_summary():
    """Dashboard özet bilgileri"""
    try:
        today = datetime.now()
        
        # Bugünkü toplantıları al
        todays_meetings = await calendar_service.get_meetings_for_date(today)
        
        # Bekleyen hatırlatmaları al
        pending_reminders = await reminder_service.get_pending_reminders()
        
        # Okunmamış emailleri al
        unread_emails = await email_service.get_unread_emails_count()
        
        # Bugünkü görevleri al
        todays_tasks = await calendar_service.get_tasks_for_date(today)
        
        return {
            "date": today.strftime("%d %B %Y, %A"),
            "summary": {
                "meetings_today": len(todays_meetings),
                "pending_reminders": len(pending_reminders),
                "unread_emails": unread_emails,
                "tasks_today": len(todays_tasks)
            },
            "next_meeting": todays_meetings[0] if todays_meetings else None,
            "urgent_reminders": [r for r in pending_reminders if r.get("priority") == "high"][:3],
            "recent_emails": await email_service.get_recent_important_emails(limit=5)
        }
        
    except Exception as e:
        logger.error(f"Dashboard özet hatası: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/assistant/daily-briefing")
async def send_daily_briefing(background_tasks: BackgroundTasks):
    """Günlük özet gönder"""
    try:
        logger.info("Günlük özet hazırlanıyor...")
        
        # Özet bilgileri topla
        summary = await get_dashboard_summary()
        
        # AI ile özet metni oluştur
        briefing_text = await ai_service.generate_daily_briefing(summary)
        
        # Bildirimleri gönder
        background_tasks.add_task(
            notification_service.send_daily_briefing,
            briefing_text,
            channels=["email", "sms", "voice"]
        )
        
        return {
            "status": "success",
            "message": "Günlük özet gönderiliyor",
            "briefing": briefing_text
        }
        
    except Exception as e:
        logger.error(f"Günlük özet hatası: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# API rotalarını ekle
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(emails.router, prefix="/emails", tags=["Emails"])
app.include_router(calendar.router, prefix="/calendar", tags=["Calendar"])
app.include_router(reminders.router, prefix="/reminders", tags=["Reminders"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])


if __name__ == "__main__":
    # Uygulamayı başlat
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )