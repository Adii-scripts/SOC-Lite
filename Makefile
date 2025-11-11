.PHONY: help build up down logs clean install test demo

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Show logs from all services
	docker-compose logs -f

clean: ## Clean up Docker resources
	docker-compose down -v
	docker system prune -f

install: ## Install dependencies for local development
	cd backend && pip install -r requirements.txt
	cd frontend && npm install
	cd agent && pip install -r requirements.txt
	cd demo && pip install -r requirements.txt

test: ## Run tests (placeholder)
	@echo "Running tests..."
	@echo "Tests not implemented yet"

demo: ## Run demo event simulator
	cd demo && python simulate_events.py --scenario mixed

demo-continuous: ## Run continuous demo
	cd demo && python simulate_events.py --continuous

dev-backend: ## Run backend in development mode
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## Run frontend in development mode
	cd frontend && npm run dev

dev-agent: ## Run agent in development mode
	cd agent && python main.py

setup-db: ## Setup database (requires PostgreSQL running)
	createdb soc_lite || true
	cd backend && python -c "from database import engine; from models import Base; import asyncio; asyncio.run(Base.metadata.create_all(engine))"

health: ## Check service health
	@echo "Checking service health..."
	@curl -s http://localhost:8000/health || echo "Backend not responding"
	@curl -s http://localhost:3000 || echo "Frontend not responding"

status: ## Show service status
	docker-compose ps