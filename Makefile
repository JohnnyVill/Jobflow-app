up:
	docker compose up --build

down:
	docker compose down

migrate:
	docker compose exec api alembic upgrade head
	docker compose exec api sh -c 'DATABASE_URL="$$TEST_DATABASE_URL" alembic upgrade head'

test:
	docker compose exec api uv run python -m pytest -v

lint:
	docker compose exec api uv run ruff check .

check: migrate lint test