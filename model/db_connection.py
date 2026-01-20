from sqlalchemy import create_engine, Column, String, Text, DateTime, Integer, ForeignKey, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import json
from typing import Optional, List

Base = declarative_base()

class ChatSession(Base):
    __tablename__ = 'chat_session'
    
    session_id = Column(String(255), primary_key=True)
    create_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    summary = Column(Text)
    
    # Relationship to messages
    messages = relationship("ChatMessages", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ChatSession(session_id={self.session_id}, summary={self.summary})>"

class ChatMessages(Base):
    __tablename__ = 'chat_messages'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), ForeignKey('chat_session.session_id', ondelete="CASCADE"))
    role = Column(String(20))  # Changed from Text to String with length
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    context_metadata = Column(Text)  # Store as JSON string
    document_references = Column(Text)  # Store as JSON string
    
    # Relationship to session
    session = relationship("ChatSession", back_populates="messages")
    
    # Add check constraint for role
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant', 'system')", name='role_check'),
    )
    
    @property
    def metadata_dict(self):
        """Return context_metadata as dictionary"""
        return json.loads(self.context_metadata) if self.context_metadata else None # type: ignore
    
    @metadata_dict.setter
    def metadata_dict(self, value):
        """Set context_metadata from dictionary"""
        self.context_metadata = json.dumps(value) if value else None
    
    @property
    def doc_ref_list(self):
        """Return document_references as list"""
        return json.loads(self.document_references) if self.document_references else None # type: ignore
    
    @doc_ref_list.setter
    def doc_ref_list(self, value):
        """Set document_references from list"""
        self.document_references = json.dumps(value) if value else None
    
    def __repr__(self):
        return f"<ChatMessage(role={self.role}, content={self.content[:50]}...)>"

