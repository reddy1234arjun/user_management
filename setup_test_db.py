"""
Setup script to create PostgreSQL test database.
Run this before running tests.
"""
import asyncio
import logging
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.sql import text

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Connection to PostgreSQL server (not specific database)
POSTGRES_SERVER_URL = "postgresql+asyncpg://postgres:Nagarjuna@localhost:5432/postgres"
TEST_DB_NAME = "user_management_test"


async def create_test_database():
    """Create the test database if it doesn't exist."""
    logger.info("Setting up test database...")
    
    # Connect to PostgreSQL server
    engine = create_async_engine(POSTGRES_SERVER_URL, isolation_level="AUTOCOMMIT")
    
    try:
        async with engine.connect() as conn:
            # Check if test database exists
            result = await conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
                {"db_name": TEST_DB_NAME}
            )
            
            if result.scalar() is None:
                # Create test database
                await conn.execute(text(f"CREATE DATABASE {TEST_DB_NAME}"))
                logger.info(f"Created test database: {TEST_DB_NAME}")
            else:
                logger.info(f"Test database {TEST_DB_NAME} already exists")
                
    except Exception as e:
        logger.error(f"Error setting up test database: {e}")
        raise
    finally:
        await engine.dispose()


async def drop_test_database():
    """Drop the test database."""
    logger.info("Dropping test database...")
    
    # Connect to PostgreSQL server
    engine = create_async_engine(POSTGRES_SERVER_URL, isolation_level="AUTOCOMMIT")
    
    try:
        async with engine.connect() as conn:
            # Terminate connections to the test database
            await conn.execute(
                text("""
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = :db_name AND pid <> pg_backend_pid()
                """),
                {"db_name": TEST_DB_NAME}
            )
            
            # Drop test database
            await conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB_NAME}"))
            logger.info(f"Dropped test database: {TEST_DB_NAME}")
            
    except Exception as e:
        logger.error(f"Error dropping test database: {e}")
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "drop":
        asyncio.run(drop_test_database())
    else:
        asyncio.run(create_test_database())