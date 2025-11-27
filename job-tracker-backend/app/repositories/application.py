# app/repositories/application.py - Application repository for database operations
from sqlalchemy.orm import Session
from typing import List, Optional
from app.models import Application, Contact
from app.schemas import ApplicationCreate, ApplicationUpdate


class ApplicationRepository:
    """Repository for Application model database operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, application_id: int) -> Optional[Application]:
        """Get a single application by ID"""
        return self.db.query(Application).filter(
            Application.id == application_id
        ).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Application]:
        """Get all applications with pagination"""
        return self.db.query(Application).offset(skip).limit(limit).all()
    
    def get_by_status(self, status: str) -> List[Application]:
        """Get all applications by status"""
        return self.db.query(Application).filter(
            Application.status == status
        ).all()
    
    def get_by_company(self, company_name: str) -> List[Application]:
        """Get all applications for a specific company"""
        return self.db.query(Application).filter(
            Application.company_name.ilike(f"%{company_name}%")
        ).all()
    
    def create(self, application_data: ApplicationCreate) -> Application:
        """Create a new application with contacts"""
        # Create the application
        db_application = Application(
            company_name=application_data.company_name,
            date_applied=application_data.date_applied,
            status=application_data.status
        )
        self.db.add(db_application)
        self.db.flush()  # Get the ID without committing
        
        # Create contacts if any
        if application_data.contacts:
            for contact_data in application_data.contacts:
                db_contact = Contact(
                    application_id=db_application.id,
                    name=contact_data.name,
                    linkedin_url=contact_data.linkedin_url
                )
                self.db.add(db_contact)
        
        self.db.commit()
        self.db.refresh(db_application)
        return db_application
    
    def update(
        self, 
        application_id: int, 
        application_data: ApplicationUpdate
    ) -> Optional[Application]:
        """Update an existing application"""
        db_application = self.get_by_id(application_id)
        
        if not db_application:
            return None
        
        # Update application fields
        db_application.company_name = application_data.company_name
        db_application.date_applied = application_data.date_applied
        db_application.status = application_data.status
        
        # Delete existing contacts
        self.db.query(Contact).filter(
            Contact.application_id == application_id
        ).delete()
        
        # Add new contacts
        if application_data.contacts:
            for contact_data in application_data.contacts:
                db_contact = Contact(
                    application_id=application_id,
                    name=contact_data.name,
                    linkedin_url=contact_data.linkedin_url
                )
                self.db.add(db_contact)
        
        self.db.commit()
        self.db.refresh(db_application)
        return db_application
    
    def delete(self, application_id: int) -> bool:
        """Delete an application"""
        db_application = self.get_by_id(application_id)
        
        if not db_application:
            return False
        
        self.db.delete(db_application)
        self.db.commit()
        return True
    
    def count(self) -> int:
        """Get total count of applications"""
        return self.db.query(Application).count()
    
    def count_by_status(self, status: str) -> int:
        """Get count of applications by status"""
        return self.db.query(Application).filter(
            Application.status == status
        ).count()