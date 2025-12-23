from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import os
from datetime import datetime

from app.db.database import get_db
from app.core.config import settings
from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatSessionCreate, ChatSessionResponse, ChatMessageResponse
from app.services.medical_service import medical_service

router = APIRouter()

@router.post("/", response_model=ChatSessionResponse)
def create_chat_session(chat_data: ChatSessionCreate, db: Session = Depends(get_db)):
    """Create a new chat session"""
    db_chat = ChatSession(**chat_data.dict())
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

@router.get("/{chat_id}/messages", response_model=List[ChatMessageResponse])
def get_chat_messages(chat_id: uuid.UUID, db: Session = Depends(get_db)):
    """Get all messages for a chat session"""
    chat = db.query(ChatSession).filter(ChatSession.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    return chat.messages

@router.post("/{chat_id}/message")
async def send_message(
    chat_id: uuid.UUID,
    message: str = Form(...),
    type: str = Form("text"),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """Send a message to the chat session"""
    chat = db.query(ChatSession).filter(ChatSession.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat session not found")

    # Save user message
    user_message = ChatMessage(
        chat_session_id=chat_id,
        patient_id=chat.patient_id,
        content=message,
        type=type,
        is_user=True,
        timestamp=datetime.utcnow()
    )

    # Handle file upload
    file_url = None
    if file and type in ['image', 'audio']:
        file_extension = file.filename.split('.')[-1] if file.filename else ''
        filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        file_url = f"/static/uploads/{filename}"
        
        if type == 'image':
            user_message.image_url = file_url
        else:
            user_message.audio_url = file_url

    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    # Generate AI response
    try:
        # Get chat history for context
        chat_history = [
            {"role": "user" if msg.is_user else "assistant", "content": msg.content}
            for msg in chat.messages[-10:]  # Last 10 messages for context
        ]

        medical_response = medical_service.generate_medical_response(
            message, 
            chat_history,
            language="de"  # You can get this from patient profile
        )

        # Save AI response
        ai_message = ChatMessage(
            chat_session_id=chat_id,
            patient_id=chat.patient_id,
            content=medical_response["response"],
            type="text",
            is_user=False,
            timestamp=datetime.utcnow()
        )

        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)

        return {
            "response": medical_response["response"],
            "confidence": medical_response["confidence"],
            "sources": medical_response.get("sources", []),
            "suggested_questions": medical_response.get("suggested_questions", []),
            "message": ai_message
        }

    except Exception as e:
        print(f"Error generating medical response: {e}")
        
        # Fallback response
        fallback_response = "Entschuldigung, ich habe momentan technische Schwierigkeiten. Bitte versuchen Sie es später erneut."
        
        ai_message = ChatMessage(
            chat_session_id=chat_id,
            patient_id=chat.patient_id,
            content=fallback_response,
            type="text",
            is_user=False,
            timestamp=datetime.utcnow()
        )
        
        db.add(ai_message)
        db.commit()
        db.refresh(ai_message)
        
        return {
            "response": fallback_response,
            "confidence": 0.0,
            "sources": [],
            "suggested_questions": [],
            "message": ai_message
        }