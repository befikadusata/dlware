.PHONY: help install migrate migrate-down migrate-new run run-dev test lint format ci

help:
	@echo "Available targets:"
	@echo "  install       Install dependencies with Poetry"
	@echo "  migrate       Apply all Alembic migrations"
	@echo "  migrate-down  Roll back one Alembic migration"
	@echo "  migrate-new   Create a new Alembic migration (use: make migrate-new MSG='desc')"
	@echo "  run           Run FastAPI app (expects migrated DB)"
	@echo "  run-dev       Run app with AUTO_CREATE_SCHEMA=true (dev convenience)"
	@echo "  test          Run pytest test suite"
	@echo "  lint          Run frontend lint"
	@echo "  format        Placeholder (add formatter when adopted)"
	@echo "  ci            Run migration + tests"

install:
	poetry install --with dev --no-interaction --no-ansi --no-root

migrate:
	poetry run alembic upgrade head

migrate-down:
	poetry run alembic downgrade -1

migrate-new:
	@if [ -z "$(MSG)" ]; then \
		echo "Usage: make migrate-new MSG='describe change'"; \
		exit 1; \
	fi
	poetry run alembic revision --autogenerate -m "$(MSG)"

run:
	poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000

run-dev:
	AUTO_CREATE_SCHEMA=true poetry run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

test:
	poetry run pytest tests/ -v

lint:
	cd portal && npm run lint

format:
	@echo "No formatter configured yet."

ci: migrate test
