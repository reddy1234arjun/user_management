"""
SQLAlchemy User model with improved column definitions.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, func, text
from sqlalchemy.sql import expression

from app.db.database import Base


class User(Base):
    """User model for database operations."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    password = Column(String(255), nullable=False)
    created_at = Column(
        DateTime(timezone=True), 
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    is_active = Column(
        Boolean,
        server_default=text("true"),
        nullable=False
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}')>"