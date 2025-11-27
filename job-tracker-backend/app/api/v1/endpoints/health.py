# app/api/v1/endpoints/health.py - Health check endpoints
from fastapi import APIRouter
from app.schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """Check if the API is running"""
    return {
        "status": "OK",
        "message": "Job Tracker API is running"
    }