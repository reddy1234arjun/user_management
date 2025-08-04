"""
User service layer for business logic and database operations.
This service handles all user-related operations with proper error handling and validation.
"""
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

from sqlalchemy import select, update, delete, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models.user import User
from app.core.security import hash_password, verify_password
from app.utils.exceptions import (
    UserNotFoundError, 
    UserAlreadyExistsError, 
    InvalidCredentialsError, 
    DatabaseError
)

logger = logging.getLogger(__name__)


class UserService:
    """Service class for user-related operations."""
    
    @staticmethod
    async def get_all_users(
        db: AsyncSession, 
        limit: int = 100, 
        offset: int = 0, 
        active_only: bool = True
    ) -> List[User]:
        """
        Get all users from database with pagination.
        
        Args:
            db: Database session
            limit: Maximum number of users to return
            offset: Number of users to skip
            active_only: If True, only return active users
            
        Returns:
            List of User objects
            
        Raises:
            DatabaseError: If there's a database error
        """
        logger.info(f"Fetching users with limit={limit}, offset={offset}, active_only={active_only}")
        
        try:
            # Build query with SQLAlchemy 2.0 style
            query = select(User).order_by(User.id)
            
            # Apply filters
            if active_only:
                query = query.where(User.is_active == True)
                
            # Apply pagination
            query = query.limit(limit).offset(offset)
            
            # Execute query
            result = await db.execute(query)
            users = list(result.scalars().all())
            
            logger.info(f"Successfully fetched {len(users)} users")
            return users
            
        except SQLAlchemyError as e:
            logger.error(f"Database error fetching users: {e}")
            raise DatabaseError(f"Failed to fetch users: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching users: {e}")
            raise DatabaseError(f"Unexpected error occurred while fetching users: {str(e)}")

    @staticmethod
    async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
        """
        Get user by ID.
        
        Args:
            db: Database session
            user_id: User ID to find
            
        Returns:
            User object if found, None otherwise
            
        Raises:
            DatabaseError: If there's a database error
        """
        logger.info(f"Fetching user with ID: {user_id}")
        
        try:
            # Build query with SQLAlchemy 2.0 style
            query = select(User).where(User.id == user_id)
            
            # Execute query
            result = await db.execute(query)
            user = result.scalar_one_or_none()
            
            if user:
                logger.info(f"User found with ID: {user_id}")
            else:
                logger.info(f"No user found with ID: {user_id}")
                
            return user
            
        except SQLAlchemyError as e:
            logger.error(f"Database error fetching user {user_id}: {e}")
            raise DatabaseError(f"Failed to fetch user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching user {user_id}: {e}")
            raise DatabaseError(f"Unexpected error occurred while fetching user: {str(e)}")

    @staticmethod
    async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
        """
        Get user by email (case-insensitive).
        
        Args:
            db: Database session
            email: Email address to find
            
        Returns:
            User object if found, None otherwise
            
        Raises:
            DatabaseError: If there's a database error
        """
        logger.info(f"Fetching user with email: {email}")
        
        try:
            # Build query with SQLAlchemy 2.0 style (case-insensitive)
            query = select(User).where(func.lower(User.email) == email.lower())
            
            # Execute query
            result = await db.execute(query)
            user = result.scalar_one_or_none()
            
            if user:
                logger.info(f"User found with email: {email}")
            else:
                logger.info(f"No user found with email: {email}")
                
            return user
            
        except SQLAlchemyError as e:
            logger.error(f"Database error fetching user by email {email}: {e}")
            raise DatabaseError(f"Failed to fetch user by email: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error fetching user by email {email}: {e}")
            raise DatabaseError(f"Unexpected error occurred while fetching user by email: {str(e)}")

    @staticmethod
    async def create_user(db: AsyncSession, user_data: Dict[str, Any]) -> User:
        """
        Create a new user.
        
        Args:
            db: Database session
            user_data: Dictionary containing user data (name, email, password)
            
        Returns:
            Created User object
            
        Raises:
            UserAlreadyExistsError: If user with the same email already exists
            DatabaseError: If there's a database error
        """
        logger.info(f"Creating new user with email: {user_data.get('email', 'N/A')}")
        
        try:
            # Validate required fields
            required_fields = ['name', 'email', 'password']
            for field in required_fields:
                if field not in user_data or not user_data[field]:
                    raise ValueError(f"Required field '{field}' is missing or empty")
            
            # Check if user already exists - case insensitive
            existing_user = await UserService.get_user_by_email(db, user_data["email"])
            if existing_user:
                logger.warning(f"User with email {user_data['email']} already exists")
                raise UserAlreadyExistsError(f"User with email {user_data['email']} already exists")
            
            # Hash password
            hashed_password = hash_password(user_data["password"])
            
            # Create user
            db_user = User(
                name=user_data["name"],
                email=user_data["email"],
                password=hashed_password,
                is_active=True
            )
            
            # Add to session and commit
            db.add(db_user)
            await db.commit()
            await db.refresh(db_user)
            
            logger.info(f"User created successfully with ID: {db_user.id}")
            return db_user
            
        except UserAlreadyExistsError:
            await db.rollback()
            raise
        except ValueError as e:
            await db.rollback()
            logger.error(f"Validation error creating user: {e}")
            raise DatabaseError(f"Validation error: {str(e)}")
        except IntegrityError as e:
            await db.rollback()
            logger.error(f"IntegrityError creating user: {e}")
            raise UserAlreadyExistsError("User with this email already exists")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"Database error creating user: {e}")
            raise DatabaseError(f"Failed to create user: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"Unexpected error creating user: {e}")
            raise DatabaseError(f"Unexpected error occurred while creating user: {str(e)}")

    @staticmethod
    async def update_user(db: AsyncSession, user_id: int, user_data: Dict[str, Any]) -> User:
        """
        Update user information.
        
        Args:
            db: Database session
            user_id: ID of user to update
            user_data: Dictionary containing fields to update
            
        Returns:
            Updated User object
            
        Raises:
            UserNotFoundError: If user with given ID doesn't exist
            UserAlreadyExistsError: If trying to update email to one that's already taken
            DatabaseError: If there's a database error
        """
        logger.info(f"Updating user with ID: {user_id}")
        
        try:
            # Check if user exists
            db_user = await UserService.get_user_by_id(db, user_id)
            if not db_user:
                logger.warning(f"User with ID {user_id} not found")
                raise UserNotFoundError(f"User with ID {user_id} not found")
            
            update_data = {}
            
            # Update name if provided
            if "name" in user_data and user_data["name"] is not None:
                if not user_data["name"].strip():
                    raise ValueError("Name cannot be empty")
                update_data["name"] = user_data["name"]
            
            # Update email if provided
            if "email" in user_data and user_data["email"] is not None:
                if not user_data["email"].strip():
                    raise ValueError("Email cannot be empty")
                    
                # Check if email is already taken by another user
                existing_user = await UserService.get_user_by_email(db, user_data["email"])
                if existing_user and existing_user.id != user_id:
                    logger.warning(f"Email {user_data['email']} already taken by another user")
                    raise UserAlreadyExistsError("Email already taken by another user")
                update_data["email"] = user_data["email"]
            
            # Update is_active if provided
            if "is_active" in user_data and user_data["is_active"] is not None:
                update_data["is_active"] = bool(user_data["is_active"])
            
            if not update_data:
                logger.info(f"No updates provided for user {user_id}")
                return db_user
            
            # Add updated_at timestamp
            update_data["updated_at"] = datetime.now()
            
            # Update user with SQLAlchemy 2.0 style
            stmt = (
                update(User)
                .where(User.id == user_id)
                .values(**update_data)
            )
            
            await db.execute(stmt)
            await db.commit()
            
            # Get updated user
            updated_user = await UserService.get_user_by_id(db, user_id)
            if not updated_user:
                # This should not happen, but just in case
                raise DatabaseError(f"Failed to retrieve updated user with ID {user_id}")
            
            logger.info(f"User updated successfully: {user_id}")
            return updated_user
            
        except (UserNotFoundError, UserAlreadyExistsError):
            await db.rollback()
            raise
        except ValueError as e:
            await db.rollback()
            logger.error(f"Validation error updating user {user_id}: {e}")
            raise DatabaseError(f"Validation error: {str(e)}")
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"Database error updating user {user_id}: {e}")
            raise DatabaseError(f"Failed to update user: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"Unexpected error updating user {user_id}: {e}")
            raise DatabaseError(f"Unexpected error occurred while updating user: {str(e)}")

    @staticmethod
    async def delete_user(db: AsyncSession, user_id: int) -> bool:
        """
        Delete user by ID.
        
        Args:
            db: Database session
            user_id: ID of user to delete
            
        Returns:
            True if user was deleted
            
        Raises:
            UserNotFoundError: If user with given ID doesn't exist
            DatabaseError: If there's a database error
        """
        logger.info(f"Deleting user with ID: {user_id}")
        
        try:
            # Check if user exists
            db_user = await UserService.get_user_by_id(db, user_id)
            if not db_user:
                logger.warning(f"User with ID {user_id} not found")
                raise UserNotFoundError(f"User with ID {user_id} not found")
            
            # Delete user with SQLAlchemy 2.0 style
            stmt = delete(User).where(User.id == user_id)
            result = await db.execute(stmt)
            await db.commit()
            
            # Check if any rows were affected
            if result.rowcount == 0:
                logger.warning(f"No user was deleted with ID: {user_id}")
                raise UserNotFoundError(f"User with ID {user_id} not found")
            
            logger.info(f"User deleted successfully: {user_id}")
            return True
            
        except UserNotFoundError:
            await db.rollback()
            raise
        except SQLAlchemyError as e:
            await db.rollback()
            logger.error(f"Database error deleting user {user_id}: {e}")
            raise DatabaseError(f"Failed to delete user: {str(e)}")
        except Exception as e:
            await db.rollback()
            logger.error(f"Unexpected error deleting user {user_id}: {e}")
            raise DatabaseError(f"Unexpected error occurred while deleting user: {str(e)}")

    @staticmethod
    async def search_users_by_name(db: AsyncSession, name: str, limit: int = 100) -> List[User]:
        """
        Search users by name (case-insensitive partial match).
        
        Args:
            db: Database session
            name: Name to search for
            limit: Maximum number of results to return
            
        Returns:
            List of matching User objects
            
        Raises:
            DatabaseError: If there's a database error
        """
        logger.info(f"Searching users by name: {name}")
        
        try:
            # Validate input
            if not name or not name.strip():
                logger.warning("Empty search name provided")
                return []
            
            # Sanitize search term
            search_term = name.strip()
            
            # Build query with SQLAlchemy 2.0 style
            query = (
                select(User)
                .where(
                    and_(
                        User.name.ilike(f"%{search_term}%"),
                        User.is_active == True
                    )
                )
                .order_by(User.name)
                .limit(limit)
            )
            
            # Execute query
            result = await db.execute(query)
            users = list(result.scalars().all())
            
            logger.info(f"Found {len(users)} users matching name: {name}")
            return users
            
        except SQLAlchemyError as e:
            logger.error(f"Database error searching users by name '{name}': {e}")
            raise DatabaseError(f"Failed to search users: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error searching users by name '{name}': {e}")
            raise DatabaseError(f"Unexpected error occurred while searching users: {str(e)}")

    @staticmethod
    async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
        """
        Authenticate user with email and password.
        
        Args:
            db: Database session
            email: User's email
            password: User's password
            
        Returns:
            User object if authentication successful
            
        Raises:
            InvalidCredentialsError: If authentication fails
            DatabaseError: If there's a database error
        """
        logger.info(f"Authenticating user with email: {email}")
        
        try:
            # Validate input
            if not email or not email.strip():
                logger.warning("Empty email provided for authentication")
                raise InvalidCredentialsError("Invalid email or password")
            
            if not password:
                logger.warning("Empty password provided for authentication")
                raise InvalidCredentialsError("Invalid email or password")
            
            # Get user by email
            query = (
                select(User)
                .where(
                    and_(
                        func.lower(User.email) == email.lower().strip(),
                        User.is_active == True
                    )
                )
            )
            
            result = await db.execute(query)
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"Authentication failed: User not found for email {email}")
                raise InvalidCredentialsError("Invalid email or password")
            
            # Verify password
            if not verify_password(password, user.password):
                logger.warning(f"Authentication failed: Invalid password for email {email}")
                raise InvalidCredentialsError("Invalid email or password")
            
            logger.info(f"User authenticated successfully: {email}")
            return user
            
        except InvalidCredentialsError:
            raise
        except SQLAlchemyError as e:
            logger.error(f"Database error authenticating user {email}: {e}")
            raise DatabaseError(f"Failed to authenticate user: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error authenticating user {email}: {e}")
            raise DatabaseError(f"Unexpected error occurred during authentication: {str(e)}")

    @staticmethod
    async def get_user_count(db: AsyncSession, active_only: bool = True) -> int:
        """
        Get total count of users.
        
        Args:
            db: Database session
            active_only: If True, only count active users
            
        Returns:
            Total number of users
            
        Raises:
            DatabaseError: If there's a database error
        """
        logger.info(f"Getting user count with active_only={active_only}")
        
        try:
            # Build query
            query = select(func.count(User.id))
            
            if active_only:
                query = query.where(User.is_active == True)
            
            # Execute query
            result = await db.execute(query)
            count = result.scalar()
            
            logger.info(f"User count: {count}")
            return count or 0
            
        except SQLAlchemyError as e:
            logger.error(f"Database error getting user count: {e}")
            raise DatabaseError(f"Failed to get user count: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error getting user count: {e}")
            raise DatabaseError(f"Unexpected error occurred while getting user count: {str(e)}")

    @staticmethod
    async def deactivate_user(db: AsyncSession, user_id: int) -> User:
        """
        Deactivate a user (soft delete).
        
        Args:
            db: Database session
            user_id: ID of user to deactivate
            
        Returns:
            Updated User object
            
        Raises:
            UserNotFoundError: If user with given ID doesn't exist
            DatabaseError: If there's a database error
        """
        logger.info(f"Deactivating user with ID: {user_id}")
        
        try:
            return await UserService.update_user(db, user_id, {"is_active": False})
        except Exception as e:
            logger.error(f"Error deactivating user {user_id}: {e}")
            raise

    @staticmethod
    async def activate_user(db: AsyncSession, user_id: int) -> User:
        """
        Activate a user.
        
        Args:
            db: Database session
            user_id: ID of user to activate
            
        Returns:
            Updated User object
            
        Raises:
            UserNotFoundError: If user with given ID doesn't exist
            DatabaseError: If there's a database error
        """
        logger.info(f"Activating user with ID: {user_id}")
        
        try:
            return await UserService.update_user(db, user_id, {"is_active": True})
        except Exception as e:
            logger.error(f"Error activating user {user_id}: {e}")
            raise