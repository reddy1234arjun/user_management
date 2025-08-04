# PostgreSQL Setup Guide

This application has been updated to use PostgreSQL exclusively, removing all SQLite dependencies.

## Prerequisites

1. **PostgreSQL Server**: Install PostgreSQL 12+ on your system
2. **Python Dependencies**: Install the updated requirements

```bash
pip install -r requirements.txt
```

## Database Configuration

### Environment Variables

Update your `.env` file with PostgreSQL connection details:

```env
APP_SECRET_KEY=your-secret-key-change-in-production
APP_APP_DEBUG=true
APP_HOST=0.0.0.0
APP_PORT=8000

# PostgreSQL configuration (required)
APP_POSTGRES_USER=postgres
APP_POSTGRES_PASSWORD=password
APP_POSTGRES_SERVER=localhost
APP_POSTGRES_PORT=5432
APP_POSTGRES_DB=user_management
```

### Database Setup

1. **Create the main database**:
```sql
CREATE DATABASE user_management;
```

2. **Initialize the database with sample data**:
```bash
python init_db_new.py
```

## Testing Setup

### Create Test Database

1. **Create test database**:
```bash
python setup_test_db.py
```

2. **Run tests**:
```bash
pytest tests/ -v
```

3. **Clean up test database** (optional):
```bash
python setup_test_db.py drop
```

## Key Changes Made

### 1. Database Configuration (`app/core/config.py`)
- Removed SQLite fallback
- Made PostgreSQL settings required
- Simplified database URL generation

### 2. Database Connection (`app/db/database.py`)
- Removed SQLite-specific code
- Optimized PostgreSQL connection pooling
- Added PostgreSQL-specific connection parameters
- Enhanced pool configuration for production use

### 3. Application Lifecycle (`app/core/lifespan.py`)
- Removed SQLite version checking
- Simplified to PostgreSQL-only operations
- Updated table existence checks

### 4. Database Initialization (`init_db_new.py`)
- Converted to async operations
- Updated for PostgreSQL compatibility
- Improved error handling

### 5. Testing Configuration (`tests/conftest.py`)
- Updated to use PostgreSQL for testing
- Implemented async test fixtures
- Added proper test database isolation

### 6. Dependencies (`requirements.txt`)
- Removed `aiosqlite`
- Added `psycopg2-binary` for additional PostgreSQL support
- Kept `asyncpg` as the primary async driver

## Performance Optimizations

The PostgreSQL configuration includes several optimizations:

- **Connection Pooling**: QueuePool with 10 base connections, 20 overflow
- **Connection Recycling**: 1-hour connection lifetime
- **Pre-ping**: Validates connections before use
- **Application Name**: Identifies connections in PostgreSQL logs
- **JIT Disabled**: Better performance for small queries
- **Command Timeout**: 60-second query timeout

## Troubleshooting

### Connection Issues
1. Verify PostgreSQL is running
2. Check connection parameters in `.env`
3. Ensure databases exist
4. Verify user permissions

### Test Issues
1. Run `python setup_test_db.py` to create test database
2. Ensure test database is accessible
3. Check for conflicting connections

### Performance Issues
1. Monitor connection pool usage
2. Adjust pool settings in `database.py` if needed
3. Check PostgreSQL logs for slow queries