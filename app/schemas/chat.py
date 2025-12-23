from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid

class ChatMessageBase(BaseModel):
    content: str
    type: str = "text"
    is_user: bool

class ChatMessageCreate(ChatMessageBase):
    chat_session_id: uuid.UUID
    patient_id: uuid.UUID

class ChatMessageResponse(ChatMessageBase):
    id: uuid.UUID
    patient_id: uuid.UUID
    timestamp: datetime
    audio_url: Optional[str] = None
    image_url: Optional[str] = None

    class Config:
        from_attributes = True

class ChatSessionBase(BaseModel):
    title: str

class ChatSessionCreate(ChatSessionBase):
    patient_id: uuid.UUID

class ChatSessionResponse(ChatSessionBase):
    id: uuid.UUID
    patient_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessageResponse] = []

    class Config:
        from_attributes = True