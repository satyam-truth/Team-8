# Multi-Product Campaign Support - Makefile
# Usage: make <target>

.PHONY: help setup dev test lint build clean seed validate-env

# Default target
help:
	@echo "Multi-Product Campaign Support - Available Commands:"
	@echo ""
	@echo "Setup & Development:"
	@echo "  make setup         - Create venv, install deps, generate mock data"
	@echo "  make dev           - Run backend (8000) + frontend (3000) concurrently"
	@echo "  make run-backend   - Run FastAPI backend only"
	@echo "  make run-frontend  - Run Next.js frontend only"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test          - Run all tests (backend + frontend)"
	@echo "  make test-backend  - Run backend tests only"
	@echo "  make test-frontend - Run frontend tests only"
	@echo "  make lint          - Lint both backend and frontend"
	@echo "  make lint-backend  - Lint backend only"
	@echo "  make lint-frontend - Lint frontend only"
	@echo ""
	@echo "Build & Deploy:"
	@echo "  make build         - Production build (backend + frontend)"
	@echo "  make build-backend - Build backend Docker image"
	@echo "  make build-frontend - Build frontend Docker image"
	@echo "  make docker-up     - Start all services with docker-compose"
	@echo "  make docker-down   - Stop all docker services"
	@echo ""
	@echo "Data & Utilities:"
	@echo "  make seed          - Regenerate mock campaign data"
	@echo "  make validate-env  - Check all required environment variables"
	@echo "  make clean         - Remove build artifacts and cache"
	@echo ""
	@echo "Demo Scenarios:"
	@echo "  make demo-scenario1  # Campaign Not Serving"
	@echo "  make demo-scenario2  # Policy Violation"
	@echo "  make demo-scenario3  # Performance Decline"
	@echo "  make demo-scenario4  # Optimization Opportunity"
	@echo "  make demo-scenario5  # Cross-Campaign Impact"

# =============================================================================
# Setup & Development
# =============================================================================

setup: validate-env backend/setup frontend/setup data/seed
	@echo "✅ Setup complete!"

backend/setup:
	cd backend && python -m venv venv && . venv/bin/activate && pip install -r requirements.txt

frontend/setup:
	cd frontend && npm install

data/seed:
	cd data/seeds && python generate.py

# Run development servers
dev:
	@echo "Starting backend on :8000 and frontend on :3000..."
	@trap 'kill %1 %2' INT; \
	cd backend && . venv/bin/activate && python -m uvicorn main:app --reload --port 8000 & \
	cd frontend && npm run dev & \
	wait

run-backend:
	cd backend && . venv/bin/activate && python -m uvicorn main:app --reload --port 8000

run-frontend:
	cd frontend && npm run dev

# =============================================================================
# Testing
# =============================================================================

test: test-backend test-frontend

test-backend:
	cd backend && . venv/bin/activate && pytest tests/ -v --cov=backend --cov-report=term-missing

test-frontend:
	cd frontend && npm test -- --coverage --watchAll=false

test-integration:
	cd backend && . venv/bin/activate && pytest tests/integration/ -v

# =============================================================================
# Linting
# =============================================================================

lint: lint-backend lint-frontend

lint-backend:
	cd backend && . venv/bin/activate && ruff check . && black --check .

lint-frontend:
	cd frontend && npm run lint

format:
	cd backend && . venv/bin/activate && black . && ruff check --fix .
	cd frontend && npm run lint -- --fix

# =============================================================================
# Build
# =============================================================================

build: build-backend build-frontend

build-backend:
	cd backend && docker build -t campaign-support-backend:latest .

build-frontend:
	cd frontend && npm run build

# =============================================================================
# Docker
# =============================================================================

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-ps:
	docker-compose ps

# =============================================================================
# Data & Utilities
# =============================================================================

seed:
	cd data/seeds && python generate.py

validate-env:
	@echo "Checking environment variables..."
	@if [ ! -f backend/.env ]; then \
		echo "❌ backend/.env not found. Copy from .env.example"; \
		exit 1; \
	fi
	@if [ ! -f frontend/.env.local ]; then \
		echo "⚠️  frontend/.env.local not found (optional)"; \
	fi
	@echo "✅ Environment files present"

clean:
	rm -rf backend/__pycache__ backend/.pytest_cache backend/.coverage
	rm -rf frontend/.next frontend/node_modules/.cache
	rm -rf .pytest_cache .coverage
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✅ Cleaned build artifacts"

# =============================================================================
# Demo Scenarios (run with backend running)
# =============================================================================

demo-scenario1:
	@curl -s -X POST http://localhost:8000/api/v1/intake \
		-H "Content-Type: application/json" \
		-d @data/scenarios/campaign-not-serving.json | jq .

demo-scenario2:
	@curl -s -X POST http://localhost:8000/api/v1/intake \
		-H "Content-Type: application/json" \
		-d @data/scenarios/policy-violation.json | jq .

demo-scenario3:
	@curl -s -X POST http://localhost:8000/api/v1/intake \
		-H "Content-Type: application/json" \
		-d @data/scenarios/performance-decline.json | jq .

demo-scenario4:
	@curl -s -X POST http://localhost:8000/api/v1/intake \
		-H "Content-Type: application/json" \
		-d @data/scenarios/optimization-opportunity.json | jq .

demo-scenario5:
	@curl -s -X POST http://localhost:8000/api/v1/intake \
		-H "Content-Type: application/json" \
		-d @data/scenarios/cross-campaign-impact.json | jq .

# =============================================================================
# Quick full demo (requires backend running)
# =============================================================================

demo-full: demo-scenario3
	@echo ""
	@echo "=== Full Demo: Performance Decline (Tier 2) ==="
	@echo "1. Intake complete - signals gathered"
	@echo "2. Running diagnosis..."
	@sleep 2
	@curl -s -X POST http://localhost:8000/api/v1/diagnosis \
		-H "Content-Type: application/json" \
		-d @data/scenarios/performance-decline.json | jq .
	@echo ""
	@echo "3. Selecting tier..."
	@curl -s -X POST http://localhost:8000/api/v1/tier/select \
		-H "Content-Type: application/json" \
		-d '{"diagnosis": {}, "user_permissions": ["campaign.read", "campaign.write"], "user_role": "campaign_manager"}' | jq .
	@echo ""
	@echo "✅ Demo complete! Check frontend at http://localhost:3000"