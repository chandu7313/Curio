"""
Curio Settings — User Settings & Preferences ORM Models
"""
import uuid
from django.db import models
from apps.knowledge.models import CurioUser

class UserSettings(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        CurioUser,
        on_delete=models.CASCADE,
        related_name='settings',
        db_column='user_id'
    )
    default_level = models.CharField(max_length=32, default='intermediate')
    default_provider = models.CharField(max_length=32, default='gemini')
    theme = models.CharField(max_length=32, default='system')
    auto_sync = models.BooleanField(default=True)
    custom_prompt_instructions = models.TextField(blank=True, default='')
    preferences_json = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_settings'

    def __str__(self):
        return f"Settings for user {self.user_id}"

