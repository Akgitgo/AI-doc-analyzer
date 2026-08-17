.PHONY: up down build logs migrate superuser test-django test-fastapi shell-django shell-fastapi

up:
	docker compose up -d --build

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

migrate:
	docker compose exec django_api python manage.py migrate

superuser:
	docker compose exec django_api python manage.py createsuperuser

test-django:
	docker compose exec django_api pytest --cov=. --cov-report=term-missing

test-fastapi:
	docker compose exec fastapi_ai pytest

shell-django:
	docker compose exec django_api python manage.py shell

shell-fastapi:
	docker compose exec fastapi_ai bash
