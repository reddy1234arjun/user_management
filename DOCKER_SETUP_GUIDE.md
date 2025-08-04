# Complete Docker Setup Guide for User Management API

This guide provides step-by-step instructions for setting up Docker and running the User Management API.

## Prerequisites Installation

### 1. Install Docker Desktop (Windows)

1. **Download Docker Desktop:**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Download Docker Desktop for Windows

2. **Install Docker Desktop:**
   - Run the installer as Administrator
   - Follow the installation wizard
   - Enable WSL 2 integration if prompted
   - Restart your computer when prompted

3. **Verify Installation:**
   ```powershell
   docker --version
   docker-compose --version
   ```

### 2. Alternative: Install Docker using Chocolatey

If you have Chocolatey package manager:

```powershell
# Run as Administrator
choco install docker-desktop
```

### 3. Alternative: Install Docker using Winget

If you have Windows Package Manager:

```powershell
# Run as Administrator
winget install Docker.DockerDesktop
```

## Project Setup

### 1. Navigate to Project Directory

```powershell
cd "C:\Users\Administrator\Downloads\assignments\assignments\messy-migration"
```

### 2. Create Environment File

```powershell
# Copy the example environment file
copy .env.example .env

# Edit the .env file with your preferred text editor
notepad .env
```

**Important:** Update the following values in `.env`:
- `APP_SECRET_KEY`: Generate a strong, random secret key
- `APP_POSTGRES_PASSWORD`: Set a secure database password

### 3. Build and Start Services

#### Development Environment

```powershell
# Build and start services
docker-compose up -d

# Initialize database (first time only)
docker-compose exec app python init_db_new.py

# View logs
docker-compose logs -f app
```

#### Production Environment

```powershell
# Build and start production services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Initialize database (first time only)
docker-compose -f docker-compose.yml -f docker-compose.prod.yml exec app python init_db_new.py
```

## Quick Start Scripts

### Windows Users

Use the provided batch files for easier management:

```powershell
# Start development environment
.\scripts\dev-start.bat

# Deploy to production
.\scripts\prod-deploy.bat
```

### Linux/Mac Users

Use the shell scripts:

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Start development environment
./scripts/dev-start.sh

# Deploy to production
./scripts/prod-deploy.sh

# Backup database
./scripts/backup-db.sh

# Restore database
./scripts/restore-db.sh backup_file.sql.gz
```

## Verification Steps

### 1. Check Service Status

```powershell
docker-compose ps
```

Expected output:
```
Name                          Command               State           Ports
---------------------------------------------------------------------------------
user_management_app        python -m uvicorn app.mai ...   Up      0.0.0.0:8000->8000/tcp
user_management_postgres   docker-entrypoint.sh postgres   Up      0.0.0.0:5432->5432/tcp
```

### 2. Test API Endpoints

```powershell
# Health check
curl http://localhost:8000/health

# API documentation
# Open in browser: http://localhost:8000/docs
```

### 3. Check Logs

```powershell
# Application logs
docker-compose logs app

# Database logs
docker-compose logs postgres

# Follow logs in real-time
docker-compose logs -f app postgres
```

## Common Docker Commands

### Service Management

```powershell
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart services
docker-compose restart

# View service status
docker-compose ps

# View logs
docker-compose logs -f [service_name]
```

### Container Management

```powershell
# Execute commands in containers
docker-compose exec app bash
docker-compose exec postgres psql -U postgres -d user_management

# Run one-time commands
docker-compose run app python init_db_new.py
docker-compose run app pytest tests/ -v
```

### Image Management

```powershell
# Build images
docker-compose build

# Pull latest images
docker-compose pull

# Remove unused images
docker image prune -a
```

### Volume Management

```powershell
# List volumes
docker volume ls

# Remove volumes (WARNING: This deletes data)
docker-compose down -v

# Backup volume
docker run --rm -v user_management_postgres_data:/data -v ${PWD}:/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

## Troubleshooting

### Docker Desktop Issues

1. **Docker Desktop won't start:**
   - Restart Docker Desktop
   - Check Windows features: Hyper-V, WSL 2
   - Run as Administrator

2. **WSL 2 issues:**
   - Enable WSL 2 in Windows Features
   - Install WSL 2 kernel update
   - Set WSL 2 as default: `wsl --set-default-version 2`

### Application Issues

1. **Port already in use:**
   ```powershell
   # Find process using port 8000
   netstat -ano | findstr :8000
   
   # Kill process (replace PID)
   taskkill /PID <PID> /F
   ```

2. **Database connection issues:**
   ```powershell
   # Check PostgreSQL logs
   docker-compose logs postgres
   
   # Restart database
   docker-compose restart postgres
   ```

3. **Permission issues:**
   ```powershell
   # Run PowerShell as Administrator
   # Or check Docker Desktop settings for file sharing
   ```

### Performance Issues

1. **Slow startup:**
   - Increase Docker Desktop memory allocation
   - Close unnecessary applications
   - Use SSD storage

2. **High resource usage:**
   - Adjust resource limits in docker-compose.prod.yml
   - Monitor with: `docker stats`

## Security Considerations

### Development Environment

- Database port (5432) is exposed for debugging
- Debug mode is enabled
- Default passwords should be changed

### Production Environment

- Database port is not exposed externally
- Debug mode is disabled
- Strong passwords are required
- Resource limits are enforced

### Best Practices

1. **Environment Variables:**
   - Never commit `.env` files to version control
   - Use strong, unique passwords
   - Rotate secrets regularly

2. **Network Security:**
   - Use custom networks (already configured)
   - Limit exposed ports
   - Use reverse proxy (Nginx) in production

3. **Data Security:**
   - Regular database backups
   - Encrypted connections
   - Access logging

## Monitoring and Maintenance

### Health Checks

Built-in health checks monitor:
- Application responsiveness
- Database connectivity
- Service dependencies

### Logging

- Structured JSON logging
- Log rotation configured
- Centralized log collection ready

### Backups

```powershell
# Manual backup
docker-compose exec postgres pg_dump -U postgres user_management > backup.sql

# Automated backup (add to scheduled tasks)
.\scripts\backup-db.sh
```

### Updates

```powershell
# Update application
docker-compose build app
docker-compose up -d app

# Update base images
docker-compose pull
docker-compose up -d
```

## Next Steps

1. **Production Deployment:**
   - Set up reverse proxy (Nginx)
   - Configure SSL certificates
   - Set up monitoring (Prometheus/Grafana)

2. **CI/CD Integration:**
   - GitHub Actions
   - Docker registry
   - Automated deployments

3. **Scaling:**
   - Load balancing
   - Database replication
   - Caching layer (Redis)

## Support

If you encounter issues:

1. Check the logs: `docker-compose logs -f`
2. Verify service health: `docker-compose ps`
3. Review this guide for common solutions
4. Check Docker Desktop status and settings

For additional help, consult:
- Docker Documentation: https://docs.docker.com/
- FastAPI Documentation: https://fastapi.tiangolo.com/
- PostgreSQL Documentation: https://www.postgresql.org/docs/