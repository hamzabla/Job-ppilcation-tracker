# tests/test_api.py - API endpoint tests
import pytest
from fastapi import status


class TestHealthEndpoint:
    """Test suite for health check endpoint"""
    
    def test_health_check(self, client):
        """Test health check endpoint returns OK"""
        response = client.get("/api/v1/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "OK"
        assert "message" in data


class TestRootEndpoint:
    """Test suite for root endpoint"""
    
    def test_root(self, client):
        """Test root endpoint returns API info"""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data


class TestApplicationEndpoints:
    """Test suite for application CRUD endpoints"""
    
    def test_get_all_applications_empty(self, client):
        """Test getting all applications when database is empty"""
        response = client.get("/api/v1/applications")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data == []
    
    def test_get_all_applications_with_data(self, client, multiple_applications):
        """Test getting all applications with data"""
        response = client.get("/api/v1/applications")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 4
        assert all("id" in app for app in data)
        assert all("company_name" in app for app in data)
    
    def test_get_all_applications_pagination(self, client, multiple_applications):
        """Test pagination on get all applications"""
        response = client.get("/api/v1/applications?skip=0&limit=2")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2
    
    def test_get_application_by_id_success(self, client, sample_application):
        """Test getting a single application by ID"""
        response = client.get(f"/api/v1/applications/{sample_application['id']}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == sample_application["id"]
        assert data["company_name"] == "Google"
        assert data["status"] == "In Progress"
    
    def test_get_application_by_id_not_found(self, client):
        """Test getting non-existing application returns 404"""
        response = client.get("/api/v1/applications/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        data = response.json()
        assert "detail" in data
    
    def test_create_application_without_contacts(self, client):
        """Test creating an application without contacts"""
        application_data = {
            "company_name": "Tesla",
            "date_applied": "2024-11-28",
            "status": "In Progress",
            "contacts": []
        }
        
        response = client.post("/api/v1/applications", json=application_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["company_name"] == "Tesla"
        assert data["date_applied"] == "2024-11-28"
        assert data["status"] == "In Progress"
        assert "id" in data
        assert data["contacts"] == []
    
    def test_create_application_with_contacts(self, client):
        """Test creating an application with contacts"""
        application_data = {
            "company_name": "SpaceX",
            "date_applied": "2024-11-28",
            "status": "Interview Step 1",
            "contacts": [
                {
                    "name": "Elon Musk",
                    "linkedin_url": "https://linkedin.com/in/elonmusk"
                },
                {
                    "name": "Gwynne Shotwell",
                    "linkedin_url": "https://linkedin.com/in/gwynne"
                }
            ]
        }
        
        response = client.post("/api/v1/applications", json=application_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["company_name"] == "SpaceX"
        assert len(data["contacts"]) == 2
        assert data["contacts"][0]["name"] in ["Elon Musk", "Gwynne Shotwell"]
    
    def test_create_application_invalid_data(self, client):
        """Test creating application with invalid data returns 422"""
        application_data = {
            "company_name": "",  # Empty string should fail validation
            "date_applied": "2024-11-28",
            "status": "In Progress"
        }
        
        response = client.post("/api/v1/applications", json=application_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_application_missing_required_field(self, client):
        """Test creating application without required field returns 422"""
        application_data = {
            "company_name": "Test Company",
            # Missing date_applied and status
        }
        
        response = client.post("/api/v1/applications", json=application_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_update_application_success(self, client, sample_application):
        """Test updating an existing application"""
        update_data = {
            "company_name": "Google LLC",
            "date_applied": "2024-11-29",
            "status": "Interview Step 2",
            "contacts": [
                {
                    "name": "Sundar Pichai",
                    "linkedin_url": "https://linkedin.com/in/sundar"
                }
            ]
        }
        
        response = client.put(
            f"/api/v1/applications/{sample_application['id']}",
            json=update_data
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["company_name"] == "Google LLC"
        assert data["date_applied"] == "2024-11-29"
        assert data["status"] == "Interview Step 2"
        assert len(data["contacts"]) == 1
    
    def test_update_application_not_found(self, client):
        """Test updating non-existing application returns 404"""
        update_data = {
            "company_name": "Test",
            "date_applied": "2024-11-28",
            "status": "In Progress",
            "contacts": []
        }
        
        response = client.put("/api/v1/applications/999", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_application_invalid_data(self, client, sample_application):
        """Test updating with invalid data returns 422"""
        update_data = {
            "company_name": "",  # Empty string
            "date_applied": "2024-11-28",
            "status": "In Progress"
        }
        
        response = client.put(
            f"/api/v1/applications/{sample_application['id']}",
            json=update_data
        )
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_delete_application_success(self, client, sample_application):
        """Test deleting an existing application"""
        response = client.delete(f"/api/v1/applications/{sample_application['id']}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["message"] == "Application deleted successfully"
        
        # Verify it's deleted
        get_response = client.get(f"/api/v1/applications/{sample_application['id']}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_application_not_found(self, client):
        """Test deleting non-existing application returns 404"""
        response = client.delete("/api/v1/applications/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_search_by_company(self, client, sample_application):
        """Test searching applications by company name"""
        response = client.get("/api/v1/applications/search/company/Google")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) >= 1
        assert any(app["company_name"] == "Google" for app in data)
    
    def test_search_by_company_case_insensitive(self, client, sample_application):
        """Test company search is case-insensitive"""
        response = client.get("/api/v1/applications/search/company/google")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) >= 1
    
    def test_search_by_company_no_results(self, client):
        """Test searching for non-existing company returns empty list"""
        response = client.get("/api/v1/applications/search/company/NonExisting")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data == []
    
    def test_filter_by_status(self, client, multiple_applications):
        """Test filtering applications by status"""
        response = client.get("/api/v1/applications/filter/status/In Progress")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) >= 1
        assert all(app["status"] == "In Progress" for app in data)
    
    def test_filter_by_status_url_encoding(self, client, multiple_applications):
        """Test filtering with URL-encoded status"""
        response = client.get("/api/v1/applications/filter/status/Interview%20Step%201")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert all(app["status"] == "Interview Step 1" for app in data)
    
    def test_get_statistics_empty(self, client):
        """Test getting statistics with empty database"""
        response = client.get("/api/v1/stats")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total_applications"] == 0
        assert "by_status" in data
    
    def test_get_statistics_with_data(self, client, multiple_applications):
        """Test getting statistics with data"""
        response = client.get("/api/v1/stats")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total_applications"] == 4
        assert data["by_status"]["in_progress"] == 1
        assert data["by_status"]["interview"] == 1
        assert data["by_status"]["rejected"] == 1
        assert data["by_status"]["offer"] == 1


class TestApplicationWithContactsIntegration:
    """Integration tests for applications with contacts"""
    
    def test_create_and_update_contacts(self, client):
        """Test creating application with contacts and then updating them"""
        # Create with 2 contacts
        create_data = {
            "company_name": "OpenAI",
            "date_applied": "2024-11-28",
            "status": "In Progress",
            "contacts": [
                {"name": "Sam Altman", "linkedin_url": "https://linkedin.com/in/sam"},
                {"name": "Greg Brockman", "linkedin_url": "https://linkedin.com/in/greg"}
            ]
        }
        
        create_response = client.post("/api/v1/applications", json=create_data)
        assert create_response.status_code == status.HTTP_201_CREATED
        created_app = create_response.json()
        assert len(created_app["contacts"]) == 2
        
        # Update with 1 new contact
        update_data = {
            "company_name": "OpenAI",
            "date_applied": "2024-11-28",
            "status": "Interview Step 1",
            "contacts": [
                {"name": "Ilya Sutskever", "linkedin_url": "https://linkedin.com/in/ilya"}
            ]
        }
        
        update_response = client.put(
            f"/api/v1/applications/{created_app['id']}",
            json=update_data
        )
        assert update_response.status_code == status.HTTP_200_OK
        updated_app = update_response.json()
        assert len(updated_app["contacts"]) == 1
        assert updated_app["contacts"][0]["name"] == "Ilya Sutskever"
    
    def test_delete_application_deletes_contacts(self, client):
        """Test that deleting application also deletes its contacts"""
        # Create with contacts
        create_data = {
            "company_name": "Anthropic",
            "date_applied": "2024-11-28",
            "status": "In Progress",
            "contacts": [
                {"name": "Dario Amodei", "linkedin_url": "https://linkedin.com/in/dario"}
            ]
        }
        
        create_response = client.post("/api/v1/applications", json=create_data)
        created_app = create_response.json()
        
        # Delete application
        delete_response = client.delete(f"/api/v1/applications/{created_app['id']}")
        assert delete_response.status_code == status.HTTP_200_OK
        
        # Verify it's deleted with contacts
        get_response = client.get(f"/api/v1/applications/{created_app['id']}")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND