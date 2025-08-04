"""
Initialize PostgreSQL database with sample data for the refactored application.
"""
import asyncio
import logging
from sqlalchemy import select

from app.db.database import get_db_context
from app.core.lifespan import create_tables
from app.models.user import User
from app.core.security import hash_password

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_database():
    """Initialize PostgreSQL database with sample data."""
    logger.info("Creating database tables...")
    await create_tables()
    
    # Create async session
    async with get_db_context() as db:
        # Check if users already exist
        result = await db.execute(select(User))
        existing_users = len(result.scalars().all())
        
        if existing_users > 0:
            logger.info(f"Database already has {existing_users} users. Skipping initialization.")
            return
        
        # Create sample users with hashed passwords
        sample_users = [
            User(
                name="John Doe",
                email="john@example.com",
                password=hash_password("password123")
            ),
            User(
                name="Jane Smith",
                email="jane@example.com",
                password=hash_password("secret456")
            ),
            User(
                name="Bob Johnson",
                email="bob@example.com",
                password=hash_password("qwerty789")
            )
        ]
        
        # Add users to database
        for user in sample_users:
            db.add(user)
        
        await db.commit()
        logger.info(f"Database initialized with {len(sample_users)} sample users")
        
        # Log sample user info (without passwords)
        for user in sample_users:
            logger.info(f"Created user: {user.name} ({user.email})")


if __name__ == "__main__":
    asyncio.run(init_database())