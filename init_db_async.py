"""
Async database initialization script using SQLAlchemy 2.0 style.
"""
import asyncio
import logging
from datetime import datetime

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.database import Base, engine, get_db_context
from app.models.user import User
from app.core.security import hash_password

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Sample users to create with strong passwords
SAMPLE_USERS = [
    {
        "name": "John Doe", 
        "email": "john@example.com", 
        "password": "Password123!",
        "is_active": 1
    },
    {
        "name": "Jane Smith", 
        "email": "jane@example.com", 
        "password": "Secret456@",
        "is_active": 1
    },
    {
        "name": "Bob Johnson", 
        "email": "bob@example.com", 
        "password": "Qwerty789#",
        "is_active": 1
    },
    {
        "name": "Alice Williams", 
        "email": "alice@example.com", 
        "password": "Testing123$",
        "is_active": 0
    }
]


async def reset_database():
    """Drop and recreate all tables."""
    logger.info("Dropping all tables...")
    
    async with engine.begin() as conn:
        # Drop all tables
        await conn.run_sync(Base.metadata.drop_all)
        logger.info("All tables dropped")
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created")


async def add_sample_users():
    """Add sample users to the database."""
    logger.info("Adding sample users...")
    
    async with get_db_context() as session:
        try:
            # Begin transaction
            async with session.begin():
                # Add sample users
                for user_data in SAMPLE_USERS:
                    # Check if user already exists
                    result = await session.execute(
                        select(User).where(User.email == user_data["email"])
                    )
                    existing_user = result.scalar_one_or_none()
                    
                    if existing_user:
                        logger.info(f"User {user_data['email']} already exists, skipping")
                        continue
                    
                    # Create new user
                    hashed_password = hash_password(user_data["password"])
                    new_user = User(
                        name=user_data["name"],
                        email=user_data["email"],
                        password=hashed_password,
                        is_active=user_data["is_active"],
                        created_at=datetime.now(),
                        updated_at=datetime.now()
                    )
                    session.add(new_user)
                    logger.info(f"Added user: {user_data['name']} ({user_data['email']})")
            
            logger.info("Sample users added to database")
        except Exception as e:
            logger.error(f"Error adding sample users: {e}")
            raise


async def verify_database():
    """Verify database setup by counting users."""
    logger.info("Verifying database setup...")
    
    async with get_db_context() as session:
        try:
            # Count users
            result = await session.execute(select(User))
            users = result.scalars().all()
            
            logger.info(f"Database contains {len(users)} users:")
            for user in users:
                logger.info(f"  - {user.name} ({user.email}), active: {bool(user.is_active)}")
            
            return len(users)
        except Exception as e:
            logger.error(f"Error verifying database: {e}")
            raise


async def init_db():
    """Initialize the database with tables and sample data."""
    logger.info(f"Initializing database at {settings.async_database_url}...")
    
    try:
        # Reset database (drop and recreate tables)
        await reset_database()
        
        # Add sample users
        await add_sample_users()
        
        # Verify database setup
        user_count = await verify_database()
        
        logger.info(f"Database initialization complete with {user_count} users")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    finally:
        # Dispose engine
        await engine.dispose()
        logger.info("Database connections closed")


if __name__ == "__main__":
    logger.info("Starting database initialization...")
    asyncio.run(init_db())
    logger.info("Database initialization script completed")