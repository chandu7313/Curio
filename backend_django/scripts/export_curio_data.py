#!/usr/bin/env python3
"""
Curio — Data Export Utility (Express / PostgreSQL -> JSON)
Extracts users, concepts, explanations, relations, and events from PostgreSQL
into a structured JSON backup for ingestion into Django.
"""
import os
import sys
import json
import argparse
from datetime import datetime, timezone
from uuid import UUID

# Ensure Django settings can be loaded if run via Django environment
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

class CustomJSONEncoder(json.JSONEncoder):
    """Encodes UUIDs and datetimes to standard JSON strings."""
    def default(self, obj):
        if isinstance(obj, UUID):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def export_data(output_filepath: str, dry_run: bool = False):
    import django
    django.setup()
    from apps.knowledge.models import (
        CurioUser,
        Concept,
        Explanation,
        ConceptRelation,
        ExplorationEvent,
    )

    print("Beginning Curio data export...")

    users_qs = CurioUser.objects.all()
    concepts_qs = Concept.objects.all()
    explanations_qs = Explanation.objects.all()
    relations_qs = ConceptRelation.objects.all()
    events_qs = ExplorationEvent.objects.all()

    stats = {
        'users': users_qs.count(),
        'concepts': concepts_qs.count(),
        'explanations': explanations_qs.count(),
        'relations': relations_qs.count(),
        'events': events_qs.count(),
    }

    print(f"Discovered records in database:")
    for k, v in stats.items():
        print(f"  - {k}: {v}")

    if dry_run:
        print("[DRY RUN] Export completed without writing file.")
        return stats

    data = {
        'exported_at': datetime.now(timezone.utc).isoformat(),
        'version': '1.0',
        'stats': stats,
        'users': [
            {
                'id': str(u.id),
                'email': u.email,
                'password_hash': u.password_hash,
                'created_at': u.created_at.isoformat() if u.created_at else None,
                'updated_at': u.updated_at.isoformat() if u.updated_at else None,
                'last_sync_at': u.last_sync_at.isoformat() if u.last_sync_at else None,
            }
            for u in users_qs
        ],
        'concepts': [
            {
                'id': str(c.id),
                'user_id': str(c.user_id),
                'client_id': c.client_id,
                'term': c.term,
                'selected_text': c.selected_text,
                'category': c.category,
                'understanding_level': c.understanding_level,
                'is_saved': c.is_saved,
                'notes': c.notes,
                'explore_count': c.explore_count,
                'first_explored_at': c.first_explored_at.isoformat() if c.first_explored_at else None,
                'last_explored_at': c.last_explored_at.isoformat() if c.last_explored_at else None,
                'source_url': c.source_url,
                'source_title': c.source_title,
                'created_at': c.created_at.isoformat() if c.created_at else None,
                'updated_at': c.updated_at.isoformat() if c.updated_at else None,
            }
            for c in concepts_qs
        ],
        'explanations': [
            {
                'id': str(e.id),
                'concept_id': str(e.concept_id),
                'mode': e.mode,
                'title': e.title,
                'summary': e.summary,
                'key_points': e.key_points,
                'code_example': e.code_example,
                'deep_dive': e.deep_dive,
                'created_at': e.created_at.isoformat() if e.created_at else None,
            }
            for e in explanations_qs
        ],
        'relations': [
            {
                'id': str(r.id),
                'user_id': str(r.user_id),
                'from_concept_id': str(r.from_concept_id) if r.from_concept_id else None,
                'to_term': r.to_term,
                'relation_type': r.relation_type,
                'label': r.label,
                'created_at': r.created_at.isoformat() if r.created_at else None,
            }
            for r in relations_qs
        ],
        'events': [
            {
                'id': str(ev.id),
                'user_id': str(ev.user_id),
                'concept_id': str(ev.concept_id) if ev.concept_id else None,
                'explored_at': ev.explored_at.isoformat() if ev.explored_at else None,
                'trigger_source': ev.trigger_source,
                'mode': ev.mode,
            }
            for ev in events_qs
        ],
    }

    with open(output_filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, cls=CustomJSONEncoder)

    print(f"Data successfully exported to {output_filepath}")
    return stats

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Export Curio PostgreSQL database to JSON")
    parser.add_argument(
        '--output',
        default='curio_exported_data.json',
        help='Target output JSON file path'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Scan and report record counts without writing to file'
    )
    args = parser.parse_args()
    export_data(args.output, args.dry_run)
