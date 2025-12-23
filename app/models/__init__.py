# Import all models here
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from sqlalchemy.orm import relationship

# Setup relationships after all models are imported
ChatSession.user = relationship("User", back_populates="chat_sessions")
ChatSession.messages = relationship("ChatMessage", back_populates="chat_session", cascade="all, delete-orphan")

ChatMessage.chat_session = relationship("ChatSession", back_populates="messages")
ChatMessage.user = relationship("User", back_populates="messages")

User.chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
User.messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")

__all__ = ["User", "ChatSession", "ChatMessage"]