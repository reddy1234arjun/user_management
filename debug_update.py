#!/usr/bin/env python3

from app.schemas.user import UserUpdate

# Test the UserUpdate schema directly
try:
    update_data = {
        "name": "Updated Name",
        "email": "updated@test.com"
    }
    
    user_update = UserUpdate(**update_data)
    print(f"Success: {user_update}")
    print(f"Name: {user_update.name}")
    print(f"Email: {user_update.email}")
    print(f"Is Active: {user_update.is_active}")
    
except Exception as e:
    print(f"Error: {e}")
    print(f"Error type: {type(e)}")