@echo off
REM AI Document Intelligence Platform - Windows Command Helper Script

echo =======================================================
echo  AI Document Intelligence Platform - Command Helper
echo =======================================================
echo Usage: commands.bat ^<command^>
echo.
echo Available commands:
echo   up           - Start all Docker containers
echo   down         - Stop all Docker containers
echo   build        - Rebuild all Docker containers
echo   logs         - Tail logs of all containers
echo   migrate      - Apply Django database migrations
echo   superuser    - Create a Django admin superuser
echo   test-django  - Run Django test suite with coverage
echo   test-fastapi - Run FastAPI test suite
echo   shell-django - Open Django interactive shell
echo =======================================================

if "%1"=="up" (
    docker compose up -d --build
) else if "%1"=="down" (
    docker compose down
) else if "%1"=="build" (
    docker compose build
) else if "%1"=="logs" (
    docker compose logs -f
) else if "%1"=="migrate" (
    docker compose exec django_api python manage.py migrate
) else if "%1"=="superuser" (
    docker compose exec django_api python manage.py createsuperuser
) else if "%1"=="test-django" (
    docker compose exec django_api pytest --cov=. --cov-report=term-missing
) else if "%1"=="test-fastapi" (
    docker compose exec fastapi_ai pytest
) else if "%1"=="shell-django" (
    docker compose exec django_api python manage.py shell
) else (
    echo Please specify a valid command (e.g. commands.bat up)
)
