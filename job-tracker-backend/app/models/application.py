# app/models/application.py - Database models
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class Application(Base):
    """Application model - represents a job application"""
    
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, nullable=False, index=True)
    date_applied = Column(String, nullable=False)
    status = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc), 
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    contacts = relationship(
        "Contact", 
        back_populates="application", 
        cascade="all, delete-orphan"
    )


class Contact(Base):
    """Contact model - represents a contact person for an application"""
    
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(
        Integer, 
        ForeignKey("applications.id", ondelete="CASCADE"), 
        nullable=False
    )
    name = Column(String, nullable=False)
    linkedin_url = Column(String, nullable=True)

    # Relationships
    application = relationship("Application", back_populates="contacts")