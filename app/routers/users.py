"""
User API routes with improved error handling and pagination.
"""
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.services.user_service import UserService
from app.schemas.user import (
    UserCreate, UserUpdate, UserResponse, UserLogin, 
    LoginResponse, MessageResponse, UserCountResponse,
    UserListResponse, UserSearchResponse
)
from app.utils.exceptions import (
    UserNotFoundError, UserAlreadyExistsError, 
    InvalidCredentialsError, DatabaseError
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["users"])


@router.get("/", response_model=MessageResponse)
async def health_check():
    """Health check endpoint."""
    return MessageResponse(message="User Management System", status="success")


@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    limit: int = Query(50, ge=1, le=100, description="Maximum number of users to return"),
    offset: int = Query(0, ge=0, description="Number of users to skip"),
    active_only: bool = Query(True, description="Only return active users"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all users with pagination.
    
    - **limit**: Maximum number of users to return (1-100)
    - **offset**: Number of users to skip for pagination
    - **active_only**: If true, only return active users
    """
    try:
        users = await UserService.get_all_users(db, limit=limit, offset=offset, active_only=active_only)
        return [UserResponse.model_validate(user) for user in users]
    except DatabaseError as e:
        logger.error(f"Database error fetching users: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error fetching users: {e}")
        raise


@router.get("/user/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int = Path(..., ge=1, description="The ID of the user to get"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user by ID.
    
    - **user_id**: The ID of the user to retrieve
    """
    try:
        user = await UserService.get_user_by_id(db, user_id)
        
        if not user:
            raise UserNotFoundError(f"User with ID {user_id} not found")
        
        return UserResponse.model_validate(user)
    except (UserNotFoundError, DatabaseError):
        # These exceptions are handled by exception handlers
        raise
    except Exception as e:
        logger.error(f"Unexpected error fetching user {user_id}: {e}")
        raise


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Create a new user.
    
    - **name**: User's full name (2-100 characters)
    - **email**: Valid email address
    - **password**: Strong password (min 8 chars with uppercase, lowercase, number, and special character)
    """
    try:
        user = await UserService.create_user(db, user_data.model_dump())
        logger.info(f"User created: {user.email}")
        return UserResponse.model_validate(user)
    except (UserAlreadyExistsError, DatabaseError):
        # These exceptions are handled by exception handlers
        raise
    except Exception as e:
        logger.error(f"Unexpected error creating user: {e}")
        raise


@router.put("/user/{user_id}", response_model=UserResponse)
async def update_user(
    user_data: UserUpdate,
    user_id: int = Path(..., ge=1, description="The ID of the user to update"),
    db: AsyncSession = Depends(get_db)
):
    """
    Update user information.
    
    - **user_id**: The ID of the user to update
    - **name**: Optional - User's full name (2-100 characters)
    - **email**: Optional - Valid email address
    - **is_active**: Optional - User's active status
    """
    try:
        user = await UserService.update_user(db, user_id, user_data.model_dump(exclude_unset=True))
        logger.info(f"User updated: {user_id}")
        return UserResponse.model_validate(user)
    except (UserNotFoundError, UserAlreadyExistsError, DatabaseError):
        # These exceptions are handled by exception handlers
        raise
    except Exception as e:
        logger.error(f"Unexpected error updating user {user_id}: {e}")
        raise


@router.delete("/user/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: int = Path(..., ge=1, description="The ID of the user to delete"),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user by ID.
    
    - **user_id**: The ID of the user to delete
    """
    try:
        await UserService.delete_user(db, user_id)
        logger.info(f"User deleted: {user_id}")
        return MessageResponse(message="User deleted successfully", status="success")
    except (UserNotFoundError, DatabaseError):
        # These exceptions are handled by exception handlers
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting user {user_id}: {e}")
        raise


@router.get("/search", response_model=List[UserResponse])
async def search_users(
    name: str = Query(..., min_length=1, max_length=100, description="Name to search for"),
    limit: int = Query(50, ge=1, le=100, description="Maximum number of results to return"),
    db: AsyncSession = Depends(get_db)
):
    """
    Search users by name.
    
    - **name**: Name to search for (case-insensitive partial match)
    - **limit**: Maximum number of results to return (1-100)
    """
    try:
        users = await UserService.search_users_by_name(db, name, limit=limit)
        return [UserResponse.model_validate(user) for user in users]
    except DatabaseError:
        # This exception is handled by exception handler
        raise
    except Exception as e:
        logger.error(f"Unexpected error searching users by name '{name}': {e}")
        raise


@router.post("/login", response_model=LoginResponse)
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """
    Authenticate user login.
    
    - **email**: User's email address
    - **password**: User's password
    """
    try:
        user = await UserService.authenticate_user(db, login_data.email, login_data.password)
        logger.info(f"Successful login for user: {user.email}")
        return LoginResponse(
            status="success", 
            user_id=user.id,
            message="Login successful"
        )
    except InvalidCredentialsError:
        logger.warning(f"Failed login attempt for email: {login_data.email}")
        return LoginResponse(
            status="failed", 
            user_id=None,
            message="Invalid email or password"
        )
    except DatabaseError:
        # This exception is handled by exception handler
        raise
    except Exception as e:
        logger.error(f"Unexpected error during login for {login_data.email}: {e}")
        raise


@router.get("/users/count", response_model=UserCountResponse)
async def get_user_count(
    active_only: bool = Query(True, description="Only count active users"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get total count of users.
    
    - **active_only**: If true, only count active users
    """
    try:
        count = await UserService.get_user_count(db, active_only=active_only)
        return UserCountResponse(
            count=count,
            active_only=active_only,
            status="success"
        )
    except DatabaseError:
        # This exception is handled by exception handler
        raise
    except Exception as e:
        logger.error(f"Unexpected error getting user count: {e}")
        raise


@router.patch("/user/{user_id}/deactivate", response_model=UserResponse)
async def deactivate_user(
    user_id: int = Path(..., ge=1, description="The ID of the user to deactivate"),
    db: AsyncSession = Depends(get_db)
):
    """
    Deactivate a user (soft delete).
    
    - **user_id**: The ID of the user to deactivate
    """
    try:
        user = await UserService.deactivate_user(db, user_id)
        logger.info(f"User deactivated: {user_id}")
        return UserResponse.model_validate(user)
    except (UserNotFoundError, DatabaseError):
        # These exceptions are handled by exception handlers
        raise
    except Exception as e:
        logger.error(f"Unexpected error deactivating user {user_id}: {e}")
        raise


@router.patch("/user/{user_id}/activate", response_model=UserResponse)
async def activate_user(
    user_id: int = Path(..., ge=1, description="The ID of the user to activate"),
    db: AsyncSession = Depends(get_db)
):
    """
    Activate a user.
    
    - **user_id**: The ID of the user to activate
    """
    try:
        user = await UserService.activate_user(db, user_id)
        logger.info(f"User activated: {user_id}")
        return UserResponse.model_validate(user)
    except (UserNotFoundError, DatabaseError):
        # These exceptions are handled by exception handlers
        raise
    except Exception as e:
        logger.error(f"Unexpected error activating user {user_id}: {e}")
        raise