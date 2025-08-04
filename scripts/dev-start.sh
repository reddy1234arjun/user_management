#!/bin/bash
# Development startup script

set -e

echo "🚀 Starting User Management API in Development Mode..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env 2>/dev/null || echo "Please create .env file manually"
fi

# Start services
echo "📦 Starting Docker services..."
docker-compose up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if database needs initialization
echo "🗄️  Checking database status..."
if docker-compose exec -T app python -c "
from app.db.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT COUNT(*) FROM users'))
        count = result.scalar()
        print(f'Found {count} users in database')
except Exception as e:
    print('Database needs initialization')
    exit(1)
" 2>/dev/null; then
    echo "✅ Database already initialized"
else
    echo "🔧 Initializing database..."
    docker-compose exec app python init_db_new.py
fi

echo "🎉 Development environment is ready!"
echo ""
echo "📍 Access points:"
echo "   • API: http://localhost:8000"
echo "   • Docs: http://localhost:8000/docs"
echo "   • Health: http://localhost:8000/health"
echo ""
echo "🔧 Useful commands:"
echo "   • View logs: docker-compose logs -f app"
echo "   • Run tests: docker-compose exec app pytest tests/ -v"
echo "   • Access shell: docker-compose exec app bash"
echo "   • Stop services: docker-compose down"