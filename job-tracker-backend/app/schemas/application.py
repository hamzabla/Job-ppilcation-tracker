# app/schemas/application.py - Pydantic schemas for validation
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# Contact Schemas
class ContactBase(BaseModel):
    """Base contact schema with common fields"""
    name: str = Field(..., min_length=1, max_length=200)
    linkedin_url: Optional[str] = Field(None, max_length=500)


class ContactCreate(ContactBase):
    """Schema for creating a contact"""
    pass


class ContactResponse(ContactBase):
    """Schema for contact response"""
    id: int

    class Config:
        from_attributes = True


# Application Schemas
class ApplicationBase(BaseModel):
    """Base application schema with common fields"""
    company_name: str = Field(..., min_length=1, max_length=200)
    date_applied: str = Field(..., description="Date in YYYY-MM-DD format")
    status: str = Field(..., min_length=1, max_length=100)


class ApplicationCreate(ApplicationBase):
    """Schema for creating an application"""
    contacts: Optional[List[ContactCreate]] = []


class ApplicationUpdate(ApplicationBase):
    """Schema for updating an application"""
    contacts: Optional[List[ContactCreate]] = []


class ApplicationResponse(ApplicationBase):
    """Schema for application response"""
    id: int
    created_at: datetime
    updated_at: datetime
    contacts: List[ContactResponse] = []

    class Config:
        from_attributes = True


# Other Schemas
class MessageResponse(BaseModel):
    """Generic message response schema"""
    message: str


class HealthResponse(BaseModel):
    """Health check response schema"""
    status: str
    message: str