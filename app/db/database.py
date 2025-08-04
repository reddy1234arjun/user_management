"""
Async PostgreSQL database connection and session management with advanced pooling.
"""
import logging
import contextlib
from typing import AsyncGenerator, AsyncContextManager, Callable, TypeVar, Any

from sqlalchemy.ext.asyncio import (
    create_async_engine, 
    AsyncSession, 
    async_sessionmaker,
    AsyncEngine
)
from sqlalchemy.pool import QueuePool
from sqlalchemy.orm import declarative_base

from app.core.config import settings

logger = logging.getLogger(__name__)

# Create declarative base for models
Base = declarative_base()

# PostgreSQL database engine configuration
def create_database_engine():
    """Create PostgreSQL database engine with optimized connection pooling."""
    db_url = settings.async_database_url
    
    # PostgreSQL configuration with optimized connection pooling
    return create_async_engine(
        db_url,
        echo=settings.app_debug,
        # Use QueuePool for PostgreSQL with optimized settings
        poolclass=QueuePool,
        # Pool size configuration - adjust based on your needs
        pool_size=10,  # Number of connections to maintain in the pool
        max_overflow=20,  # Additional connections that can be created on demand
        # Connection timeout (in seconds)
        pool_timeout=30,
        # Connection recycle time (in seconds) - prevents stale connections
        pool_recycle=3600,  # 1 hour
        # Test connections before using them
        pool_pre_ping=True,
        # PostgreSQL specific optimizations
        connect_args={
            "server_settings": {
                "application_name": "user_management_api",
                "jit": "off",  # Disable JIT for better performance on small queries
            },
            "command_timeout": 60,  # Query timeout in seconds
        },
    )

engine = create_database_engine()

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)

# Type variable for generic function return
T = TypeVar('T')


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get async database session.
    Ensures proper session cleanup.
    
    Usage:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


@contextlib.asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Context manager for database sessions.
    
    Usage:
        async with get_db_context() as session:
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database context error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


async def in_transaction(func: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """
    Execute a function within a transaction context.
    
    Usage:
        result = await in_transaction(create_user, user_data)
    """
    async with get_db_context() as session:
        async with session.begin():
            return await func(session, *args, **kwargs)


def get_engine() -> AsyncEngine:
    """Get the SQLAlchemy engine instance."""
    return engine


