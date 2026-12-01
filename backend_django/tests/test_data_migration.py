"""
Tests for Database Data Export and Idempotent Import Migration
"""
import os
import json
import uuid
import tempfile
import pytest
from django.core.management import call_command
from apps.knowledge.models import (
    CurioUser,
    Concept,
    Explanation,
    ConceptRelation,
    ExplorationEvent,
)
from scripts.export_curio_data import export_data

@pytest.mark.django_db
def test_export_import_roundtrip():
    """Verify exporting database records to JSON and importing them idempotently."""
    # 1. Seed initial data
    user = CurioUser.objects.create(email="migration_test@curio.local")
    concept = Concept.objects.create(
        user=user,
        client_id="c_mig_001",
        term="Migration Concept",
        selected_text="Testing database migration fidelity",
        category="Architecture",
        understanding_level="understood",
    )
    explanation = Explanation.objects.create(
        concept=concept,
        mode="intermediate",
        title="Migration Concept",
        summary="A concept to verify zero data loss.",
    )
    relation = ConceptRelation.objects.create(
        user=user,
        from_concept=concept,
        to_term="Data Integrity",
        relation_type="prerequisite",
        label="Required before migration",
    )
    event = ExplorationEvent.objects.create(
        user=user,
        concept=concept,
        trigger_source="shortcut",
        mode="intermediate",
    )

    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tmp:
        export_file = tmp.name

    try:
        # 2. Run export
        stats = export_data(export_file)
        assert stats['users'] >= 1
        assert stats['concepts'] >= 1
        assert stats['explanations'] >= 1
        assert stats['relations'] >= 1
        assert stats['events'] >= 1

        # Verify JSON file structure
        with open(export_file, 'r', encoding='utf-8') as f:
            exported_json = json.load(f)
        assert 'users' in exported_json
        assert 'concepts' in exported_json
        assert len(exported_json['concepts']) >= 1

        # 3. Test dry-run import (should not change anything or crash)
        call_command('import_curio_data', file=export_file, dry_run=True)

        # 4. Test live idempotent import (should succeed and update existing records)
        call_command('import_curio_data', file=export_file)

        # Verify counts remained exact
        assert Concept.objects.filter(client_id="c_mig_001").count() == 1
        c_fetched = Concept.objects.get(client_id="c_mig_001")
        assert c_fetched.term == "Migration Concept"
        assert c_fetched.explanations.count() == 1
        assert c_fetched.outgoing_relations.count() == 1

    finally:
        if os.path.exists(export_file):
            os.remove(export_file)

