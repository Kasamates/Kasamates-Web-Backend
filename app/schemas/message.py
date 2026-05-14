from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class MessageOut(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    content: str
    is_read: bool
    created_at: datetime
    sender_name: Optional[str] = None

    class Config:
        from_attributes = True


class SendMessageRequest(BaseModel):
    receiver_id: int
    content: str


class ConversationOut(BaseModel):
    other_user_id: int
    other_user_name: Optional[str] = None
    other_user_photo: Optional[str] = None
    last_message: Optional[str] = None
    last_time: Optional[datetime] = None
    unread_count: int = 0
