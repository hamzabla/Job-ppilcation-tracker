# tests/conftest.py - Pytest configuration and fixtures
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.main import create_application
from app.core.database import Base
from app.dependencies import get_db
from app.models import Application, Contact


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Create tables once
Base.metadata.create_all(bind=engine)


@pytest.fixture(scope="function", autouse=True)
def clear_database():
    """Clear all data from tables before each test"""
    connection = engine.connect()
    transaction = connection.begin()
    
    # Delete all data from tables
    for table in reversed(Base.metadata.sorted_tables):
        connection.execute(table.delete())
    
    transaction.commit()
    connection.close()
    yield
    

def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database session for each test - for repository tests"""
    session = TestingSessionLocal()
    
    yield session
    
    session.close()


@pytest.fixture(scope="function")
def client():
    """Create a test client with overridden database dependency - for API tests"""
    app = create_application()
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


# Fixtures for API tests (use client to create via API)
@pytest.fixture
def sample_application(client):
    """Create a sample application via API for API tests"""
    application_data = {
        "company_name": "Google",
        "date_applied": "2024-11-27",
        "status": "In Progress",
        "contacts": []
    }
    
    response = client.post("/api/v1/applications", json=application_data)
    return response.json()


@pytest.fixture
def sample_application_with_contacts(client):
    """Create a sample application with contacts via API for API tests"""
    application_data = {
        "company_name": "Microsoft",
        "date_applied": "2024-11-26",
        "status": "Interview Step 1",
        "contacts": [
            {
                "name": "John Doe",
                "linkedin_url": "https://linkedin.com/in/johndoe"
            },
            {
                "name": "Jane Smith",
                "linkedin_url": "https://linkedin.com/in/janesmith"
            }
        ]
    }
    
    response = client.post("/api/v1/applications", json=application_data)
    return response.json()


@pytest.fixture
def multiple_applications(client):
    """Create multiple applications via API for API tests"""
    applications_data = [
        {
            "company_name": "Google",
            "date_applied": "2024-11-27",
            "status": "In Progress",
            "contacts": []
        },
        {
            "company_name": "Microsoft",
            "date_applied": "2024-11-26",
            "status": "Interview Step 1",
            "contacts": []
        },
        {
            "company_name": "Amazon",
            "date_applied": "2024-11-25",
            "status": "Rejected",
            "contacts": []
        },
        {
            "company_name": "Meta",
            "date_applied": "2024-11-24",
            "status": "Offer",
            "contacts": []
        },
    ]
    
    created_apps = []
    for app_data in applications_data:
        response = client.post("/api/v1/applications", json=app_data)
        created_apps.append(response.json())
    
    return created_apps


# Fixtures for repository tests (use db_session directly)
@pytest.fixture
def sample_application_repo(db_session):
    """Create a sample application directly for repository tests"""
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
    """Create a sample application with contacts directly for repository tests"""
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
    """Create multiple applications directly for repository tests"""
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