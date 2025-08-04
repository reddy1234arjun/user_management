@echo off
REM Production deployment script for Windows

echo 🚀 Deploying User Management API to Production...

REM Check if .env file exists
if not exist .env (
    echo ❌ .env file not found. Please create it before deploying to production.
    pause
    exit /b 1
)

REM Check if secret key is still default
findstr /C:"your-secret-key-change-in-production" .env > nul
if %errorlevel% == 0 (
    echo ❌ Please change the default secret key in .env file
    pause
    exit /b 1
)

REM Build the latest image
echo 🔨 Building production image...
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build app

REM Pull latest base images
echo 📥 Pulling latest base images...
docker-compose -f docker-compose.yml -f docker-compose.prod.yml pull postgres

REM Start services
echo 📦 Starting production services...
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

REM Wait for services to be healthy
echo ⏳ Waiting for services to be ready...
timeout /t 30 /nobreak > nul

REM Initialize database if needed
echo 🔧 Initializing database if needed...
docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec app python init_db_new.py

echo 🎉 Production deployment completed successfully!
echo.
echo 📍 Service status:
docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps
echo.
echo 🔧 Management commands:
echo    • View logs: docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f
echo    • Scale app: docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --scale app=3
echo    • Stop services: docker-compose -f docker-compose.yml -f docker-compose.prod.yml down

pause