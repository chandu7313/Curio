"""
Curio Knowledge Vault — Sync Service
Idempotent bulk synchronization of local Chrome extension concepts with PostgreSQL.
"""
from datetime import datetime, timezone
from typing import List, Dict, Any
from django.db import transaction
from apps.knowledge.models import Concept, CurioUser, Explanation, ConceptRelation

def sync_user_concepts(user: CurioUser, concepts_data: List[Dict[str, Any]]) -> int:
    """
    Synchronizes client concepts into the database with atomic transaction guarantees.
    Upserts concepts, cached explanations, and relationships.
    """
    synced_count = 0

    with transaction.atomic():
        for item in concepts_data:
            client_id = item['id']
            first_ms = item.get('firstExploredAt')
            last_ms = item.get('lastExploredAt')

            first_dt = (
                datetime.fromtimestamp(float(first_ms) / 1000.0, tz=timezone.utc)
                if first_ms is not None else None
            )
            last_dt = (
                datetime.fromtimestamp(float(last_ms) / 1000.0, tz=timezone.utc)
                if last_ms is not None else None
            )

            concept, _ = Concept.objects.update_or_create(
                user=user,
                client_id=client_id,
                defaults={
                    'term': item['term'],
                    'selected_text': item['selectedText'],
                    'category': item.get('category') or 'General',
                    'understanding_level': item.get('understandingLevel') or 'reviewing',
                    'is_saved': bool(item.get('isSaved', False)),
                    'notes': item.get('notes') or '',
                    'explore_count': int(item.get('exploreCount', 1)),
                    'first_explored_at': first_dt,
                    'last_explored_at': last_dt,
                    'source_url': item.get('sourceUrl') or '',
                    'source_title': item.get('sourceTitle') or '',
                }
            )

            # Sync explanation if attached
            expl_data = item.get('explanation')
            if expl_data and isinstance(expl_data, dict):
                Explanation.objects.update_or_create(
                    concept=concept,
                    mode=expl_data.get('mode') or 'intermediate',
                    defaults={
                        'title': expl_data.get('title') or '',
                        'summary': expl_data.get('summary') or '',
                        'key_points': expl_data.get('keyPoints') or [],
                        'code_example': expl_data.get('codeExample'),
                        'deep_dive': expl_data.get('deepDive'),
                    }
                )

            # Sync relations if attached
            related_list = item.get('relatedConcepts') or []
            if isinstance(related_list, list):
                for rel in related_list:
                    to_term = rel.get('term')
                    rel_type = rel.get('relation') or 'related'
                    label = rel.get('label') or ''
                    if to_term:
                        ConceptRelation.objects.update_or_create(
                            user=user,
                            from_concept=concept,
                            to_term=to_term,
                            defaults={
                                'relation_type': rel_type,
                                'label': label,
                            }
                        )

            synced_count += 1

        user.last_sync_at = datetime.now(timezone.utc)
        user.save(update_fields=['last_sync_at'])

    return synced_count

