# Curio — Django Backend Setup Guide

**Architecture:** Python 3.12+ | Django 6.1.3 | DRF 3.18.3 | ASGI (Uvicorn) | PostgreSQL 16  
**Directory:** `backend_django/`  
**Target Port:** `3000` (Direct replacement for Node.js Express backend)  

---

## 1. Prerequisites

Ensure you have the following installed on your host system:
- **Python 3.12+** (Tested on Python 3.12 to 3.15)
- **PostgreSQL 16** (Running in Docker container `curio-postgres` via `docker-compose.yml`)
- **Docker Desktop** (For containerized database execution)

---

## 2. Quick Start

### Step 1: Start PostgreSQL
Ensure the PostgreSQL container is running:
```bash
docker compose up -d postgres
```
Verify container health:
```bash
docker ps --filter "name=curio-postgres"
```

### Step 2: Set Up Virtual Environment & Dependencies
Navigate to `backend_django/`:
```bash
cd backend_django
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Environment Configuration
Copy `.env.example` or reuse the root `.env`:
```bash
cp .env.example .env
```
Ensure your `.env` contains:
```ini
DJANGO_ENV=development
DJANGO_DEBUG=True
DJANGO_SECRET_KEY=your_secret_key_here
DATABASE_URL=postgresql://curio:curio_secret@localhost:5432/curio_db
PORT=3000
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
```

### Step 4: Apply Database Migrations
Synchronize PostgreSQL database models:
```bash
python manage.py migrate --fake-initial
```
> **Note:** The `--fake-initial` flag recognizes existing tables created by `schema.sql` (`users`, `concepts`, `explanations`, `concept_relations`, etc.) and safely fakes initial migrations without dropping or modifying data.

### Step 5: Run Automated Tests
Verify all 12 tests pass cleanly:
```bash
pytest tests/
```

### Step 6: Start the ASGI Server (Uvicorn)
Launch the development server on port 3000:
```bash
./scripts/run_dev.sh
```
Or run directly via Uvicorn:
```bash
uvicorn config.asgi:application --host 0.0.0.0 --port 3000 --reload
```

---

## 3. Verify Health & Compatibility

Query the health endpoint:
```bash
curl -i http://localhost:3000/api/v1/health
```

Expected response:
```http
HTTP/1.1 200 OK
content-type: application/json
access-control-allow-private-network: true

{
  "success": true,
  "service": "Curio Django API",
  "status": "healthy"
}
```

Detailed health diagnostics (non-sensitive):
```bash
curl -i "http://localhost:3000/api/v1/health?detail=true"
```

Response:
```json
{
  "success": true,
  "service": "Curio Django API",
  "status": "healthy",
  "services": {
    "database": {
      "status": "connected"
    },
    "aiProviders": {
      "defaultProvider": "gemini",
      "geminiConfigured": true,
      "groqConfigured": true
    }
  }
}
```

---

## 4. Docker Production Build

Build the production multi-stage container:
```bash
docker build -t curio-django-backend:latest -f Dockerfile .
```

Run container:
```bash
docker run -p 3000:3000 --env-file .env curio-django-backend:latest
```

