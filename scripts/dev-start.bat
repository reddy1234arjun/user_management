@echo off
REM Development startup script for Windows

echo 🚀 Starting User Management API in Development Mode...

REM Check if .env file exists
if not exist .env (
    echo ⚠️  .env file not found. Please create it manually.
    echo You can copy from .env.example if available.
    pause
    exit /b 1
)

REM Start services
echo 📦 Starting Docker services...
docker-compose up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak > nul

REM Initialize database if needed
echo 🔧 Initializing database if needed...
docker-compose exec app python init_db_new.py

echo 🎉 Development environment is ready!
echo.
echo 📍 Access points:
echo    • API: http://localhost:8000
echo    • Docs: http://localhost:8000/docs
echo    • Health: http://localhost:8000/health
echo.
echo 🔧 Useful commands:
echo    • View logs: docker-compose logs -f app
echo    • Run tests: docker-compose exec app pytest tests/ -v
echo    • Access shell: docker-compose exec app bash
echo    • Stop services: docker-compose down

pause