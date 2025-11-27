# app/api/v1/endpoints/applications.py - Application endpoints
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List

from app.schemas import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationResponse,
    MessageResponse
)
from app.repositories import ApplicationRepository
from app.dependencies import get_db

router = APIRouter()


def get_repo(db: Session = Depends(get_db)) -> ApplicationRepository:
    """Get application repository instance"""
    return ApplicationRepository(db)


@router.get(
    "/applications",
    response_model=List[ApplicationResponse],
    summary="Get all applications",
    description="Retrieve all job applications with optional pagination"
)
def get_applications(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=500, description="Max number of records to return"),
    repo: ApplicationRepository = Depends(get_repo)
):
    """Get all applications with pagination"""
    applications = repo.get_all(skip=skip, limit=limit)
    return applications


@router.get(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    summary="Get application by ID",
    description="Retrieve a single application by its ID"
)
def get_application(
    application_id: int,
    repo: ApplicationRepository = Depends(get_repo)
):
    """Get a single application by ID"""
    application = repo.get_by_id(application_id)
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with id {application_id} not found"
        )
    
    return application


@router.post(
    "/applications",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new application",
    description="Create a new job application with optional contacts"
)
def create_application(
    application: ApplicationCreate,
    repo: ApplicationRepository = Depends(get_repo)
):
    """Create a new application"""
    return repo.create(application)


@router.put(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    summary="Update application",
    description="Update an existing application"
)
def update_application(
    application_id: int,
    application: ApplicationUpdate,
    repo: ApplicationRepository = Depends(get_repo)
):
    """Update an existing application"""
    updated_application = repo.update(application_id, application)
    
    if not updated_application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with id {application_id} not found"
        )
    
    return updated_application


@router.delete(
    "/applications/{application_id}",
    response_model=MessageResponse,
    summary="Delete application",
    description="Delete an application by ID"
)
def delete_application(
    application_id: int,
    repo: ApplicationRepository = Depends(get_repo)
):
    """Delete an application"""
    success = repo.delete(application_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Application with id {application_id} not found"
        )
    
    return {"message": "Application deleted successfully"}


@router.get(
    "/applications/search/company/{company_name}",
    response_model=List[ApplicationResponse],
    summary="Search by company",
    description="Search applications by company name"
)
def search_by_company(
    company_name: str,
    repo: ApplicationRepository = Depends(get_repo)
):
    """Search applications by company name"""
    return repo.get_by_company(company_name)


@router.get(
    "/applications/filter/status/{status}",
    response_model=List[ApplicationResponse],
    summary="Filter by status",
    description="Get applications by status"
)
def filter_by_status(
    status: str,
    repo: ApplicationRepository = Depends(get_repo)
):
    """Filter applications by status"""
    return repo.get_by_status(status)


@router.get(
    "/stats",
    summary="Get statistics",
    description="Get application statistics"
)
def get_statistics(repo: ApplicationRepository = Depends(get_repo)):
    """Get application statistics"""
    total = repo.count()
    
    return {
        "total_applications": total,
        "by_status": {
            "in_progress": repo.count_by_status("In Progress"),
            "interview": sum([
                repo.count_by_status(f"Interview Step {i}") 
                for i in range(1, 5)
            ]),
            "rejected": repo.count_by_status("Rejected"),
            "ghosted": repo.count_by_status("Ghosted"),
            "offer": repo.count_by_status("Offer"),
        }
    }