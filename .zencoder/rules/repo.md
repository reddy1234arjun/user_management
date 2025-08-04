---
description: Repository Information Overview
alwaysApply: true
---

# User Management API Information

## Summary
A refactored user management system transformed from a vulnerable Flask application to a secure, production-ready FastAPI application. The project implements a RESTful API for user management with features like authentication, CRUD operations, and search functionality.

## Structure
- **app/**: Main application package with modular architecture
  - **core/**: Configuration and security utilities
  - **db/**: Database connection and session management
  - **models/**: SQLAlchemy database models
  - **routers/**: API route handlers
  - **schemas/**: Pydantic validation models
  - **services/**: Business logic layer
  - **utils/**: Error handling utilities
- **tests/**: Pytest test suite
- **.env**: Environment configuration
- **init_db_new.py**: Database initialization script
- **app.py**: Legacy application (preserved for comparison)

## Language & Runtime
**Language**: Python
**Version**: 3.12.6
**Framework**: FastAPI 0.104.1
**ORM**: SQLAlchemy 2.0.23
**Package Manager**: pip

## Dependencies
**Main Dependencies**:
- fastapi==0.104.1
- uvicorn[standard]==0.24.0
- sqlalchemy==2.0.23
- pydantic==2.5.0
- pydantic-settings==2.1.0
- passlib[bcrypt]==1.7.4
- python-dotenv==1.0.0

**Development Dependencies**:
- pytest==7.4.3
- httpx==0.25.2
- email-validator==2.1.0

## Build & Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize the database with sample data
python init_db_new.py

# Start the application
python -m app.main
```

## Database
**Type**: SQLite (development)
**Configuration**: Configured via environment variables
**Connection**: SQLAlchemy ORM with connection pooling
**Models**: User model with proper schema definition

## Testing
**Framework**: pytest with httpx
**Test Location**: tests/ directory
**Configuration**: conftest.py with fixtures and database overrides
**Run Command**:
```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=app --cov-report=html
```

## Environment Configuration
**File**: .env
**Variables**:
- APP_DATABASE_URL: Database connection string
- APP_SECRET_KEY: Secret key for security features
- APP_APP_DEBUG: Debug mode toggle
- APP_HOST: Host address for the server
- APP_PORT: Port for the server

## API Endpoints
**Base URL**: http://localhost:5009
**Documentation**: Swagger UI at /docs, ReDoc at /redoc
**Key Endpoints**:
- GET /api/v1/users - Get all users
- GET /api/v1/user/{id} - Get user by ID
- POST /api/v1/users - Create new user
- PUT /api/v1/user/{id} - Update user
- DELETE /api/v1/user/{id} - Delete user
- GET /api/v1/search - Search users by name
- POST /api/v1/login - User authentication