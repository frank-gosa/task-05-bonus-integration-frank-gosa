.PHONY: install hooks lint format test test-contract check up down

install:
	uv sync

hooks:
	uv run pre-commit install

lint:
	uv run ruff check .
	uv run ruff format --check .
	@if [ -d students-api/app ]; then \
		(cd students-api && uv sync --frozen && uv run mypy app); \
	else echo "students-api ещё не скопирован — пропускаю mypy."; fi
	@if [ -d auth-service/app ]; then \
		(cd auth-service && uv sync --frozen && uv run mypy app); \
	else echo "auth-service ещё не скопирован — пропускаю mypy."; fi

format:
	uv run ruff check --fix .
	uv run ruff format .

# Требует поднятых сервисов (make up) — ваши тесты на остальной контракт.
test:
	@uv run pytest tests -q; code=$$?; \
	if [ $$code -eq 5 ]; then echo "Своих тестов пока нет — это нормально."; exit 0; fi; \
	exit $$code

# Требует поднятых сервисов (make up) — обязательный сценарий преподавателя.
test-contract:
	uv run pytest contract_tests -v

check: lint

up:
	docker compose up -d --build

down:
	docker compose down -v
