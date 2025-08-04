# Makefile for User Management API Docker operations

.PHONY: help build up down logs shell test test-coverage clean backup restore

# Default target
help: ## Show this help message
	@echo "User Management API - Docker Operations"
	@echo "======================================"
	@echo ""
	@echo "Available commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""

# Development commands
build: ## Build the application image
	docker-compose build app

up: ## Start development environment
	docker-compose up -d

up-logs: ## Start development environment with logs
	docker-compose up

down: ## Stop all services
	docker-compose down

down-volumes: ## Stop all services and remove volumes
	docker-compose down -v

logs: ## Show application logs
	docker-compose logs -f app

logs-all: ## Show all service logs
	docker-compose logs -f

shell: ## Access application shell
	docker-compose exec app bash

db-shell: ## Access database shell
	docker-compose exec postgres psql -U postgres -d user_management

# Production commands
prod-build: ## Build production images
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml build

prod-up: ## Start production environment
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

prod-down: ## Stop production environment
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml down

prod-logs: ## Show production logs
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml logs -f

# Testing commands
test: ## Run tests
	docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test

test-coverage: ## Run tests with coverage
	docker-compose -f docker-compose.yml -f docker-compose.test.yml run --rm test-coverage

test-clean: ## Clean up test containers
	docker-compose -f docker-compose.yml -f docker-compose.test.yml down -v --remove-orphans

# Database commands
init-db: ## Initialize database with sample data
	docker-compose exec app python init_db_new.py

backup: ## Create database backup
	@mkdir -p backups
	docker-compose exec -T postgres pg_dump -U postgres --clean --if-exists user_management > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/ directory"

restore: ## Restore database from backup (usage: make restore BACKUP=backup_file.sql)
	@if [ -z "$(BACKUP)" ]; then echo "Usage: make restore BACKUP=backup_file.sql"; exit 1; fi
	docker-compose exec -T postgres psql -U postgres user_management < $(BACKUP)
	@echo "Database restored from $(BACKUP)"

# Maintenance commands
clean: ## Remove unused Docker resources
	docker system prune -f
	docker volume prune -f

clean-all: ## Remove all Docker resources (WARNING: destructive)
	docker-compose down -v --remove-orphans
	docker system prune -a -f
	docker volume prune -f

restart: ## Restart all services
	docker-compose restart

restart-app: ## Restart only the application
	docker-compose restart app

# Health and status commands
status: ## Show service status
	docker-compose ps

health: ## Check application health
	@curl -s http://localhost:8000/health | python -m json.tool || echo "Application not responding"

# Development utilities
format: ## Format code (if formatter is available in container)
	docker-compose exec app python -m black app/ tests/

lint: ## Lint code (if linter is available in container)
	docker-compose exec app python -m flake8 app/ tests/

# Quick setup commands
setup: build up init-db ## Complete setup: build, start, and initialize
	@echo "Setup complete! Access the API at http://localhost:8000"

setup-prod: prod-build prod-up init-db ## Complete production setup
	@echo "Production setup complete!"

# Monitoring commands
monitor: ## Monitor resource usage
	docker stats

top: ## Show running processes in containers
	docker-compose top