# User Management API - Refactored

## Overview
This is a refactored version of a legacy user management API, transformed from a vulnerable Flask application to a secure, production-ready FastAPI application.

## 🚀 Key Improvements
- **Security**: Eliminated SQL injection vulnerabilities, implemented password hashing
- **Architecture**: Modular design with proper separation of concerns
- **Validation**: Comprehensive input/output validation with Pydantic
- **Error Handling**: Structured error responses with proper HTTP status codes
- **Testing**: Comprehensive test suite with pytest
- **Documentation**: Auto-generated API documentation with FastAPI

## 📁 Project Structure
```
project/
├── app/
│   ├── main.py              # FastAPI application
│   ├── routers/             # API route handlers
│   │   └── users.py
│   ├── models/              # SQLAlchemy database models
│   │   └── user.py
│   ├── schemas/             # Pydantic validation models
│   │   └── user.py
│   ├── services/            # Business logic layer
│   │   └── user_service.py
│   ├── db/                  # Database configuration
│   │   └── database.py
│   ├── core/                # Settings and security
│   │   ├── config.py
│   │   └── security.py
│   └── utils/               # Error handling utilities
│       └── exceptions.py
├── tests/                   # Pytest test suite
│   ├── conftest.py
│   └── test_users.py
├── requirements.txt         # Dependencies
├── CHANGES.md              # Detailed refactoring documentation
├── README.md               # This file
├── .env                    # Environment configuration
├── init_db_new.py          # Database initialization
└── app.py                  # Legacy application (preserved)
```

## 🛠️ Tech Stack
- **Framework**: FastAPI (async, high-performance)
- **ORM**: SQLAlchemy (secure database operations)
- **Validation**: Pydantic v2 (request/response validation)
- **Security**: passlib with bcrypt (password hashing)
- **Database**: SQLite (development)
- **Testing**: pytest with httpx
- **Environment**: python-dotenv

## 🚀 Getting Started

### Prerequisites
- Python 3.8+ installed
- pip package manager

### Installation & Setup
```bash
# Navigate to the project directory
cd messy-migration

# Install dependencies
pip install -r requirements.txt

# Initialize the database with sample data
python init_db_new.py

# Start the application
python -m app.main

# The API will be available at http://localhost:5009
```

### Alternative: Run legacy version
```bash
# To run the original Flask app (for comparison)
python app.py
```

## 📚 API Documentation

### Interactive Documentation
- **Swagger UI**: http://localhost:5009/docs
- **ReDoc**: http://localhost:5009/redoc

### Available Endpoints

| Method | Endpoint | Description | Status Codes |
|--------|----------|-------------|--------------|
| GET | `/` | Health check (legacy compatibility) | 200 |
| GET | `/api/v1/` | Health check | 200 |
| GET | `/api/v1/users` | Get all users | 200 |
| GET | `/api/v1/user/{id}` | Get user by ID | 200, 404 |
| POST | `/api/v1/users` | Create new user | 201, 409, 422 |
| PUT | `/api/v1/user/{id}` | Update user | 200, 404, 409, 422 |
| DELETE | `/api/v1/user/{id}` | Delete user | 200, 404 |
| GET | `/api/v1/search?name={name}` | Search users by name | 200, 422 |
| POST | `/api/v1/login` | User authentication | 200 |

### Sample Requests

#### Create User
```bash
curl -X POST "http://localhost:5009/api/v1/users" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

#### Login
```bash
curl -X POST "http://localhost:5009/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

#### Search Users
```bash
curl "http://localhost:5009/api/v1/search?name=John"
```

## 🧪 Testing

### Run Tests
```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_users.py -v
```

### Test Coverage
The test suite covers:
- ✅ User creation and validation
- ✅ Authentication and login
- ✅ User search functionality
- ✅ CRUD operations
- ✅ Error handling
- ✅ Security scenarios

## 🔒 Security Features

### Password Security
- Passwords hashed using bcrypt
- Minimum password length enforcement
- Passwords never returned in API responses

### Input Validation
- Email format validation
- Required field validation
- SQL injection prevention through ORM
- Request size limits

### Error Handling
- Structured error responses
- No sensitive information in error messages
- Proper HTTP status codes
- Comprehensive logging

## 🔧 Configuration

### Environment Variables (.env)
```env
DATABASE_URL=sqlite:///./users.db
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True
HOST=0.0.0.0
PORT=5009
```

### Sample Data
The database is initialized with sample users:
- **John Doe** (john@example.com) - password: password123
- **Jane Smith** (jane@example.com) - password: secret456
- **Bob Johnson** (bob@example.com) - password: qwerty789

## 📊 Performance & Monitoring

### Logging
- Structured logging with timestamps
- Security event logging (login attempts, user creation)
- Error tracking with stack traces
- Request/response logging

### Health Checks
- Basic health check endpoint
- Database connectivity verification

## 🚀 Deployment Considerations

### Production Checklist
- [ ] Change SECRET_KEY in production
- [ ] Use PostgreSQL/MySQL instead of SQLite
- [ ] Enable HTTPS
- [ ] Set up proper logging aggregation
- [ ] Configure rate limiting
- [ ] Set up monitoring and alerting

### Docker Support (Future Enhancement)
```dockerfile
# Dockerfile example for future implementation
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📖 Documentation

### Key Documents
- **CHANGES.md**: Detailed refactoring documentation
- **API Docs**: Auto-generated at `/docs` endpoint
- **Code Comments**: Comprehensive docstrings throughout

### Architecture Decisions
See `CHANGES.md` for detailed explanations of:
- Security improvements implemented
- Architecture choices and trade-offs
- Future enhancement recommendations

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Run the test suite
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use type hints where appropriate
- Write comprehensive docstrings
- Maintain test coverage

## 📝 License

This project is part of a coding challenge and is for educational purposes.

---

## Legacy vs Refactored Comparison

| Aspect | Legacy (Flask) | Refactored (FastAPI) |
|--------|----------------|----------------------|
| Security | ❌ SQL Injection vulnerable | ✅ ORM with parameterized queries |
| Passwords | ❌ Plain text storage | ✅ Bcrypt hashed |
| Validation | ❌ No input validation | ✅ Pydantic validation |
| Error Handling | ❌ String responses | ✅ Structured JSON responses |
| Testing | ❌ No tests | ✅ Comprehensive test suite |
| Documentation | ❌ Basic README | ✅ Auto-generated API docs |
| Architecture | ❌ Monolithic single file | ✅ Modular, layered architecture |
| HTTP Status | ❌ Incorrect/missing codes | ✅ Proper status codes |
| Logging | ❌ Print statements only | ✅ Structured logging |

For detailed technical changes, see `CHANGES.md`.