"""Reminders API endpoints"""

from fastapi import APIRouter
from typing import List, Dict

router = APIRouter()

@router.get("/pending")
async def get_pending_reminders():
    return {"reminders": []}

@router.post("/create")
async def create_reminder(reminder: Dict):
    return {"id": "reminder_123", "status": "created"}