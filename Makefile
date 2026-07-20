.PHONY: help setup dev build start stop test lint clean

help: ## Show this help message
	@echo "Autonomous Data Analytics Agent - Make Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Initial project setup
	@echo "🚀 Setting up project..."
	@bash setup.sh

dev: ## Start development environment
	@echo "🔧 Starting development environment..."
	@docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

build: ## Build all Docker images
	@echo "🔨 Building Docker images..."
	@docker-compose build --no-cache

start: ## Start production environment
	@echo "🚀 Starting production environment..."
	@docker-compose up -d

stop: ## Stop all services
	@echo "🛑 Stopping services..."
	@docker-compose down

restart: ## Restart all services
	@echo "🔄 Restarting services..."
	@docker-compose restart

logs: ## View logs
	@docker-compose logs -f

test-backend: ## Run backend tests
	@echo "🧪 Running backend tests..."
	@cd backend && pytest -v --cov=src --cov-report=html

test-frontend: ## Run frontend tests
	@echo "🧪 Running frontend tests..."
	@cd frontend && npm test

test: test-backend test-frontend ## Run all tests

lint-backend: ## Lint Python code
	@echo "🔍 Linting Python code..."
	@cd backend && black src/ && isort src/ && ruff check src/

lint-frontend: ## Lint TypeScript code
	@echo "🔍 Linting TypeScript code..."
	@cd frontend && npm run lint

lint: lint-backend lint-frontend ## Lint all code

format-backend: ## Format Python code
	@echo "✨ Formatting Python code..."
	@cd backend && black src/ && isort src/

format-frontend: ## Format TypeScript code
	@echo "✨ Formatting TypeScript code..."
	@cd frontend && npm run format

format: format-backend format-frontend ## Format all code

clean: ## Clean up Docker containers, volumes, and build artifacts
	@echo "🧹 Cleaning up..."
	@docker-compose down -v --remove-orphans
	@docker system prune -f
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name node_modules -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name .next -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name dist -exec rm -rf {} + 2>/dev/null || true

migrate: ## Run database migrations
	@echo "🗄️  Running migrations..."
	@cd backend && alembic upgrade head

migrate-create: ## Create new migration
	@echo "📝 Creating new migration..."
	@cd backend && alembic revision --autogenerate -m "$(name)"

shell-backend: ## Open backend container shell
	@docker-compose exec backend bash

shell-frontend: ## Open frontend container shell
	@docker-compose exec frontend sh

shell-db: ## Open database shell
	@docker-compose exec postgres psql -U postgres -d analytics_agent

backup-db: ## Backup database
	@echo "💾 Backing up database..."
	@docker-compose exec postgres pg_dump -U postgres analytics_agent > backup_$(shell date +%Y%m%d_%H%M%S).sql

restore-db: ## Restore database from backup (usage: make restore-db file=backup.sql)
	@echo "📥 Restoring database..."
	@docker-compose exec -T postgres psql -U postgres analytics_agent < $(file)
