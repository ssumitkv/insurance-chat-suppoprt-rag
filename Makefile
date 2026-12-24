.PHONY: setup db-up migrate seed backend worker frontend dev test test-backend test-frontend lint format docker-up docker-down sample-pdf

setup:
	cp -n backend/.env.example backend/.env || true
	cp -n frontend/.env.example frontend/.env.local || true
	cd backend && python3.12 -m venv .venv && .venv/bin/pip install --upgrade pip && .venv/bin/pip install -r requirements.txt
	cd frontend && npm install

db-up:
	docker compose up -d postgres

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python -m scripts.seed

sample-pdf:
	cd backend && python -m scripts.create_sample_pdf

backend:
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

worker:
	cd backend && python -m app.workers.ingestion_worker

frontend:
	cd frontend && npm run dev

dev: db-up
	@echo "PostgreSQL is running. Start services in separate terminals:"
	@echo "  make migrate && make seed"
	@echo "  make backend"
	@echo "  make worker"
	@echo "  make frontend"

test: test-backend test-frontend

test-backend:
	cd backend && pytest

test-frontend:
	cd frontend && npm test

lint:
	cd backend && ruff check app tests scripts
	cd frontend && npm run lint

format:
	cd backend && ruff format app tests scripts

docker-up:
	cp -n backend/.env.example backend/.env || true
	docker compose up --build -d

docker-down:
	docker compose down
