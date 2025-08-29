"""Email API endpoints"""

from fastapi import APIRouter
from typing import List, Dict

router = APIRouter()

@router.get("/unread")
async def get_unread_emails():
    return {"emails": [], "count": 0}

@router.post("/analyze/{email_id}")
async def analyze_email(email_id: str):
    return {"email_id": email_id, "analysis": {}}