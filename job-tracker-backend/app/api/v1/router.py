# app/api/v1/router.py - Combine all v1 endpoints
from fastapi import APIRouter
from app.api.v1.endpoints import applications, health

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router, prefix="", tags=["Health"])
api_router.include_router(applications.router, prefix="", tags=["Applications"])