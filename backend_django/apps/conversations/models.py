"""
Curio Conversations — ORM Models for Multi-Turn History Persistence
"""
import uuid
from django.db import models
from apps.knowledge.models import CurioUser

class ConversationSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        CurioUser,
        on_delete=models.CASCADE,
        related_name='conversation_sessions',
        null=True,
        blank=True,
        db_column='user_id',
    )
    session_id = models.CharField(max_length=128, unique=True, db_index=True)
    selected_text = models.TextField()
    surrounding_context = models.TextField(blank=True, default='')
    explanation_level = models.CharField(max_length=32, default='intermediate')
    provider = models.CharField(max_length=64, default='gemini')
    summary = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversation_sessions'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.session_id} - {self.selected_text[:30]}"

class ConversationMessage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        ConversationSession,
        on_delete=models.CASCADE,
        related_name='messages',
        db_column='session_id_fk',
    )
    role = models.CharField(max_length=16, choices=[('user', 'User'), ('assistant', 'Assistant')])
    content = models.TextField()
    status = models.CharField(max_length=32, default='completed')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'conversation_messages'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:30]}"

