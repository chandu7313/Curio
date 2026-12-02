# CURIO — COMPLETE PYTHON & DJANGO PROJECT DOCUMENTATION

> **Project Name:** Curio — AI-Powered Contextual Learning Assistant & Knowledge Graph Engine  
> **Framework:** Django 5.1 (Python 3.11+)  
> **Architecture:** Model-View-Template (MVT)  
> **Database:** PostgreSQL 16 (Production) / SQLite 3 (Development)  
> **Frontend:** Django Template Language (DTL), HTML5, CSS3, Vanilla JavaScript (Zero Node.js / React / TypeScript dependencies)  
> **Documentation Version:** 1.0.0 (Submission Ready)

---

## TABLE OF CONTENTS

1. [System Overview & Architecture](#1-system-overview--architecture)
2. [Prerequisites & Environment Setup](#2-prerequisites--environment-setup)
3. [Configuration & Environment Variables](#3-configuration--environment-variables)
4. [Project Layout & Directory Hierarchy](#4-project-layout--directory-hierarchy)
5. [Application Modules Specification](#5-application-modules-specification)
   - 5.1 `apps.accounts` (Authentication & Security)
   - 5.2 `apps.explainer` (In-Situ Reader & SSE Streaming Engine)
   - 5.3 `apps.vault` (Knowledge Vault, Glossaries & Collections)
   - 5.4 `apps.graph` (Ontological Concept Network)
   - 5.5 `apps.analytics` (Temporal Review & Retention Metrics)
6. [API & URL Routing Specifications](#6-api--url-routing-specifications)
7. [Database Models & ORM Schema Reference](#7-database-models--orm-schema-reference)
8. [AI Provider Service & Fallback Logic](#8-ai-provider-service--fallback-logic)
9. [User Manual & Step-by-Step Operational Walkthrough](#9-user-manual--step-by-step-operational-walkthrough)
10. [Testing, QA & Debugging Guide](#10-testing-qa--debugging-guide)
11. [Production Deployment Guide (Gunicorn, Nginx & PostgreSQL)](#11-production-deployment-guide)

---

## 1. SYSTEM OVERVIEW & ARCHITECTURE

Curio is an academic-grade, production-structured web application designed to reduce the cognitive friction associated with technical reading. Rather than forcing users to switch tabs to consult search engines or AI chatbots, Curio incorporates a unified reading workspace and real-time AI explanation pipeline directly into a Django web platform.

### Architectural Highlights
- **100% Python/Django Ecosystem**: Eliminates frontend build pipelines (Webpack, Vite, Node.js) and runtime UI libraries (React).
- **Server-Sent Events (SSE) via Django**: Uses Django's native `StreamingHttpResponse` coupled with Python generators for real-time AI token streaming.
- **Multi-Provider AI Resilience**: Server-side Python factory dynamically manages Google Gemini and Groq APIs with automated pre-stream failover.
- **Relational Integrity**: Powered by Django ORM with cascade rules, custom managers, and database-level indexing.

```
       +-----------------------------------------------------------+
       |                  CLIENT BROWSER (HTML/CSS)                |
       |  - Native DOM Selection Reader                            |
       |  - Vanilla JS SSE Client (EventSource / fetch reader)     |
       +-----------------------------------------------------------+
                                  |
                   HTTP POST / SSE Stream Connections
                                  v
       +-----------------------------------------------------------+
       |                    DJANGO APPLICATION                     |
       |                                                           |
       |  +-------------------+             +-------------------+  |
       |  |  Security & CSRF  |             |  URL Dispatcher   |  |
       |  |    Middleware     |             |    (urls.py)      |  |
       |  +-------------------+             +-------------------+  |
       |                                              |            |
       |                                              v            |
       |  +-----------------------------------------------------+  |
       |  |                   DJANGO VIEWS                      |  |
       |  |   - Auth CBVs            - Vault CRUD Views         |  |
       |  |   - Streaming Views      - Graph Visualizer Views   |  |
       |  +-----------------------------------------------------+  |
       |                 |                              |          |
       |                 v                              v          |
       |  +------------------------------+  +-------------------+  |
       |  |    Python AI Service Layer   |  |    Django ORM     |  |
       |  | (Gemini 2.0 / Groq Failover) |  |   (models.py)     |  |
       |  +------------------------------+  +-------------------+  |
       +-----------------------------------------------------------+
                 |                                      |
                 v                                      v
    +-------------------------+            +-------------------------+
    |  EXTERNAL LLM CLOUD     |            |   RELATIONAL DATABASE   |
    |  (Google Gemini / Groq) |            |  (PostgreSQL / SQLite)  |
    +-------------------------+            +-------------------------+
```

---

## 2. PREREQUISITES & ENVIRONMENT SETUP

### 2.1 System Prerequisites
- **Python**: Version 3.11.x or 3.12.x installed.
- **Pip**: Latest version of Python package installer.
- **Database**: SQLite 3 (bundled with Python for dev) or PostgreSQL 14+ (for production).
- **Git**: Version control system.

### 2.2 Step-by-Step Installation

#### Step 1: Clone Repository & Navigate to Project
```bash
git clone https://github.com/your-username/curio-django.git
cd curio-django
```

#### Step 2: Create and Activate Python Virtual Environment
```bash
# On macOS / Linux:
python3 -m venv venv
source venv/bin/activate

# On Windows (Command Prompt):
python -m venv venv
venv\Scripts\activate.bat

# On Windows (PowerShell):
python -m venv venv
venv\Scripts\Activate.ps1
```

#### Step 3: Install Required Dependencies
Create a `requirements.txt` file (if not present) with the following contents:

```text
# requirements.txt
Django>=5.1.0,<5.2.0
psycopg2-binary>=2.9.9
google-genai>=0.1.1
groq>=0.11.0
python-decouple>=3.8
markdown>=3.6
Pillow>=10.4.0
gunicorn>=22.0.0
```

Install via `pip`:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### Step 4: Apply Database Migrations
Initialize the database tables:
```bash
python manage.py makemigrations accounts explainer vault graph analytics
python manage.py migrate
```

#### Step 5: Create Superuser (Admin Access)
```bash
python manage.py createsuperuser
# Enter Username, Email, and Password when prompted
```

#### Step 6: Launch Development Server
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` in any modern web browser.

---

## 3. CONFIGURATION & ENVIRONMENT VARIABLES

Curio uses `python-decouple` to decouple secret keys, database credentials, and external API keys from source code into a `.env` file.

### Environment Variable Specification (`.env`)

```ini
# ==============================================================================
# Curio Django Project Configuration
# ==============================================================================

# Core Django Settings
DEBUG=True
SECRET_KEY=django-insecure-replace-this-with-a-robust-random-key-for-production!
ALLOWED_HOSTS=127.0.0.1,localhost

# Database Configuration (Leave blank for default SQLite)
USE_POSTGRES=False
DB_NAME=curio_db
DB_USER=curio_admin
DB_PASSWORD=curio_secure_password
DB_HOST=localhost
DB_PORT=5432

# AI Engine API Credentials
# (At least one key is required for real-time explanations)
GEMINI_API_KEY=AIzaSyYourGoogleGeminiApiKeyHere
GROQ_API_KEY=gsk_YourGroqCloudApiKeyHere

# Streaming & Rate Limit Settings
DEFAULT_AI_PROVIDER=gemini
AI_TIMEOUT_SECONDS=30
RATE_LIMIT_PER_MINUTE=30
```

---

## 4. PROJECT LAYOUT & DIRECTORY HIERARCHY

```
curio_django/
├── manage.py                          # Django management script
├── .env                               # Environment configurations
├── .env.example                       # Example template for environment vars
├── requirements.txt                   # Frozen Python dependencies
├── curio_core/                        # Project configuration root
│   ├── __init__.py
│   ├── settings.py                    # Core Django settings
│   ├── urls.py                        # Primary route distributor
│   ├── asgi.py                        # ASGI asynchronous server interface
│   └── wsgi.py                        # WSGI gateway interface
│
├── apps/                              # Core Django applications
│   ├── accounts/                      # App 1: User authentication & settings
│   │   ├── forms.py                   # User registration and login forms
│   │   ├── models.py                  # UserProfile & API key preferences
│   │   ├── views.py                   # LoginView, RegisterView, ProfileView
│   │   └── urls.py
│   │
│   ├── explainer/                     # App 2: In-situ reader & AI streaming
│   │   ├── services/                  # Python AI service abstraction
│   │   │   ├── ai_factory.py          # Dynamic provider resolver & failover
│   │   │   ├── gemini_provider.py     # Google Gemini API connector
│   │   │   ├── groq_provider.py       # Groq API connector
│   │   │   └── prompt_builder.py      # Prompt construction with XML shielding
│   │   ├── views.py                   # stream_explanation, follow_up_view
│   │   └── urls.py
│   │
│   ├── vault/                         # App 3: Personal Knowledge Vault
│   │   ├── admin.py                   # Admin customization for concepts
│   │   ├── forms.py                   # ConceptForm, CollectionForm
│   │   ├── models.py                  # Concept, Collection, Explanation
│   │   ├── views.py                   # VaultListView, ConceptDetailView, CRUD
│   │   └── urls.py
│   │
│   ├── graph/                         # App 4: Knowledge Graph Visualizer
│   │   ├── models.py                  # ConceptRelation
│   │   ├── views.py                   # GraphDataAPIView, GraphTemplateView
│   │   └── urls.py
│   │
│   └── analytics/                     # App 5: Learning velocity & retention
│       ├── models.py                  # ExplorationEvent
│       ├── views.py                   # AnalyticsDashboardView
│       └── urls.py
│
├── static/                            # Static asset repository
│   ├── css/
│   │   └── curio.css                  # Unified responsive stylesheet
│   └── js/
│       ├── reader.js                  # Selection tracker & SSE stream reader
│       └── graph_engine.js            # SVG/Canvas interactive network renderer
│
└── templates/                         # Django Template Language directory
    ├── base.html                      # Global parent template
    ├── accounts/
    │   ├── login.html
    │   ├── register.html
    │   └── profile.html
    ├── explainer/
    │   └── workspace.html             # Main reader & real-time explainer view
    ├── vault/
    │   ├── vault_list.html            # Searchable concept catalog
    │   ├── concept_detail.html        # Detailed breakdown & notes editor
    │   └── collection_confirm_delete.html
    ├── graph/
    │   └── graph_view.html            # Interactive visual relationship map
    └── analytics/
        └── dashboard.html             # Spaced repetition metrics & charts
```

---

## 5. APPLICATION MODULES SPECIFICATION

### 5.1 `apps.accounts` (Authentication & Security)
- **Purpose**: Manages user identity, session lifecycle, and personal configuration.
- **Key Files**:
  - `models.py`: Extends user data with profile configurations (preferred explanation depth, custom API credentials).
  - `views.py`: Class-Based Views utilizing Django's `LoginView`, `LogoutView`, and custom `RegisterView`.
  - `forms.py`: `UserRegistrationForm` with email validation, password confirmation, and sanitized inputs.

### 5.2 `apps.explainer` (In-Situ Reader & SSE Streaming Engine)
- **Purpose**: Provides the reading environment, captures user selections, and streams AI explanations token-by-token.
- **Key Files**:
  - `views.py`: Contains `stream_explanation_view`, which returns a `StreamingHttpResponse` wrapping a Python chunk generator.
  - `services/prompt_builder.py`: Formats system directives according to depth levels (`beginner`, `intermediate`, `advanced`) and quarantines user text within XML delimiters (`<untrusted_context>`).
  - `services/ai_factory.py`: Implements the provider fallback pipeline (Gemini $\rightarrow$ Groq).

### 5.3 `apps.vault` (Knowledge Vault & Glossary)
- **Purpose**: Persists captured terms, AI summaries, personal annotations, and custom collections.
- **Key Files**:
  - `models.py`:
    - `Collection`: Notebook categories with custom color themes.
    - `Concept`: Bookmarked items with mastery status (`Need Explanation`, `Reviewing`, `Understood`).
    - `Explanation`: Cached multi-depth AI explanations and code examples.
  - `views.py`: `VaultListView` with full-text search, filtering by category/mastery, and inline note-updating.

### 5.4 `apps.graph` (Ontological Concept Network)
- **Purpose**: Maps and visualizes inter-concept dependencies and conceptual hierarchies.
- **Key Files**:
  - `models.py`: `ConceptRelation` model capturing relation types (`prerequisite`, `used_with`, `alternative`, `subconcept`, `paradigm`).
  - `views.py`: Provides JSON serialization of nodes and edges for client-side SVG/Canvas rendering.

### 5.5 `apps.analytics` (Temporal Review & Retention Metrics)
- **Purpose**: Tracks user lookup habits, frequency, and review intervals.
- **Key Files**:
  - `models.py`: `ExplorationEvent` logging each concept interaction.
  - `views.py`: Computes weekly velocity metrics, mastery percentages, and spaced repetition review prompts.

---

## 6. API & URL ROUTING SPECIFICATIONS

All internal endpoints are protected by CSRF validation for state-changing requests and `@login_required` decorators.

| URL Pattern | View Name | HTTP Method | Description |
| :--- | :--- | :---: | :--- |
| `/` | `workspace` | `GET` | Main in-situ reading and AI explanation workspace. |
| `/accounts/login/` | `login` | `GET`, `POST` | User login portal. |
| `/accounts/register/` | `register` | `GET`, `POST` | User registration portal. |
| `/accounts/logout/` | `logout` | `POST` | Session termination. |
| `/explain/stream/` | `stream_explanation` | `POST` | Real-time SSE streaming endpoint returning `text/event-stream`. |
| `/vault/` | `vault_list` | `GET` | Searchable grid of saved concepts and collections. |
| `/vault/concept/<uuid:pk>/`| `concept_detail` | `GET` | Comprehensive concept view with multi-tier toggle. |
| `/vault/concept/quick-save/`| `quick_save_concept`| `POST` | One-click bookmark from the explanation panel. |
| `/vault/concept/<uuid:pk>/update/`| `update_concept`| `POST` | Edit mastery level, collection, or notes. |
| `/vault/concept/<uuid:pk>/delete/`| `delete_concept`| `POST` | Removes concept and associated explanations. |
| `/graph/` | `graph_view` | `GET` | Interactive semantic knowledge graph view. |
| `/graph/data/` | `graph_data_api` | `GET` | JSON endpoint returning nodes and relationship edges. |
| `/analytics/` | `analytics_dashboard`| `GET` | Learning statistics, weekly review logs, and mastery charts. |

### SSE Wire Format (`/explain/stream/`)
Responses comply with W3C Server-Sent Events syntax:

```http
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
X-Accel-Buffering: no

event: start
data: {"status": "connected", "term": "Python Decorators"}

event: delta
data: {"delta": "A decorator in Python is a design pattern..."}

event: delta
data: {"delta": " that allows you to modify the behavior of a function."}

event: done
data: {"status": "completed"}
```

---

## 7. DATABASE MODELS & ORM SCHEMA REFERENCE

### `Collection` (`apps/vault/models.py`)
```python
class Collection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='collections')
    name = models.CharField(max_length=100)
    color_accent = models.CharField(max_length=20, default='teal')
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
```

### `Concept` (`apps/vault/models.py`)
```python
class Concept(models.Model):
    class UnderstandingLevel(models.TextChoices):
        NEED_EXPLANATION = 'need_explanation', 'Need Explanation'
        REVIEWING = 'reviewing', 'Reviewing'
        UNDERSTOOD = 'understood', 'Understood'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='concepts')
    collection = models.ForeignKey(Collection, on_delete=models.SET_NULL, null=True, blank=True)
    term = models.CharField(max_length=255, db_index=True)
    selected_text = models.TextField()
    category = models.CharField(max_length=64, default='General', db_index=True)
    understanding_level = models.CharField(
        max_length=32,
        choices=UnderstandingLevel.choices,
        default=UnderstandingLevel.REVIEWING,
        db_index=True
    )
    is_saved = models.BooleanField(default=False)
    personal_notes = models.TextField(blank=True, default='')
    explore_count = models.PositiveIntegerField(default=1)
    first_explored_at = models.DateTimeField(auto_now_add=True)
    last_explored_at = models.DateTimeField(auto_now=True)
    source_url = models.URLField(max_length=512, blank=True, null=True)
```

### `ConceptRelation` (`apps/graph/models.py`)
```python
class ConceptRelation(models.Model):
    class RelationType(models.TextChoices):
        PREREQUISITE = 'prerequisite', 'Prerequisite'
        USED_WITH = 'used_with', 'Used With'
        ALTERNATIVE = 'alternative', 'Alternative'
        SUBCONCEPT = 'subconcept', 'Subconcept'
        PARADIGM = 'paradigm', 'Paradigm'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='relations')
    from_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='outgoing_relations')
    to_term = models.CharField(max_length=255)
    relation_type = models.CharField(max_length=32, choices=RelationType.choices)
    label = models.CharField(max_length=255, blank=True, null=True)
```

---

## 8. AI PROVIDER SERVICE & FALLBACK LOGIC

All external AI interactions take place server-side inside `apps/explainer/services/`.

```
                        [ User Request ]
                                |
                                v
                   [ AIServiceCoordinator ]
                                |
             +------------------+------------------+
             |                                     |
             v                                     v
   [ 1. Attempt Gemini 2.0 ]             [ 2. Failover to Groq ]
   - Success: Stream tokens              (Triggered if Gemini fails
   - Error: Catch exception               with 429, 503, or timeout)
```

### Resilience Guarantees
1. **Pre-Stream Failover**: If the primary provider (Gemini) encounters quota exhaustion (`429 Too Many Requests`) or service disruption (`503 Service Unavailable`) before transmitting the first token chunk, execution shifts automatically to the backup provider (Groq LLaMA 3.3).
2. **Safe Mid-Stream Policy**: If a provider fails mid-stream (after partial tokens have already been delivered to the client), failover is intentionally suppressed to prevent mixed or contradictory outputs.

---

## 9. USER MANUAL & OPERATIONAL WALKTHROUGH

### 9.1 Creating an Account & Logging In
1. Navigate to `http://127.0.0.1:8000/accounts/register/`.
2. Provide a unique username, valid email, and secure password.
3. Upon registration, log in at `http://127.0.0.1:8000/accounts/login/`.

### 9.2 Reading & Generating In-Situ Explanations
1. Open the **Reader Workspace** at `/`.
2. Paste any article, documentation excerpt, or code block into the editable reading pane.
3. Select any term (e.g., `Django Middleware`) using your cursor.
4. Curio automatically detects the selection, captures the surrounding paragraph context, and triggers the live AI explanation stream in the right pane.
5. Toggle between **Beginner**, **Intermediate**, and **Advanced** buttons to adapt the technical depth.

### 9.3 Saving to Knowledge Vault
1. Click the **"★ Save to Knowledge Vault"** button at the bottom of any active explanation.
2. Navigate to `/vault/` to view your bookmarked concepts.
3. Use the search bar to filter by term, category, or personal notes.
4. Click on any card to update its status (`Reviewing` $\rightarrow$ `Understood`) or add markdown study annotations.

### 9.4 Exploring the Concept Graph
1. Navigate to `/graph/` to explore your conceptual web.
2. The visual graph displays connections between learned concepts and prerequisite topics.
3. Click on any node to jump directly to its explanation card.

### 9.5 Monitoring Retention & Analytics
1. Navigate to `/analytics/` to view your learning metrics.
2. Review your mastery distribution and consult the **"Recommended for Review"** list for spaced repetition study.

---

## 10. TESTING, QA & DEBUGGING GUIDE

### 10.1 Running Automated Unit Tests
Execute the entire test suite using Django's test runner:
```bash
python manage.py test
```

Execute tests for specific apps:
```bash
# Test the Knowledge Vault models and views
python manage.py test apps.vault

# Test the AI streaming and prompt builder
python manage.py test apps.explainer

# Test user authentication and security
python manage.py test apps.accounts
```

### 10.2 Verbose Test Output & Coverage
To run tests with detailed verbosity:
```bash
python manage.py test -v 2
```

To measure test code coverage:
```bash
pip install coverage
coverage run --source='apps' manage.py test
coverage report -m
```

---

## 11. PRODUCTION DEPLOYMENT GUIDE

### 11.1 Production Configuration Checklist (`settings.py`)
Before deploying to production:
- Set `DEBUG = False`.
- Set `ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']`.
- Set `CSRF_COOKIE_SECURE = True` and `SESSION_COOKIE_SECURE = True`.
- Configure `STATIC_ROOT` and execute `python manage.py collectstatic`.

### 11.2 WSGI Application Server (Gunicorn)
Run Gunicorn workers with asynchronous worker classes to handle long-lived streaming connections:
```bash
gunicorn curio_core.wsgi:application \
    --workers 3 \
    --bind 127.0.0.1:8000 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
```

### 11.3 Nginx Reverse Proxy Configuration
Ensure Nginx buffers are disabled for the streaming endpoint (`X-Accel-Buffering: no`):

```nginx
server {
    listen 80;
    server_name curio.example.com;

    location /static/ {
        alias /var/www/curio/static/;
        expires 30d;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Crucial for SSE token streaming:
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 600s;
    }
}
```

---
*Curio Documentation — Department of Computer Science & Engineering*
