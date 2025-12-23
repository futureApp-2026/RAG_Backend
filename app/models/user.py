from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.database import Base
from sqlalchemy.orm import relationship

class User(Base):
    """
    User model representing the users table in the database.
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # 'admin', 'doctor', 'patient'
    isactive = Column(Boolean, default=True)
    isdeleted = Column(Boolean, default=False)
    createddate = Column(DateTime(timezone=True), server_default=func.now())
    updateddate = Column(DateTime(timezone=True), onupdate=func.now())
    deleteddate = Column(DateTime(timezone=True), nullable=True)
    
     # Add relationships for chat
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
    messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")