"""
Email Yönetim Servisi
Gmail entegrasyonu ile email okuma, analiz ve yönetim
"""

import os
import base64
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle
from loguru import logger

from ..core.config import settings
from ..services.ai_service import AIService


class EmailService:
    """Email yönetim servisi"""
    
    def __init__(self):
        self.service = None
        self.ai_service = AIService()
        self.monitoring_active = False
        self.monitoring_task = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Gmail servisini başlat"""
        try:
            creds = None
            token_path = 'token.pickle'
            
            # Token varsa yükle
            if os.path.exists(token_path):
                with open(token_path, 'rb') as token:
                    creds = pickle.load(token)
            
            # Token yoksa veya geçersizse yenile
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    # OAuth akışını başlat
                    flow = Flow.from_client_config(
                        {
                            "installed": {
                                "client_id": os.getenv("GMAIL_CLIENT_ID"),
                                "client_secret": os.getenv("GMAIL_CLIENT_SECRET"),
                                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                                "token_uri": "https://oauth2.googleapis.com/token",
                                "redirect_uris": ["http://localhost:8000/auth/callback"]
                            }
                        },
                        scopes=['https://www.googleapis.com/auth/gmail.readonly',
                               'https://www.googleapis.com/auth/gmail.send',
                               'https://www.googleapis.com/auth/gmail.modify']
                    )
                    # Not: Gerçek uygulamada bu OAuth akışı web üzerinden yapılmalı
                    logger.warning("Gmail OAuth yapılandırması gerekli")
                    return
                
                # Token'ı kaydet
                with open(token_path, 'wb') as token:
                    pickle.dump(creds, token)
            
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info("Gmail servisi başarıyla başlatıldı")
            
        except Exception as e:
            logger.error(f"Gmail servisi başlatma hatası: {str(e)}")
    
    async def get_unread_emails(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Okunmamış emailleri getir"""
        try:
            if not self.service:
                return []
            
            # Okunmamış emailleri sorgula
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=limit
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id']
                ).execute()
                
                # Email bilgilerini çıkar
                email_data = self._parse_email(msg)
                emails.append(email_data)
            
            logger.info(f"{len(emails)} okunmamış email bulundu")
            return emails
            
        except Exception as e:
            logger.error(f"Email okuma hatası: {str(e)}")
            return []
    
    async def get_unread_emails_count(self) -> int:
        """Okunmamış email sayısını getir"""
        try:
            if not self.service:
                return 0
            
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread'
            ).execute()
            
            return results.get('resultSizeEstimate', 0)
            
        except Exception as e:
            logger.error(f"Email sayısı alma hatası: {str(e)}")
            return 0
    
    async def analyze_email(self, email_id: str) -> Dict[str, Any]:
        """Email'i AI ile analiz et"""
        try:
            if not self.service:
                return {}
            
            # Email'i getir
            msg = self.service.users().messages().get(
                userId='me',
                id=email_id
            ).execute()
            
            email_data = self._parse_email(msg)
            
            # AI ile analiz et
            analysis_prompt = f"""
            Bu email'i analiz et ve şu bilgileri çıkar:
            1. Önem derecesi (düşük/orta/yüksek/kritik)
            2. Konu özeti (max 50 kelime)
            3. Gerekli aksiyonlar
            4. Toplantı veya tarih bilgileri
            5. Fiyat teklifi var mı?
            6. Müşteri takibi gerekiyor mu?
            
            Email:
            Gönderen: {email_data.get('from')}
            Konu: {email_data.get('subject')}
            İçerik: {email_data.get('body', '')[:1000]}
            """
            
            analysis = await self.ai_service.analyze_text(analysis_prompt)
            
            # Email'i okundu olarak işaretle
            self.service.users().messages().modify(
                userId='me',
                id=email_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            
            return {
                'email_id': email_id,
                'from': email_data.get('from'),
                'subject': email_data.get('subject'),
                'date': email_data.get('date'),
                'analysis': analysis,
                'summary': analysis.get('summary', ''),
                'priority': analysis.get('priority', 'normal'),
                'actions': analysis.get('actions', []),
                'has_meeting': analysis.get('has_meeting', False),
                'has_price_quote': analysis.get('has_price_quote', False),
                'requires_followup': analysis.get('requires_followup', False)
            }
            
        except Exception as e:
            logger.error(f"Email analiz hatası: {str(e)}")
            return {}
    
    async def get_recent_important_emails(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Son önemli emailleri getir"""
        try:
            if not self.service:
                return []
            
            # Önemli emailleri sorgula
            results = self.service.users().messages().list(
                userId='me',
                q='is:important OR is:starred',
                maxResults=limit
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me',
                    id=message['id']
                ).execute()
                
                email_data = self._parse_email(msg)
                emails.append(email_data)
            
            return emails
            
        except Exception as e:
            logger.error(f"Önemli email alma hatası: {str(e)}")
            return []
    
    async def send_email(self, to: str, subject: str, body: str, cc: List[str] = None) -> bool:
        """Email gönder"""
        try:
            if not self.service:
                return False
            
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            
            if cc:
                message['cc'] = ', '.join(cc)
            
            msg_body = MIMEText(body, 'html')
            message.attach(msg_body)
            
            raw_message = base64.urlsafe_b64encode(
                message.as_bytes()
            ).decode('utf-8')
            
            send_message = {
                'raw': raw_message
            }
            
            self.service.users().messages().send(
                userId='me',
                body=send_message
            ).execute()
            
            logger.info(f"Email gönderildi: {to} - {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Email gönderme hatası: {str(e)}")
            return False
    
    async def start_monitoring(self):
        """Email izlemeyi başlat"""
        if not self.monitoring_active:
            self.monitoring_active = True
            self.monitoring_task = asyncio.create_task(self._monitor_emails())
            logger.info("Email izleme başlatıldı")
    
    async def stop_monitoring(self):
        """Email izlemeyi durdur"""
        self.monitoring_active = False
        if self.monitoring_task:
            self.monitoring_task.cancel()
            logger.info("Email izleme durduruldu")
    
    async def _monitor_emails(self):
        """Arka planda email izle"""
        while self.monitoring_active:
            try:
                # Her 5 dakikada bir kontrol et
                await asyncio.sleep(300)
                
                # Yeni emailleri kontrol et
                unread_count = await self.get_unread_emails_count()
                
                if unread_count > 0:
                    logger.info(f"{unread_count} yeni email var")
                    
                    # Önemli emailleri analiz et
                    unread_emails = await self.get_unread_emails(limit=5)
                    
                    for email in unread_emails:
                        # Önemli email mi kontrol et
                        if self._is_important_email(email):
                            # Analiz et ve bildirim gönder
                            analysis = await self.analyze_email(email['id'])
                            
                            if analysis.get('priority') in ['high', 'critical']:
                                # Acil bildirim gönder
                                logger.warning(f"Acil email: {email.get('subject')}")
                                # TODO: Bildirim servisini çağır
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Email izleme hatası: {str(e)}")
                await asyncio.sleep(60)
    
    def _parse_email(self, message: Dict) -> Dict[str, Any]:
        """Gmail mesajını parse et"""
        email_data = {
            'id': message['id'],
            'thread_id': message.get('threadId'),
            'labels': message.get('labelIds', [])
        }
        
        # Header bilgilerini çıkar
        headers = message['payload'].get('headers', [])
        for header in headers:
            name = header['name'].lower()
            if name == 'from':
                email_data['from'] = header['value']
            elif name == 'to':
                email_data['to'] = header['value']
            elif name == 'subject':
                email_data['subject'] = header['value']
            elif name == 'date':
                email_data['date'] = header['value']
        
        # Body'yi çıkar
        body = self._get_email_body(message['payload'])
        email_data['body'] = body
        
        # Snippet'i ekle
        email_data['snippet'] = message.get('snippet', '')
        
        return email_data
    
    def _get_email_body(self, payload: Dict) -> str:
        """Email body'sini çıkar"""
        body = ''
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    body += base64.urlsafe_b64decode(data).decode('utf-8')
                elif part['mimeType'] == 'text/html':
                    data = part['body']['data']
                    # HTML'i text'e çevir (basit versiyon)
                    html_content = base64.urlsafe_b64decode(data).decode('utf-8')
                    # TODO: BeautifulSoup ile daha iyi parse edilebilir
                    body += html_content
        elif payload['body'].get('data'):
            body = base64.urlsafe_b64decode(
                payload['body']['data']
            ).decode('utf-8')
        
        return body
    
    def _is_important_email(self, email: Dict) -> bool:
        """Email'in önemli olup olmadığını kontrol et"""
        # Önemli kelimeler
        important_keywords = [
            'urgent', 'acil', 'önemli', 'important',
            'toplantı', 'meeting', 'randevu',
            'teklif', 'proposal', 'quote', 'fiyat',
            'deadline', 'son tarih', 'kritik'
        ]
        
        subject = email.get('subject', '').lower()
        body = email.get('body', '').lower()
        
        for keyword in important_keywords:
            if keyword in subject or keyword in body[:500]:
                return True
        
        # Önemli gönderenler (müşteriler, yöneticiler vb.)
        # TODO: Önemli kişi listesi veritabanından alınabilir
        
        return False