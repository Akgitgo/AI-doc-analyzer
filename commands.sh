#!/usr/bin/env bash
# AI Document Intelligence Platform - Quick Command Helper Script

echo "======================================================="
echo " AI Document Intelligence Platform - Command Helper "
echo "======================================================="
echo "Usage: ./commands.sh <command>"
echo ""
echo "Available commands:"
echo "  up           - Start all Docker containers"
echo "  down         - Stop all Docker containers"
echo "  build        - Rebuild all Docker containers"
echo "  logs         - Tail logs of all containers"
echo "  migrate      - Apply Django database migrations"
echo "  superuser    - Create a Django admin superuser"
echo "  test-django  - Run Django test suite with coverage"
echo "  test-fastapi - Run FastAPI test suite"
echo "  shell-django - Open Django interactive shell"
echo "======================================================="

case "$1" in
  up)
    docker compose up -d --build
    ;;
  down)
    docker compose down
    ;;
  build)
    docker compose build
    ;;
  logs)
    docker compose logs -f
    ;;
  migrate)
    docker compose exec django_api python manage.py migrate
    ;;
  superuser)
    docker compose exec django_api python manage.py createsuperuser
    ;;
  test-django)
    docker compose exec django_api pytest --cov=. --cov-report=term-missing
    ;;
  test-fastapi)
    docker compose exec fastapi_ai pytest
    ;;
  shell-django)
    docker compose exec django_api python manage.py shell
    ;;
  *)
    echo "Please specify a valid command (e.g. ./commands.sh up)"
    ;;
esac
