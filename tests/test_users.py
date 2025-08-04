"""
Tests for user endpoints.
"""
import pytest
import pytest_asyncio
from fastapi import status


class TestUserCreation:
    """Test user creation functionality."""
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, client, sample_user_data):
        """Test successful user creation."""
        response = client.post("/api/v1/users", json=sample_user_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["name"] == sample_user_data["name"]
        assert data["email"] == sample_user_data["email"]
        assert "password" not in data  # Password should not be returned
        assert "id" in data
    
    @pytest.mark.asyncio
    async def test_create_user_duplicate_email(self, client, sample_user_data):
        """Test creating user with duplicate email."""
        # Create first user
        client.post("/api/v1/users", json=sample_user_data)
        
        # Try to create second user with same email
        response = client.post("/api/v1/users", json=sample_user_data)
        
        assert response.status_code == status.HTTP_409_CONFLICT
        assert "already exists" in response.json()["message"]
    
    def test_create_user_invalid_email(self, client):
        """Test creating user with invalid email."""
        invalid_data = {
            "name": "Test User",
            "email": "invalid-email",
            "password": "testpassword123"
        }
        
        response = client.post("/api/v1/users", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_create_user_short_password(self, client):
        """Test creating user with short password."""
        invalid_data = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "123"  # Too short
        }
        
        response = client.post("/api/v1/users", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUserLogin:
    """Test user login functionality."""
    
    @pytest.mark.asyncio
    async def test_login_success(self, client, sample_users):
        """Test successful login."""
        login_data = {
            "email": "john@test.com",
            "password": "Password123!"
        }
        
        response = client.post("/api/v1/login", json=login_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "success"
        assert data["user_id"] is not None
    
    @pytest.mark.asyncio
    async def test_login_invalid_email(self, client, sample_users):
        """Test login with invalid email."""
        login_data = {
            "email": "nonexistent@test.com",
            "password": "Password123!"
        }
        
        response = client.post("/api/v1/login", json=login_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "failed"
        assert data["user_id"] is None
    
    @pytest.mark.asyncio
    async def test_login_invalid_password(self, client, sample_users):
        """Test login with invalid password."""
        login_data = {
            "email": "john@test.com",
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/login", json=login_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "failed"
        assert data["user_id"] is None


class TestUserSearch:
    """Test user search functionality."""
    
    @pytest.mark.asyncio
    async def test_search_users_by_name(self, client, sample_users):
        """Test searching users by name."""
        response = client.get("/api/v1/search?name=John")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == "John Doe"
        assert "password" not in data[0]
    
    @pytest.mark.asyncio
    async def test_search_users_partial_match(self, client, sample_users):
        """Test searching users with partial name match."""
        response = client.get("/api/v1/search?name=J")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2  # Both John and Jane
    
    @pytest.mark.asyncio
    async def test_search_users_no_results(self, client, sample_users):
        """Test searching users with no results."""
        response = client.get("/api/v1/search?name=NonExistent")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 0
    
    @pytest.mark.asyncio
    async def test_search_users_empty_query(self, client, sample_users):
        """Test searching users with empty query."""
        response = client.get("/api/v1/search?name=")
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUserCRUD:
    """Test user CRUD operations."""
    
    @pytest.mark.asyncio
    async def test_get_all_users(self, client, sample_users):
        """Test getting all users."""
        response = client.get("/api/v1/users")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 2
        for user in data:
            assert "password" not in user
    
    @pytest.mark.asyncio
    async def test_get_user_by_id(self, client, sample_users):
        """Test getting user by ID."""
        response = client.get("/api/v1/user/1")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == 1
        assert "password" not in data
    
    @pytest.mark.asyncio
    async def test_get_user_not_found(self, client, sample_users):
        """Test getting non-existent user."""
        response = client.get("/api/v1/user/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_update_user(self, client, sample_users):
        """Test updating user."""
        update_data = {
            "name": "Updated Name",
            "email": "updated@test.com"
        }
        
        response = client.put("/api/v1/user/1", json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["email"] == "updated@test.com"
    
    @pytest.mark.asyncio
    async def test_update_user_not_found(self, client, sample_users):
        """Test updating non-existent user."""
        update_data = {"name": "Updated Name"}
        
        response = client.put("/api/v1/user/999", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_delete_user(self, client, sample_users):
        """Test deleting user."""
        response = client.delete("/api/v1/user/1")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "deleted successfully" in data["message"]
        
        # Verify user is deleted
        get_response = client.get("/api/v1/user/1")
        assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, client, sample_users):
        """Test deleting non-existent user."""
        response = client.delete("/api/v1/user/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestHealthCheck:
    """Test health check endpoint."""
    
    @pytest.mark.asyncio
    async def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/v1/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "User Management System" in data["message"]
    
    @pytest.mark.asyncio
    async def test_legacy_health_check(self, client):
        """Test legacy health check endpoint."""
        response = client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "User Management System" in data["message"]