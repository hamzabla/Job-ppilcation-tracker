# tests/test_repositories.py - Repository layer tests
import pytest
from app.repositories import ApplicationRepository
from app.schemas import ApplicationCreate, ApplicationUpdate, ContactCreate
from app.models import Application, Contact


@pytest.fixture
def sample_application_repo(db_session):
    """Create a sample application for repository testing"""
    application = Application(
        company_name="Google",
        date_applied="2024-11-27",
        status="In Progress"
    )
    db_session.add(application)
    db_session.commit()
    db_session.refresh(application)
    return application


@pytest.fixture
def sample_application_with_contacts_repo(db_session):
    """Create a sample application with contacts for repository testing"""
    application = Application(
        company_name="Microsoft",
        date_applied="2024-11-26",
        status="Interview Step 1"
    )
    db_session.add(application)
    db_session.flush()
    
    contact1 = Contact(
        application_id=application.id,
        name="John Doe",
        linkedin_url="https://linkedin.com/in/johndoe"
    )
    contact2 = Contact(
        application_id=application.id,
        name="Jane Smith",
        linkedin_url="https://linkedin.com/in/janesmith"
    )
    
    db_session.add(contact1)
    db_session.add(contact2)
    db_session.commit()
    db_session.refresh(application)
    
    return application


@pytest.fixture
def multiple_applications_repo(db_session):
    """Create multiple applications for repository testing"""
    applications = [
        Application(
            company_name="Google",
            date_applied="2024-11-27",
            status="In Progress"
        ),
        Application(
            company_name="Microsoft",
            date_applied="2024-11-26",
            status="Interview Step 1"
        ),
        Application(
            company_name="Amazon",
            date_applied="2024-11-25",
            status="Rejected"
        ),
        Application(
            company_name="Meta",
            date_applied="2024-11-24",
            status="Offer"
        ),
    ]
    
    for app in applications:
        db_session.add(app)
    
    db_session.commit()
    
    for app in applications:
        db_session.refresh(app)
    
    return applications


class TestApplicationRepository:
    """Test suite for ApplicationRepository"""
    
    def test_get_by_id_existing(self, db_session, sample_application_repo):
        """Test getting an existing application by ID"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_id(sample_application_repo.id)
        
        assert result is not None
        assert result.id == sample_application_repo.id
        assert result.company_name == "Google"
        assert result.status == "In Progress"
    
    def test_get_by_id_non_existing(self, db_session):
        """Test getting a non-existing application"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_id(999)
        
        assert result is None
    
    def test_get_all_empty(self, db_session):
        """Test getting all applications when database is empty"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_all()
        
        assert result == []
    
    def test_get_all_with_data(self, db_session, multiple_applications_repo):
        """Test getting all applications with pagination"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_all()
        
        assert len(result) == 4
        assert result[0].company_name in ["Google", "Microsoft", "Amazon", "Meta"]
    
    def test_get_all_with_pagination(self, db_session, multiple_applications_repo):
        """Test pagination works correctly"""
        repo = ApplicationRepository(db_session)
        
        # Get first 2 records
        page1 = repo.get_all(skip=0, limit=2)
        assert len(page1) == 2
        
        # Get next 2 records
        page2 = repo.get_all(skip=2, limit=2)
        assert len(page2) == 2
        
        # Ensure they're different
        page1_ids = [app.id for app in page1]
        page2_ids = [app.id for app in page2]
        assert set(page1_ids).isdisjoint(set(page2_ids))
    
    def test_create_application_without_contacts(self, db_session):
        """Test creating an application without contacts"""
        repo = ApplicationRepository(db_session)
        
        application_data = ApplicationCreate(
            company_name="Apple",
            date_applied="2024-11-28",
            status="In Progress",
            contacts=[]
        )
        
        result = repo.create(application_data)
        
        assert result.id is not None
        assert result.company_name == "Apple"
        assert result.date_applied == "2024-11-28"
        assert result.status == "In Progress"
        assert len(result.contacts) == 0
    
    def test_create_application_with_contacts(self, db_session):
        """Test creating an application with contacts"""
        repo = ApplicationRepository(db_session)
        
        contact1 = ContactCreate(name="Alice", linkedin_url="https://linkedin.com/in/alice")
        contact2 = ContactCreate(name="Bob", linkedin_url="https://linkedin.com/in/bob")
        
        application_data = ApplicationCreate(
            company_name="Netflix",
            date_applied="2024-11-28",
            status="Interview Step 2",
            contacts=[contact1, contact2]
        )
        
        result = repo.create(application_data)
        
        assert result.id is not None
        assert result.company_name == "Netflix"
        assert len(result.contacts) == 2
        assert result.contacts[0].name in ["Alice", "Bob"]
        assert result.contacts[1].name in ["Alice", "Bob"]
    
    def test_update_application(self, db_session, sample_application_repo):
        """Test updating an existing application"""
        repo = ApplicationRepository(db_session)
        
        update_data = ApplicationUpdate(
            company_name="Google Inc.",
            date_applied="2024-11-29",
            status="Interview Step 1",
            contacts=[]
        )
        
        result = repo.update(sample_application_repo.id, update_data)
        
        assert result is not None
        assert result.company_name == "Google Inc."
        assert result.date_applied == "2024-11-29"
        assert result.status == "Interview Step 1"
    
    def test_update_non_existing_application(self, db_session):
        """Test updating a non-existing application"""
        repo = ApplicationRepository(db_session)
        
        update_data = ApplicationUpdate(
            company_name="Test",
            date_applied="2024-11-28",
            status="In Progress",
            contacts=[]
        )
        
        result = repo.update(999, update_data)
        
        assert result is None
    
    def test_update_application_contacts(self, db_session, sample_application_with_contacts_repo):
        """Test updating application and replacing contacts"""
        repo = ApplicationRepository(db_session)
        
        # Original has 2 contacts
        assert len(sample_application_with_contacts_repo.contacts) == 2
        
        new_contact = ContactCreate(name="New Person", linkedin_url="https://linkedin.com/in/new")
        update_data = ApplicationUpdate(
            company_name=sample_application_with_contacts_repo.company_name,
            date_applied=sample_application_with_contacts_repo.date_applied,
            status=sample_application_with_contacts_repo.status,
            contacts=[new_contact]
        )
        
        result = repo.update(sample_application_with_contacts_repo.id, update_data)
        
        # Should now have only 1 contact
        assert len(result.contacts) == 1
        assert result.contacts[0].name == "New Person"
    
    def test_delete_existing_application(self, db_session, sample_application_repo):
        """Test deleting an existing application"""
        repo = ApplicationRepository(db_session)
        
        result = repo.delete(sample_application_repo.id)
        
        assert result is True
        
        # Verify it's actually deleted
        deleted_app = repo.get_by_id(sample_application_repo.id)
        assert deleted_app is None
    
    def test_delete_non_existing_application(self, db_session):
        """Test deleting a non-existing application"""
        repo = ApplicationRepository(db_session)
        
        result = repo.delete(999)
        
        assert result is False
    
    def test_delete_cascade_contacts(self, db_session, sample_application_with_contacts_repo):
        """Test that deleting application also deletes contacts (cascade)"""
        repo = ApplicationRepository(db_session)
        
        app_id = sample_application_with_contacts_repo.id
        contact_count = len(sample_application_with_contacts_repo.contacts)
        
        assert contact_count == 2
        
        # Delete application
        result = repo.delete(app_id)
        assert result is True
        
        # Verify contacts are also deleted (cascade)
        remaining_contacts = db_session.query(Contact).filter(
            Contact.application_id == app_id
        ).all()
        assert len(remaining_contacts) == 0
    
    def test_count_empty(self, db_session):
        """Test counting applications in empty database"""
        repo = ApplicationRepository(db_session)
        
        count = repo.count()
        
        assert count == 0
    
    def test_count_with_data(self, db_session, multiple_applications_repo):
        """Test counting applications with data"""
        repo = ApplicationRepository(db_session)
        
        count = repo.count()
        
        assert count == 4
    
    def test_count_by_status(self, db_session, multiple_applications_repo):
        """Test counting applications by status"""
        repo = ApplicationRepository(db_session)
        
        in_progress_count = repo.count_by_status("In Progress")
        interview_count = repo.count_by_status("Interview Step 1")
        rejected_count = repo.count_by_status("Rejected")
        
        assert in_progress_count == 1
        assert interview_count == 1
        assert rejected_count == 1
    
    def test_get_by_status(self, db_session, multiple_applications_repo):
        """Test filtering applications by status"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_status("In Progress")
        
        assert len(result) == 1
        assert result[0].status == "In Progress"
        assert result[0].company_name == "Google"
    
    def test_get_by_company_exact(self, db_session, sample_application_repo):
        """Test searching applications by exact company name"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_company("Google")
        
        assert len(result) == 1
        assert result[0].company_name == "Google"
    
    def test_get_by_company_partial(self, db_session, sample_application_repo):
        """Test searching applications by partial company name"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_company("goog")
        
        assert len(result) == 1
        assert result[0].company_name == "Google"
    
    def test_get_by_company_case_insensitive(self, db_session, sample_application_repo):
        """Test company search is case-insensitive"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_company("GOOGLE")
        
        assert len(result) == 1
        assert result[0].company_name == "Google"
    
    def test_get_by_company_no_match(self, db_session, sample_application_repo):
        """Test searching for non-existing company"""
        repo = ApplicationRepository(db_session)
        
        result = repo.get_by_company("NonExistingCompany")
        
        assert len(result) == 0