# CURIO — DJANGO DATA MODELS & POSTGRESQL ARCHITECTURE

**Document Version:** 1.0.0  
**Target:** Curio Backend Migration (PostgreSQL 16 Schema to Django 6.1.3 ORM)  
**Date:** November 2026  

---

## 1. Overview & Schema Design Philosophy

The Curio data model is engineered for high-concurrency client synchronization, hybrid offline-first extension operation, semantic knowledge graphs, and user data privacy. The Django ORM implementation in `backend_django/` aligns **100% with the PostgreSQL 16 schema** defined in `backend/schema.sql`.

---

## 2. Model Definitions & Database Mapping

### 2.1 Model: `CurioUser` (`users`)
Represents an authenticated extension user or synchronized device profile.

```python
class CurioUser(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.CharField(max_length=255, unique=True, null=True, blank=True)
    password_hash = models.CharField(max_length=255, null=True, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_sync_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
```

- **Primary Key:** `UUID` (matches PostgreSQL `uuid_generate_v4()`).
- **Sync Tracking:** `last_sync_at` records the timestamp of the latest successful bulk sync.

---

### 2.2 Model: `Concept` (`concepts`)
Core personal learning glossary entity capturing technical terms, highlighted text, mastery levels, and exploration metrics.

```python
class UnderstandingStatus(models.TextChoices):
    NEED_EXPLANATION = 'need_explanation', 'Need Explanation'
    REVIEWING = 'reviewing', 'Reviewing'
    UNDERSTOOD = 'understood', 'Understood'

class Concept(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CurioUser, on_delete=models.CASCADE, related_name='concepts', db_column='user_id')
    client_id = models.CharField(max_length=64)
    term = models.CharField(max_length=255)
    selected_text = models.TextField()
    category = models.CharField(max_length=64, default='General')
    understanding_level = models.CharField(
        max_length=32,
        choices=UnderstandingStatus.choices,
        default=UnderstandingStatus.REVIEWING,
    )
    is_saved = models.BooleanField(default=False)
    notes = models.TextField(blank=True, default='')
    explore_count = models.IntegerField(default=1)
    first_explored_at = models.DateTimeField(null=True, blank=True)
    last_explored_at = models.DateTimeField(null=True, blank=True)
    source_url = models.TextField(null=True, blank=True)
    source_title = models.CharField(max_length=512, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'concepts'
        constraints = [
            models.UniqueConstraint(fields=['user', 'client_id'], name='uq_user_client_concept')
        ]
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['user', 'category']),
            models.Index(fields=['user', 'understanding_level']),
            models.Index(fields=['user', '-last_explored_at']),
        ]
```

- **Compound Constraint:** `uq_user_client_concept` guarantees idempotent client updates across sync cycles.
- **Indexes:** Multi-column B-tree indexes optimize filtering by category, mastery, and chronological exploration history.

---

### 2.3 Model: `Explanation` (`explanations`)
Cached AI explanations generated for concepts across different depth modes.

```python
class Explanation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='explanations', db_column='concept_id')
    mode = models.CharField(max_length=32, default='intermediate')
    title = models.CharField(max_length=255, default='')
    summary = models.TextField(default='')
    key_points = models.JSONField(default=list, blank=True)
    code_example = models.JSONField(null=True, blank=True)
    deep_dive = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'explanations'
        indexes = [
            models.Index(fields=['concept']),
        ]
```

---

### 2.4 Model: `ConceptRelation` (`concept_relations`)
Graph edges linking concepts to other concepts or external terms.

```python
class RelationshipType(models.TextChoices):
    PREREQUISITE = 'prerequisite', 'Prerequisite'
    USED_WITH = 'used_with', 'Used With'
    ALTERNATIVE = 'alternative', 'Alternative'
    SUBCONCEPT = 'subconcept', 'Subconcept'
    PARADIGM = 'paradigm', 'Paradigm'

class ConceptRelation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CurioUser, on_delete=models.CASCADE, related_name='concept_relations', db_column='user_id')
    from_concept = models.ForeignKey(
        Concept,
        on_delete=models.CASCADE,
        related_name='outgoing_relations',
        db_column='from_concept_id',
        null=True,
        blank=True,
    )
    to_term = models.CharField(max_length=255)
    relation_type = models.CharField(max_length=32, choices=RelationshipType.choices)
    label = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'concept_relations'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['from_concept']),
        ]
```

---

### 2.5 Model: `ExplorationEvent` (`exploration_events`)
Temporal analytics log recording user interaction triggers.

```python
class ExplorationEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CurioUser, on_delete=models.CASCADE, related_name='exploration_events', db_column='user_id')
    concept = models.ForeignKey(
        Concept,
        on_delete=models.CASCADE,
        related_name='exploration_events',
        db_column='concept_id',
        null=True,
        blank=True,
    )
    explored_at = models.DateTimeField(auto_now_add=True)
    trigger_source = models.CharField(max_length=64, default='shortcut')
    mode = models.CharField(max_length=32, null=True, blank=True)

    class Meta:
        db_table = 'exploration_events'
        indexes = [
            models.Index(fields=['user', '-explored_at']),
        ]
```

---

### 2.6 Extended Models: `UserSettings` & `ConversationSession`

#### `UserSettings` (`apps.settings_api.models`)
```python
class UserSettings(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(CurioUser, on_delete=models.CASCADE, related_name='settings', db_column='user_id')
    default_level = models.CharField(max_length=32, default='intermediate')
    default_provider = models.CharField(max_length=32, default='gemini')
    theme = models.CharField(max_length=32, default='system')
    auto_sync = models.BooleanField(default=True)
    custom_prompt_instructions = models.TextField(blank=True, default='')
    preferences_json = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### `ConversationSession` & `ConversationMessage` (`apps.conversations.models`)
Provides server-side persistence for multi-turn conversational follow-ups.

---

## 3. Relational Entity Diagram

```mermaid
erDiagram
    users ||--o{ concepts : owns
    users ||--o{ concept_relations : owns
    users ||--o{ exploration_events : triggers
    users ||--o| user_settings : configures
    users ||--o{ conversation_sessions : conducts
    concepts ||--o{ explanations : contains
    concepts ||--o{ concept_relations : "source concept"
    concepts ||--o{ exploration_events : logs
    conversation_sessions ||--o{ conversation_messages : contains

    users {
        uuid id PK
        varchar email
        varchar password_hash
        timestamptz created_at
        timestamptz updated_at
        timestamptz last_sync_at
    }

    concepts {
        uuid id PK
        uuid user_id FK
        varchar client_id
        varchar term
        text selected_text
        varchar category
        varchar understanding_level
        boolean is_saved
        text notes
        int explore_count
        timestamptz first_explored_at
        timestamptz last_explored_at
    }

    explanations {
        uuid id PK
        uuid concept_id FK
        varchar mode
        varchar title
        text summary
        jsonb key_points
        jsonb code_example
        text deep_dive
    }

    concept_relations {
        uuid id PK
        uuid user_id FK
        uuid from_concept_id FK
        varchar to_term
        varchar relation_type
        varchar label
    }

    exploration_events {
        uuid id PK
        uuid user_id FK
        uuid concept_id FK
        varchar trigger_source
        varchar mode
        timestamptz explored_at
    }
```

