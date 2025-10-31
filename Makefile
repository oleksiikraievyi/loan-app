.PHONY: run-dev run-app run-deps stop-deps tests help

run-dev:
	uv run uvicorn app.main:app --host 0.0.0.0 --port 3000 --reload

run-app:
	uv run uvicorn app.main:app --host 0.0.0.0 --port 3000

run-deps:
	docker compose up -d

stop-deps:
	docker compose down

tests:
	uv run -m pytest ./tests

help:
	@echo "Available commands:"
	@echo "  make run-dev    - Run in debug mode with auto-reload"
	@echo "  make run-app    - Run in release mode"
	@echo "  make run-deps   - Start docker dependencies (postgres, redis, kafka)"
	@echo "  make tests      - Run tests"
	@echo "  make stop-deps  - Stop docker dependencies"
