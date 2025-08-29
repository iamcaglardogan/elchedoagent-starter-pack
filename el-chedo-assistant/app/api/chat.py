"""Chat API endpoints"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class ChatMessage(BaseModel):
    message: str

@router.post("/message")
async def send_message(chat: ChatMessage):
    return {"response": "Merhaba! Size nasıl yardımcı olabilirim?"}