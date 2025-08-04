#!/bin/bash
# Database backup script

set -e

# Configuration
BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="user_management_backup_${TIMESTAMP}.sql"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

echo "🗄️  Creating database backup..."

# Check if services are running
if ! docker-compose ps | grep -q "postgres.*Up"; then
    echo "❌ PostgreSQL service is not running. Please start services first."
    exit 1
fi

# Create backup
docker-compose exec -T postgres pg_dump -U postgres --clean --if-exists user_management > "$BACKUP_DIR/$BACKUP_FILE"

# Compress backup
echo "🗜️  Compressing backup..."
gzip "$BACKUP_DIR/$BACKUP_FILE"

echo "✅ Backup created successfully: $BACKUP_DIR/${BACKUP_FILE}.gz"

# Clean up old backups (keep last 7 days)
echo "🧹 Cleaning up old backups..."
find "$BACKUP_DIR" -name "user_management_backup_*.sql.gz" -mtime +7 -delete

echo "📊 Current backups:"
ls -lh "$BACKUP_DIR"/user_management_backup_*.sql.gz 2>/dev/null || echo "No backups found"