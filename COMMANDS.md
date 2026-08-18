# AI Document Intelligence Platform - Commands Reference Guide

This document contains a comprehensive list of all operational, setup, testing, database management, and deployment commands used in the AI Document Intelligence Platform.

---

## Table of Contents
1. [Makefile Quick Commands](#1-makefile-quick-commands)
2. [Docker Compose Commands](#2-docker-compose-commands)
3. [Django Backend Commands (`backend/django_api`)](#3-django-backend-commands-backenddjango_api)
4. [FastAPI AI Service Commands (`backend/fastapi_ai`)](#4-fastapi-ai-service-commands-backendfastapi_ai)
5. [Streamlit Frontend Commands (`frontend/streamlit_dashboard`)](#5-streamlit-frontend-commands-frontendstreamlit_dashboard)
6. [Testing & Coverage Commands](#6-testing--coverage-commands)
7. [Git & Repository Commands](#7-git--repository-commands)
8. [Cleanup & Maintenance Commands](#8-cleanup--maintenance-commands)

---

## 1. Makefile Quick Commands

Run these short commands from the repository root:

```bash
make up           # Build and start all Docker services in background
make down         # Stop and remove all running Docker containers
make build        # Rebuild all Docker service images
make logs         # Tail live logs from all Docker containers
make migrate      # Apply Django database migrations inside Docker
make superuser    # Interactively create a Django admin superuser inside Docker
make test-django  # Run pytest with coverage for the Django API
make test-fastapi # Run pytest for the FastAPI AI microservice
make shell-django # Open Django interactive python shell inside Docker
make shell-fastapi# Open interactive bash shell inside FastAPI container
```

---

## 2. Docker Compose Commands

Full stack service management via `docker compose`:

```bash
# Environment setup
cp deployment/.env.example deployment/.env

# Build and start all services
docker compose up -d --build

# View status of running containers
docker compose ps

# View logs for all services or specific service
docker compose logs -f
docker compose logs -f django_api
docker compose logs -f fastapi_ai
docker compose logs -f streamlit_dashboard
docker compose logs -f celery_worker

# Stop all services (preserving volumes)
docker compose down

# Stop all services and wipe database/media volumes (Fresh Start)
docker compose down -v

# Execute custom commands inside container
docker compose exec django_api python manage.py migrate
docker compose exec django_api python manage.py createsuperuser
```

---

## 3. Django Backend Commands (`backend/django_api`)

Commands to run or debug the Django backend locally (outside Docker):

```bash
# Change to Django directory
cd backend/django_api

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create admin account
python manage.py createsuperuser

# Start development server
python manage.py runserver 0.0.0.0:8000

# Start Celery worker locally (requires Redis running)
celery -A config worker --loglevel=info

# Run interactive Django shell
python manage.py shell

# Check for settings or model issues
python manage.py check
```

---

## 4. FastAPI AI Service Commands (`backend/fastapi_ai`)

Commands to run or debug the FastAPI AI service locally:

```bash
# Change to FastAPI directory
cd backend/fastapi_ai

# Install dependencies
pip install -r requirements.txt -r requirements-dev.txt

# Run FastAPI server locally with auto-reload
uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload

# Healthcheck endpoint test
curl http://localhost:9000/health
```

---

## 5. Streamlit Frontend Commands (`frontend/streamlit_dashboard`)

Commands to run the Streamlit dashboard locally:

```bash
# Change to Streamlit directory
cd frontend/streamlit_dashboard

# Install dependencies
pip install -r requirements.txt

# Start Streamlit app
streamlit run app.py --server.port 8501
```

---

## 6. Testing & Coverage Commands

Commands for running unit and integration tests:

```bash
# Run Django backend tests with coverage report
cd backend/django_api
pytest --cov=. --cov-report=term-missing

# Run specific test file in Django
pytest authentication/tests/test_auth.py
pytest projects/tests/test_projects.py
pytest documents/tests/test_documents.py

# Run FastAPI service tests
cd backend/fastapi_ai
pytest tests/test_chunking.py tests/test_health.py
```

---

## 7. Git & Repository Commands

Commands for version control and GitHub workflow:

```bash
# Check repository status
git status

# Stage all modified and new files
git add .

# Commit changes
git commit -m "Your descriptive commit message"

# Set main branch and push to origin
git branch -M main
git push -u origin main

# View recent commit logs
git log -n 5 --oneline
```

---

## 8. Cleanup & Maintenance Commands

Utility commands for clearing caches and temporary data:

```bash
# Linux/macOS: Remove python cache files
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# Windows PowerShell: Remove python cache files
Get-ChildItem -Path . -Include __pycache__ -Recurse -Directory | Remove-Item -Recurse -Force
Get-ChildItem -Path . -Include *.pyc -Recurse -File | Remove-Item -Force

# Prune unused Docker containers, networks, and images
docker system prune -f
docker volume prune -f
```
