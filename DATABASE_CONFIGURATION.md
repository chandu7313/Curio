# Curio — PostgreSQL Database Configuration Guide

**Database Server:** PostgreSQL 16 (Alpine)  
**Database Name:** `curio_db`  
**Container Name:** `curio-postgres`  
**Python Driver:** `psycopg` 3.3.8 (Native C / Binary)  

---

## 1. Connection Architecture

Curio uses PostgreSQL as its primary relational store for user concepts, explanations, learning relationships, and exploration events.

```
┌─────────────────────────────────┐
│     Django Backend (ASGI)       │
│  apps.knowledge.models (psycopg)│
└────────────────┬────────────────┘
                 │ TCP port 5432
┌────────────────▼────────────────┐
│   PostgreSQL 16 Docker Service   │
│   container: curio-postgres     │
│   database:  curio_db           │
└─────────────────────────────────┘
```

### Connection URL Format
```ini
DATABASE_URL=postgresql://curio:curio_secret@localhost:5432/curio_db
```

Parameters:
- **User:** `curio`
- **Password:** `curio_secret`
- **Host:** `localhost` (or `postgres` inside Docker networks)
- **Port:** `5432`
- **Database:** `curio_db`

---

## 2. Table Schemas & Django Model Mapping

The models in `apps.knowledge.models` map 1:1 to the existing PostgreSQL tables created by `backend/schema.sql`:

| Table Name | Django Model | Primary Key | Key Relational Features |
| :--- | :--- | :--- | :--- |
| `users` | `CurioUser` | UUID (`id`) | `client_id` (Unique), `preferences` (JSONB) |
| `concepts` | `Concept` | UUID (`id`) | `tags` (ArrayField), `metadata` (JSONB), Unique `(user_id, client_id)` |
| `explanations` | `Explanation` | UUID (`id`) | `key_points` (JSONB), `code_examples` (JSONB), FK to `Concept` |
| `concept_relations` | `ConceptRelation` | UUID (`id`) | `relation_type` (Enum), FKs to source/target concepts |
| `exploration_events`| `ExplorationEvent`| UUID (`id`) | `event_data` (JSONB), FK to `CurioUser` |
| `sync_logs` | `SyncLog` | UUID (`id`) | FK to `CurioUser`, tracks sync counts and status |

### PostgreSQL Custom Types & Enums:
- **`understanding_status`:** `'not_reviewed'`, `'learning'`, `'understood'`, `'needs_revision'`
- **`relationship_type`:** `'prerequisite'`, `'related'`, `'advanced'`, `'alternative'`, `'confused_with'`

---

## 3. Migration Strategy

When migrating from Node.js raw SQL to Django ORM:
1. The database tables were pre-created by `schema.sql` during Docker container initialization.
2. The initial Django migration (`apps/knowledge/migrations/0001_initial.py`) defines models with identical table names (`Meta: db_table = '...'`).
3. Running:
   ```bash
   python manage.py migrate --fake-initial
   ```
   detects the existing tables and marks the migration as faked, preserving all existing user records without table recreation or data loss.

---

## 4. Docker Management & Commands

### Start Database Service:
```bash
docker compose up -d postgres
```

### Check Database Health:
```bash
docker ps --filter "name=curio-postgres"
```

### Access PostgreSQL Shell Directly:
```bash
docker exec -it curio-postgres psql -U curio -d curio_db
```

### Inspect Concepts Table:
```sql
\d+ concepts;
SELECT id, term, status, tags, created_at FROM concepts LIMIT 10;
```

