"""
Application lifespan events for startup and shutdown.
"""
import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy.sql import text

from app.core.config import settings
from app.db.database import engine, Base, get_engine
from app.models.user import User

logger = logging.getLogger(__name__)


async def create_tables():
    """Create all database tables asynchronously using SQLAlchemy 2.0 style."""
    logger.info("Creating database tables...")
    
    async with engine.begin() as conn:
        # Create all tables defined in Base.metadata
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("Database tables created/verified")


async def check_database_connection():
    """Check PostgreSQL database connection and log database info."""
    logger.info("Checking PostgreSQL database connection...")
    
    try:
        async with engine.connect() as conn:
            # PostgreSQL version check
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            logger.info(f"Connected to PostgreSQL database, version: {version}")
            
            # Check if users table exists in PostgreSQL
            result = await conn.execute(
                text("SELECT table_name FROM information_schema.tables WHERE table_name = 'users'")
            )
            
            table_exists = result.scalar() is not None
            logger.info(f"Users table exists: {table_exists}")
            
            return True
    except Exception as e:
        logger.error(f"PostgreSQL database connection failed: {e}")
        return False


async def close_database_connections():
    """Close all database connections."""
    logger.info("Closing database connections...")
    
    try:
        # Dispose the engine to close all connections
        await engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error closing database connections: {e}")


@asynccontextmanager
async def lifespan_context(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info(f"Starting up User Management API on port {settings.port}")
    logger.info(f"Database URL: {settings.async_database_url}")
    
    # Check database connection
    db_connected = await check_database_connection()
    
    if db_connected:
        # Create tables
        await create_tables()
    else:
        logger.error("Failed to connect to database. Application may not function correctly.")
    
    # Log application startup
    logger.info(f"Application startup complete. Running in {'debug' if settings.app_debug else 'production'} mode")
    
    yield
    
    # Shutdown
    logger.info("Shutting down User Management API")
    
    # Close database connections
    await close_database_connections()
    
    logger.info("Application shutdown complete")