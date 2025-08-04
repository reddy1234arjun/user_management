"""
Validation script to check PostgreSQL setup and configuration.
"""
import asyncio
import logging
from sqlalchemy.sql import text

from app.core.config import settings
from app.db.database import engine, get_db_context
from app.core.lifespan import create_tables

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def validate_configuration():
    """Validate the PostgreSQL configuration."""
    logger.info("=== PostgreSQL Configuration Validation ===")
    
    # Check configuration
    logger.info(f"Database URL: {settings.async_database_url}")
    logger.info(f"Host: {settings.host}:{settings.port}")
    logger.info(f"Debug mode: {settings.app_debug}")
    
    # Validate URL format
    if not settings.async_database_url.startswith("postgresql+asyncpg://"):
        logger.error("❌ Database URL should start with 'postgresql+asyncpg://'")
        return False
    
    logger.info("✅ Configuration looks correct")
    return True


async def validate_connection():
    """Test database connection."""
    logger.info("=== Database Connection Test ===")
    
    try:
        async with engine.connect() as conn:
            # Test basic connection
            result = await conn.execute(text("SELECT 1 as test"))
            test_value = result.scalar()
            
            if test_value == 1:
                logger.info("✅ Basic connection test passed")
            else:
                logger.error("❌ Basic connection test failed")
                return False
            
            # Get PostgreSQL version
            result = await conn.execute(text("SELECT version()"))
            version = result.scalar()
            logger.info(f"✅ PostgreSQL version: {version.split(',')[0]}")
            
            return True
            
    except Exception as e:
        logger.error(f"❌ Connection test failed: {e}")
        return False


async def validate_tables():
    """Test table creation and operations."""
    logger.info("=== Table Operations Test ===")
    
    try:
        # Create tables
        await create_tables()
        logger.info("✅ Tables created successfully")
        
        # Test session operations
        async with get_db_context() as session:
            # Test a simple query
            result = await session.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"))
            tables = [row[0] for row in result.fetchall()]
            
            if 'users' in tables:
                logger.info("✅ Users table exists")
            else:
                logger.error("❌ Users table not found")
                return False
            
            logger.info(f"✅ Found tables: {', '.join(tables)}")
            return True
            
    except Exception as e:
        logger.error(f"❌ Table operations test failed: {e}")
        return False


async def validate_imports():
    """Test all critical imports."""
    logger.info("=== Import Validation ===")
    
    try:
        # Test core imports
        from app.core.config import settings
        from app.db.database import engine, Base, get_db
        from app.core.lifespan import create_tables
        from app.models.user import User
        from app.core.security import hash_password
        logger.info("✅ Core imports successful")
        
        # Test router imports
        from app.routers.users import router
        logger.info("✅ Router imports successful")
        
        # Test main app import
        from app.main import app
        logger.info("✅ Main app import successful")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Import test failed: {e}")
        return False


async def main():
    """Run all validation tests."""
    logger.info("Starting PostgreSQL setup validation...")
    
    tests = [
        ("Configuration", validate_configuration()),
        ("Imports", validate_imports()),
        ("Connection", validate_connection()),
        ("Tables", validate_tables()),
    ]
    
    results = []
    for test_name, test_coro in tests:
        try:
            result = await test_coro
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n=== Validation Summary ===")
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        logger.info("🎉 All validations passed! PostgreSQL setup is ready.")
    else:
        logger.error("⚠️  Some validations failed. Please check the errors above.")
    
    # Cleanup
    try:
        await engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error closing connections: {e}")


if __name__ == "__main__":
    asyncio.run(main())