"""
Curio Knowledge Vault — Idempotent Data Import Command
Imports JSON exported data from Curio's Express / PostgreSQL backend into Django ORM.
"""
import json
import uuid
from datetime import datetime, timezone
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.knowledge.models import (
    CurioUser,
    Concept,
    Explanation,
    ConceptRelation,
    ExplorationEvent,
    UnderstandingStatus,
    RelationshipType,
)

def parse_iso_dt(val):
    if not val:
        return None
    try:
        return datetime.fromisoformat(val)
    except Exception:
        return None

class Command(BaseCommand):
    help = "Idempotently import exported Curio JSON data into Django models."

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            required=True,
            help="Path to JSON file containing exported Curio database records."
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help="Simulate import and print diagnostics without persisting changes."
        )

    def handle(self, *args, **options):
        filepath = options['file']
        dry_run = options['dry_run']

        self.stdout.write(self.style.NOTICE(f"Loading export file: {filepath}"))
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as exc:
            raise CommandError(f"Failed to read file: {exc}")

        users_data = data.get('users', [])
        concepts_data = data.get('concepts', [])
        explanations_data = data.get('explanations', [])
        relations_data = data.get('relations', [])
        events_data = data.get('events', [])

        self.stdout.write(
            f"Found: {len(users_data)} users, {len(concepts_data)} concepts, "
            f"{len(explanations_data)} explanations, {len(relations_data)} relations, "
            f"{len(events_data)} events."
        )

        counts = {
            'users_created': 0, 'users_updated': 0,
            'concepts_created': 0, 'concepts_updated': 0,
            'explanations_created': 0, 'explanations_updated': 0,
            'relations_created': 0, 'relations_updated': 0,
            'events_created': 0, 'events_updated': 0,
        }

        try:
            with transaction.atomic():
                # 1. Users
                for u in users_data:
                    u_id = uuid.UUID(u['id'])
                    _, created = CurioUser.objects.update_or_create(
                        id=u_id,
                        defaults={
                            'email': u.get('email'),
                            'password_hash': u.get('password_hash') or '',
                            'last_sync_at': parse_iso_dt(u.get('last_sync_at')),
                        }
                    )
                    if created:
                        counts['users_created'] += 1
                    else:
                        counts['users_updated'] += 1

                # 2. Concepts
                for c in concepts_data:
                    c_id = uuid.UUID(c['id'])
                    u_id = uuid.UUID(c['user_id'])
                    level = c.get('understanding_level') or 'reviewing'
                    if level not in UnderstandingStatus.values:
                        level = 'reviewing'

                    _, created = Concept.objects.update_or_create(
                        id=c_id,
                        defaults={
                            'user_id': u_id,
                            'client_id': c['client_id'],
                            'term': c['term'],
                            'selected_text': c['selected_text'],
                            'category': c.get('category') or 'General',
                            'understanding_level': level,
                            'is_saved': bool(c.get('is_saved', False)),
                            'notes': c.get('notes') or '',
                            'explore_count': int(c.get('explore_count', 1)),
                            'first_explored_at': parse_iso_dt(c.get('first_explored_at')),
                            'last_explored_at': parse_iso_dt(c.get('last_explored_at')),
                            'source_url': c.get('source_url') or '',
                            'source_title': c.get('source_title') or '',
                        }
                    )
                    if created:
                        counts['concepts_created'] += 1
                    else:
                        counts['concepts_updated'] += 1

                # 3. Explanations
                for e in explanations_data:
                    e_id = uuid.UUID(e['id'])
                    c_id = uuid.UUID(e['concept_id'])
                    _, created = Explanation.objects.update_or_create(
                        id=e_id,
                        defaults={
                            'concept_id': c_id,
                            'mode': e.get('mode') or 'intermediate',
                            'title': e.get('title') or '',
                            'summary': e.get('summary') or '',
                            'key_points': e.get('key_points') or [],
                            'code_example': e.get('code_example'),
                            'deep_dive': e.get('deep_dive'),
                        }
                    )
                    if created:
                        counts['explanations_created'] += 1
                    else:
                        counts['explanations_updated'] += 1

                # 4. Relations
                for r in relations_data:
                    r_id = uuid.UUID(r['id'])
                    u_id = uuid.UUID(r['user_id'])
                    fc_id = uuid.UUID(r['from_concept_id']) if r.get('from_concept_id') else None
                    rtype = r.get('relation_type') or 'related'
                    if rtype not in RelationshipType.values:
                        rtype = 'used_with'

                    _, created = ConceptRelation.objects.update_or_create(
                        id=r_id,
                        defaults={
                            'user_id': u_id,
                            'from_concept_id': fc_id,
                            'to_term': r['to_term'],
                            'relation_type': rtype,
                            'label': r.get('label') or '',
                        }
                    )
                    if created:
                        counts['relations_created'] += 1
                    else:
                        counts['relations_updated'] += 1

                # 5. Events
                for ev in events_data:
                    ev_id = uuid.UUID(ev['id'])
                    u_id = uuid.UUID(ev['user_id'])
                    c_id = uuid.UUID(ev['concept_id']) if ev.get('concept_id') else None

                    _, created = ExplorationEvent.objects.update_or_create(
                        id=ev_id,
                        defaults={
                            'user_id': u_id,
                            'concept_id': c_id,
                            'trigger_source': ev.get('trigger_source') or 'shortcut',
                            'mode': ev.get('mode'),
                        }
                    )
                    if created:
                        counts['events_created'] += 1
                    else:
                        counts['events_updated'] += 1

                if dry_run:
                    self.stdout.write(self.style.WARNING("[DRY RUN] Rolling back transaction. No records persisted."))
                    transaction.set_rollback(True)
                else:
                    self.stdout.write(self.style.SUCCESS("Transaction committed successfully."))

        except Exception as exc:
            raise CommandError(f"Import failed during database transaction: {exc}")

        self.stdout.write(self.style.SUCCESS(
            f"Import Summary:\n"
            f"  - Users: {counts['users_created']} created, {counts['users_updated']} updated\n"
            f"  - Concepts: {counts['concepts_created']} created, {counts['concepts_updated']} updated\n"
            f"  - Explanations: {counts['explanations_created']} created, {counts['explanations_updated']} updated\n"
            f"  - Relations: {counts['relations_created']} created, {counts['relations_updated']} updated\n"
            f"  - Events: {counts['events_created']} created, {counts['events_updated']} updated"
        ))
