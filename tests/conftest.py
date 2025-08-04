"""
Pytest configuration and fixtures for PostgreSQL testing.
"""
import pytest
import pytest_asyncio
import asyncio
from typing import AsyncGenerator
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool

from fastapi import FastAPI
from app.db.database import get_db, Base
from app.core.security import hash_password
from app.core.config import settings
from app.routers import users

# Create test database - using PostgreSQL for testing
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:mdsai0005@localhost:5432/user_management_test"

# Create test engine with NullPool for testing
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,  # Disable echo for tests
    poolclass=NullPool,  # Use NullPool for testing to avoid connection issues
)

TestingSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Create test app without lifespan
def create_test_app():
    """Create a test FastAPI app without lifespan context."""
    from app.utils.exceptions import (
        UserNotFoundError, UserAlreadyExistsError, InvalidCredentialsError,
        DatabaseError, ValidationError,
        user_not_found_handler, user_already_exists_handler, 
        invalid_credentials_handler, database_error_handler,
        validation_error_handler
    )
    
    app = FastAPI(title="Test User Management API")
    app.include_router(users.router)
    
    # Add exception handlers
    app.add_exception_handler(UserNotFoundError, user_not_found_handler)
    app.add_exception_handler(UserAlreadyExistsError, user_already_exists_handler)
    app.add_exception_handler(InvalidCredentialsError, invalid_credentials_handler)
    app.add_exception_handler(DatabaseError, database_error_handler)
    app.add_exception_handler(ValidationError, validation_error_handler)
    
    # Add legacy health check endpoint
    @app.get("/")
    async def legacy_health_check():
        """Legacy health check endpoint for backward compatibility."""
        return {"message": "User Management System"}
    
    return app


async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    """Override database dependency for testing."""
    async with TestingSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@pytest.fixture(scope="function")
async def db_session():
    """Create a fresh database session for each test."""
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestingSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
    
    # Drop tables after test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)





@pytest_asyncio.fixture(scope="function")
async def client():
    """Create a test client with database override."""
    # Set up test database tables
    print("Setting up test database tables...")
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Test database tables created")
    
    # Create test app
    test_app = create_test_app()
    
    # Override the database dependency
    test_app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(test_app) as test_client:
        yield test_client
    
    # Clean up test database tables
    print("Cleaning up test database tables...")
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    print("Test database tables dropped")


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "TestPassword123!"
    }


@pytest_asyncio.fixture
async def sample_users():
    """Create sample users in the test database."""
    from app.models.user import User
    
    # Set up test database tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestingSessionLocal() as session:
        users = [
            User(
                name="John Doe",
                email="john@test.com",
                password=hash_password("Password123!")
            ),
            User(
                name="Jane Smith",
                email="jane@test.com",
                password=hash_password("Secret456!")
            )
        ]
        
        for user in users:
            session.add(user)
        await session.commit()
        
        # Refresh to get IDs
        for user in users:
            await session.refresh(user)
        
        yield users
    
    # Clean up test database tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)