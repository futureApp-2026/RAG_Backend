from sqlalchemy.orm import Session
from app.models.chat import ChatSession as Chat
from app.schemas.chat import ChatSessionCreate as ChatCreate

# Create a new chat
def create_chat(db: Session, chat: ChatCreate) -> Chat:
    db_chat = Chat(**chat.dict())
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

# Get chat by ID
def get_chat(db: Session, chat_id: int) -> Chat | None:
    return db.query(Chat).filter(Chat.id == chat_id).first()

# Get all chats for a user
def get_user_chats(db: Session, user_id: int) -> list[Chat]:
    return db.query(Chat).filter(Chat.user_id == user_id).all()

# Update a chat
def update_chat(db: Session, chat_id: int, chat_update: ChatCreate) -> Chat | None:
    db_chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if db_chat:
        for key, value in chat_update.dict().items():
            setattr(db_chat, key, value)
        db.commit()
        db.refresh(db_chat)
    return db_chat

# Delete a chat
def delete_chat(db: Session, chat_id: int) -> bool:
    db_chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if db_chat:
        db.delete(db_chat)
        db.commit()
        return True
    return False
