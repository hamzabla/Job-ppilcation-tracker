# app/schemas/__init__.py
from app.schemas.application import (
    ContactBase,
    ContactCreate,
    ContactResponse,
    ApplicationBase,
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    MessageResponse,
    HealthResponse,
)

__all__ = [
    "ContactBase",
    "ContactCreate",
    "ContactResponse",
    "ApplicationBase",
    "ApplicationCreate",
    "ApplicationUpdate",
    "ApplicationResponse",
    "MessageResponse",
    "HealthResponse",
]