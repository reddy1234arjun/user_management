#!/bin/bash
# Production deployment script

set -e

echo "🚀 Deploying User Management API to Production..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create it before deploying to production."
    exit 1
fi

# Validate required environment variables
echo "🔍 Validating environment configuration..."
required_vars=("APP_SECRET_KEY" "APP_POSTGRES_PASSWORD")
for var in "${required_vars[@]}"; do
    if ! grep -q "^${var}=" .env; then
        echo "❌ Required environment variable ${var} not found in .env"
        exit 1
    fi
done

# Check if secret key is still default
if grep -q "your-secret-key-change-in-production" .env; then
    echo "❌ Please change the default secret key in .env file"
    exit 1
fi

# Build the latest image
echo "🔨 Building production image..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build app

# Pull latest base images
echo "📥 Pulling latest base images..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml pull postgres

# Start services
echo "📦 Starting production services..."
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 30

# Check service health
echo "🏥 Checking service health..."
if docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps | grep -q "unhealthy"; then
    echo "❌ Some services are unhealthy. Check logs:"
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs
    exit 1
fi

# Initialize database if needed
echo "🗄️  Checking database status..."
if docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec -T app python -c "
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
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec app python init_db_new.py
fi

echo "🎉 Production deployment completed successfully!"
echo ""
echo "📍 Service status:"
docker-compose -f docker-compose.yml -f docker-compose.prod.yml ps
echo ""
echo "🔧 Management commands:"
echo "   • View logs: docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f"
echo "   • Scale app: docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --scale app=3"
echo "   • Stop services: docker-compose -f docker-compose.yml -f docker-compose.prod.yml down"