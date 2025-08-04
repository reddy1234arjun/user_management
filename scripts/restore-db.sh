#!/bin/bash
# Database restore script

set -e

# Check if backup file is provided
if [ $# -eq 0 ]; then
    echo "❌ Please provide backup file path"
    echo "Usage: $0 <backup_file.sql.gz>"
    echo ""
    echo "Available backups:"
    ls -lh ./backups/user_management_backup_*.sql.gz 2>/dev/null || echo "No backups found"
    exit 1
fi

BACKUP_FILE="$1"

# Check if backup file exists
if [ ! -f "$BACKUP_FILE" ]; then
    echo "❌ Backup file not found: $BACKUP_FILE"
    exit 1
fi

echo "🗄️  Restoring database from: $BACKUP_FILE"

# Check if services are running
if ! docker-compose ps | grep -q "postgres.*Up"; then
    echo "❌ PostgreSQL service is not running. Please start services first."
    exit 1
fi

# Confirm restoration
read -p "⚠️  This will replace the current database. Are you sure? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Restoration cancelled"
    exit 1
fi

# Decompress if needed
if [[ "$BACKUP_FILE" == *.gz ]]; then
    echo "🗜️  Decompressing backup..."
    TEMP_FILE="/tmp/restore_$(basename "$BACKUP_FILE" .gz)"
    gunzip -c "$BACKUP_FILE" > "$TEMP_FILE"
    RESTORE_FILE="$TEMP_FILE"
else
    RESTORE_FILE="$BACKUP_FILE"
fi

# Stop application to prevent connections
echo "⏸️  Stopping application..."
docker-compose stop app

# Restore database
echo "🔄 Restoring database..."
docker-compose exec -T postgres psql -U postgres user_management < "$RESTORE_FILE"

# Clean up temporary file
if [[ "$BACKUP_FILE" == *.gz ]]; then
    rm -f "$TEMP_FILE"
fi

# Start application
echo "▶️  Starting application..."
docker-compose start app

# Wait for application to be ready
echo "⏳ Waiting for application to be ready..."
sleep 10

echo "✅ Database restored successfully!"
echo "🔍 Verifying restoration..."

# Verify restoration
if docker-compose exec -T app python -c "
from app.db.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        result = conn.execute(text('SELECT COUNT(*) FROM users'))
        count = result.scalar()
        print(f'✅ Found {count} users in restored database')
except Exception as e:
    print(f'❌ Error verifying restoration: {e}')
    exit(1)
"; then
    echo "🎉 Database restoration completed successfully!"
else
    echo "❌ Database restoration may have failed. Please check the logs."
    exit 1
fi