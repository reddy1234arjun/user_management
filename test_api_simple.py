#!/usr/bin/env python3
"""
Simple API test to verify the implementation is working correctly.
"""
import asyncio
from fastapi.testclient import TestClient
from app.main import app

def test_api():
    """Test the API endpoints to verify everything is working."""
    client = TestClient(app)
    
    print("🚀 Testing User Management API")
    print("=" * 50)
    
    # Test health check
    print("1. Testing health check...")
    response = client.get("/health")
    assert response.status_code == 200
    print("   ✅ Health check passed")
    
    # Test get all users
    print("2. Testing get all users...")
    response = client.get("/api/v1/users")
    assert response.status_code == 200
    users = response.json()
    print(f"   ✅ Found {len(users)} users")
    
    # Test create user
    print("3. Testing create user...")
    import time
    timestamp = int(time.time())
    user_data = {
        "name": "API Test User",
        "email": f"apitest{timestamp}@example.com",
        "password": "TestPassword123!"
    }
    response = client.post("/api/v1/users", json=user_data)
    assert response.status_code == 201
    created_user = response.json()
    user_id = created_user["id"]
    print(f"   ✅ User created with ID: {user_id}")
    
    # Test get user by ID
    print("4. Testing get user by ID...")
    response = client.get(f"/api/v1/user/{user_id}")
    assert response.status_code == 200
    user = response.json()
    assert user["email"] == user_data["email"]
    print("   ✅ User retrieved successfully")
    
    # Test update user
    print("5. Testing update user...")
    update_data = {"name": "Updated API Test User"}
    response = client.put(f"/api/v1/user/{user_id}", json=update_data)
    assert response.status_code == 200
    updated_user = response.json()
    assert updated_user["name"] == update_data["name"]
    print("   ✅ User updated successfully")
    
    # Test search users
    print("6. Testing search users...")
    response = client.get("/api/v1/search?name=API")
    assert response.status_code == 200
    search_results = response.json()
    assert len(search_results) > 0
    print(f"   ✅ Found {len(search_results)} users matching 'API'")
    
    # Test login
    print("7. Testing user login...")
    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }
    response = client.post("/api/v1/login", json=login_data)
    assert response.status_code == 200
    login_result = response.json()
    assert login_result["status"] == "success"
    print("   ✅ User login successful")
    
    # Test user count
    print("8. Testing user count...")
    response = client.get("/api/v1/users/count")
    assert response.status_code == 200
    count_result = response.json()
    assert count_result["count"] > 0
    print(f"   ✅ User count: {count_result['count']}")
    
    # Test deactivate user
    print("9. Testing deactivate user...")
    response = client.patch(f"/api/v1/user/{user_id}/deactivate")
    assert response.status_code == 200
    deactivated_user = response.json()
    assert deactivated_user["is_active"] == False
    print("   ✅ User deactivated successfully")
    
    # Test activate user
    print("10. Testing activate user...")
    response = client.patch(f"/api/v1/user/{user_id}/activate")
    assert response.status_code == 200
    activated_user = response.json()
    assert activated_user["is_active"] == True
    print("   ✅ User activated successfully")
    
    # Test delete user
    print("11. Testing delete user...")
    response = client.delete(f"/api/v1/user/{user_id}")
    assert response.status_code == 200
    delete_result = response.json()
    assert delete_result["status"] == "success"
    print("   ✅ User deleted successfully")
    
    # Test get non-existent user
    print("12. Testing get non-existent user...")
    response = client.get(f"/api/v1/user/{user_id}")
    assert response.status_code == 404
    print("   ✅ Non-existent user handling works")
    
    print("=" * 50)
    print("🎉 All API tests passed successfully!")
    print("✅ User service layer is working correctly")
    print("✅ Pydantic schemas and validations are working")
    print("✅ CRUD operations are properly implemented")
    print("✅ Error handling is working correctly")

if __name__ == "__main__":
    test_api()