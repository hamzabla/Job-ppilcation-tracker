# app/dependencies.py - Shared dependencies
from typing import Generator
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.repositories import ApplicationRepository


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for getting database session.
    Automatically closes session after request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_application_repository(
    db: Session = None
) -> ApplicationRepository:
    """
    Dependency for getting application repository.
    Can be used with FastAPI Depends or called directly.
    """
    if db is None:
        db = next(get_db())
    return ApplicationRepository(db)