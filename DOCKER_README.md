# Docker Setup for User Management API

This document provides comprehensive instructions for running the User Management API using Docker and Docker Compose.

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 2GB of available RAM
- At least 1GB of available disk space

## Quick Start

### Development Environment

1. **Clone and navigate to the project directory:**
   ```bash
   cd /path/to/messy-migration
   ```

2. **Start the development environment:**
   ```bash
   docker-compose up -d
   ```

3. **Initialize the database (first time only):**
   ```bash
   docker-compose exec app python init_db_new.py
   ```

4. **Access the application:**
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

### Production Environment

1. **Start the production environment:**
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

2. **Initialize the database (first time only):**
   ```bash
   docker-compose exec app python init_db_new.py
   ```

## Docker Compose Files

### `docker-compose.yml` (Base Configuration)
- Defines the core services (app, postgres)
- Sets up networking and volumes
- Configures health checks

### `docker-compose.override.yml` (Development)
- Automatically loaded in development
- Enables hot reloading
- Mounts source code as volumes
- Exposes additional ports for debugging

### `docker-compose.prod.yml` (Production)
- Production-optimized settings
- Disables debug mode
- Adds resource limits
- Configures logging
- Removes development volume mounts

## Services

### Application Service (`app`)
- **Image**: Built from local Dockerfile
- **Port**: 8000
- **Health Check**: GET /health endpoint
- **Dependencies**: PostgreSQL database

### PostgreSQL Service (`postgres`)
- **Image**: postgres:15-alpine
- **Port**: 5432 (exposed in development only)
- **Volume**: Persistent data storage
- **Health Check**: pg_isready command

## Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Application Settings
APP_SECRET_KEY=your-super-secret-key-change-in-production
APP_APP_DEBUG=false
APP_HOST=0.0.0.0
APP_PORT=8000

# Database Settings
APP_POSTGRES_USER=postgres
APP_POSTGRES_PASSWORD=your-secure-password
APP_POSTGRES_SERVER=postgres
APP_POSTGRES_PORT=5432
APP_POSTGRES_DB=user_management
```

## Common Commands

### Development Commands

```bash
# Start services in development mode
docker-compose up -d

# View logs
docker-compose logs -f app
docker-compose logs -f postgres

# Execute commands in containers
docker-compose exec app bash
docker-compose exec postgres psql -U postgres -d user_management

# Run tests
docker-compose exec app pytest tests/ -v

# Stop services
docker-compose down

# Stop services and remove volumes
docker-compose down -v
```

### Production Commands

```bash
# Start production services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Scale the application (multiple instances)
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --scale app=3

# View production logs
docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f

# Stop production services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml down
```

### Maintenance Commands

```bash
# Rebuild the application image
docker-compose build app

# Pull latest base images
docker-compose pull

# Remove unused Docker resources
docker system prune -a

# Backup database
docker-compose exec postgres pg_dump -U postgres user_management > backup.sql

# Restore database
docker-compose exec -T postgres psql -U postgres user_management < backup.sql
```

## Dockerfile Stages

### Build Stage
- Uses Python 3.12 slim image
- Installs build dependencies
- Creates virtual environment
- Installs Python packages

### Runtime Stage
- Uses Python 3.12 slim image
- Installs only runtime dependencies
- Creates non-root user for security
- Copies virtual environment from build stage
- Sets up health checks

## Networking

- **Network Name**: `user_management_network`
- **Driver**: bridge
- **Services Communication**: Services communicate using service names as hostnames

## Volumes

- **postgres_data**: Persistent PostgreSQL data storage
- **Source Code Mounting**: Development only, for hot reloading

## Health Checks

### Application Health Check
- **Endpoint**: GET /health
- **Interval**: 30 seconds
- **Timeout**: 10 seconds
- **Retries**: 3

### PostgreSQL Health Check
- **Command**: pg_isready
- **Interval**: 10 seconds
- **Timeout**: 5 seconds
- **Retries**: 5

## Security Considerations

### Development
- Database port exposed for debugging
- Debug mode enabled
- Source code mounted as volumes

### Production
- Database port not exposed
- Debug mode disabled
- No source code mounting
- Resource limits applied
- Non-root user in containers

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Check what's using the port
   netstat -tulpn | grep :8000
   # Change port in .env file or stop conflicting service
   ```

2. **Database Connection Issues**
   ```bash
   # Check if PostgreSQL is healthy
   docker-compose ps
   docker-compose logs postgres
   ```

3. **Application Won't Start**
   ```bash
   # Check application logs
   docker-compose logs app
   # Rebuild the image
   docker-compose build app
   ```

4. **Permission Issues**
   ```bash
   # Fix file permissions
   sudo chown -R $USER:$USER .
   ```

### Debugging

1. **Access Application Container**
   ```bash
   docker-compose exec app bash
   ```

2. **Access Database**
   ```bash
   docker-compose exec postgres psql -U postgres -d user_management
   ```

3. **View Real-time Logs**
   ```bash
   docker-compose logs -f app postgres
   ```

## Performance Tuning

### Production Optimizations

1. **Resource Limits**: Set appropriate CPU and memory limits
2. **Worker Processes**: Use multiple Uvicorn workers
3. **Database Tuning**: Adjust PostgreSQL settings
4. **Caching**: Add Redis for caching (commented in docker-compose.yml)

### Monitoring

1. **Health Checks**: Built-in health checks for all services
2. **Logging**: Structured logging with rotation
3. **Metrics**: Can be extended with Prometheus/Grafana

## Backup and Recovery

### Database Backup
```bash
# Create backup
docker-compose exec postgres pg_dump -U postgres user_management > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore from backup
docker-compose exec -T postgres psql -U postgres user_management < backup_file.sql
```

### Volume Backup
```bash
# Backup volume
docker run --rm -v user_management_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .

# Restore volume
docker run --rm -v user_management_postgres_data:/data -v $(pwd):/backup alpine tar xzf /backup/postgres_backup.tar.gz -C /data
```

## Next Steps

1. **Add Redis**: Uncomment Redis service for caching
2. **Add Nginx**: Add reverse proxy for production
3. **Add Monitoring**: Integrate Prometheus and Grafana
4. **Add CI/CD**: Set up automated deployments
5. **Add SSL**: Configure HTTPS certificates