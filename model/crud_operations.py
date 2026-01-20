from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from .db_connection import ChatSession, ChatMessages, Base, create_engine, sessionmaker


class CRUD:
    """Simple CRUD operations for ChatSession and ChatMessage"""
    
    def __init__(self, database_url: str = "sqlite:///chat_database.db"):
        """Initialize database connection"""
        self.engine = create_engine(database_url)
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def get_session(self) -> Session:
        """Get a new database session"""
        return self.SessionLocal()
    
    # ============= ChatSession CRUD =============
    
    def create_session(self, session_id: str, summary: Optional[str] = None) -> ChatSession:
        """Create a new chat session"""
        db = self.get_session()
        try:
            chat_session = ChatSession(
                session_id=session_id,
                summary=summary
            )
            db.add(chat_session)
            db.commit()
            db.refresh(chat_session)
            return chat_session
        finally:
            db.close()
    
    def get_session_by_id(self, session_id: str) -> Optional[ChatSession]:
        """Get a chat session by ID"""
        db = self.get_session()
        try:
            return db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
        finally:
            db.close()
    
    def get_all_sessions(self) -> List[ChatSession]:
        """Get all chat sessions"""
        db = self.get_session()
        try:
            return db.query(ChatSession).all()
        finally:
            db.close()
    
    def update_session(self, session_id: str, summary: Optional[str] = None) -> Optional[ChatSession]:
        """Update a chat session"""
        db = self.get_session()
        try:
            chat_session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
            if chat_session:
                if summary is not None:
                    chat_session.summary = summary # type: ignore
                chat_session.last_active = datetime.utcnow() # type: ignore
                db.commit()
                db.refresh(chat_session)
            return chat_session
        finally:
            db.close()
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a chat session"""
        db = self.get_session()
        try:
            chat_session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
            if chat_session:
                db.delete(chat_session)
                db.commit()
                return True
            return False
        finally:
            db.close()
    
    # ============= ChatMessage CRUD =============
    
    def create_message(
        self,
        session_id: str,
        role: str,
        content: str,
        context_metadata: Optional[dict] = None,
        document_references: Optional[list] = None
    ) -> ChatMessages:
        """Create a new chat message"""
        db = self.get_session()
        try:
            message = ChatMessages(
                session_id=session_id,
                role=role,
                content=content
            )
            if context_metadata:
                message.metadata_dict = context_metadata
            if document_references:
                message.doc_ref_list = document_references
            
            db.add(message)
            db.commit()
            db.refresh(message)
            return message
        finally:
            db.close()
    
    def get_message_by_id(self, message_id: int) -> Optional[ChatMessages]:
        """Get a message by ID"""
        db = self.get_session()
        try:
            return db.query(ChatMessages).filter(ChatMessages.id == message_id).first()
        finally:
            db.close()
    
    def get_messages_by_session(self, session_id: str) -> List[ChatMessages]:
        """Get all messages for a session"""
        db = self.get_session()
        try:
            return db.query(ChatMessages).filter(ChatMessages.session_id == session_id).order_by(ChatMessages.timestamp).all()
        finally:
            db.close()
    
    def get_all_messages(self) -> List[ChatMessages]:
        """Get all messages"""
        db = self.get_session()
        try:
            return db.query(ChatMessages).all()
        finally:
            db.close()
    
    def update_message(self, message_id: int, content: Optional[str] = None, context_metadata: Optional[dict] = None) -> Optional[ChatMessages]:
        """Update a message"""
        db = self.get_session()
        try:
            message = db.query(ChatMessages).filter(ChatMessages.id == message_id).first()
            if message and content and context_metadata is not None:
                message.content = content # type: ignore
                message.metadata_dict = context_metadata
                db.commit()
                db.refresh(message)
            return message
        finally:
            db.close()
    
    def delete_message(self, message_id: int) -> bool:
        """Delete a message"""
        db = self.get_session()
        try:
            message = db.query(ChatMessages).filter(ChatMessages.id == message_id).first()
            if message:
                db.delete(message)
                db.commit()
                return True
            return False
        finally:
            db.close()


# Example usage
if __name__ == "__main__":
    # Initialize CRUD
    crud = CRUD()
    
    allsessions = crud.get_all_sessions()
    print(f"Total sessions in DB: {len(allsessions)}")

    """
    # Create a session
    session = crud.create_session("session_123", "Test chat session")
    print(f"Created session: {session}")
    
    # Create messages
    msg1 = crud.create_message("session_123", "user", "Hello, how are you?")
    msg2 = crud.create_message("session_123", "assistant", "I'm doing great, thanks!")
    print(f"Created messages: {msg1}, {msg2}")
    
    # Get all messages for a session
    messages = crud.get_messages_by_session("session_123")
    print(f"\nMessages in session: {len(messages)}")
    for msg in messages:
        print(f"  {msg.role}: {msg.content}")
    
    # Update session
    updated_session = crud.update_session("session_123", "Updated summary")
    print(f"\nUpdated session: {updated_session}")
    
    # Get all sessions
    all_sessions = crud.get_all_sessions()
    print(f"\nAll sessions: {len(all_sessions)}")
    
    # Delete message
    crud.delete_message(msg1.id) # type: ignore
    print(f"\nDeleted message {msg1.id}")
    
    # Delete session (will cascade delete remaining messages)
    crud.delete_session("session_123")
    print("Deleted session")

    """
