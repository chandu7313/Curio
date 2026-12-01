"""
Curio Knowledge Vault — PostgreSQL ORM Models
Maps 1:1 to Curio schema.sql tables and PostgreSQL relational constraints.
"""
import uuid
from django.db import models

class UnderstandingStatus(models.TextChoices):
    NEED_EXPLANATION = 'need_explanation', 'Need Explanation'
    REVIEWING = 'reviewing', 'Reviewing'
    UNDERSTOOD = 'understood', 'Understood'

class RelationshipType(models.TextChoices):
    PREREQUISITE = 'prerequisite', 'Prerequisite'
    USED_WITH = 'used_with', 'Used With'
    ALTERNATIVE = 'alternative', 'Alternative'
    SUBCONCEPT = 'subconcept', 'Subconcept'
    PARADIGM = 'paradigm', 'Paradigm'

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

    def __str__(self):
        return self.email or str(self.id)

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

    def __str__(self):
        return f"{self.term} ({self.understanding_level})"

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

    def __str__(self):
        return f"{self.concept.term} [{self.mode}]"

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

    def __str__(self):
        return f"{self.from_concept.term if self.from_concept else '?'} -> {self.relation_type} -> {self.to_term}"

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

    def __str__(self):
        return f"Event {self.trigger_source} for {self.concept.term if self.concept else 'Unknown'}"
