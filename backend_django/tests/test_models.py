"""
Tests for PostgreSQL Models & Relational Integrity
"""
import pytest
from django.db import IntegrityError
from apps.knowledge.models import (
    CurioUser,
    Concept,
    Explanation,
    ConceptRelation,
    ExplorationEvent,
    UnderstandingStatus,
    RelationshipType,
)

@pytest.mark.django_db
def test_user_and_concept_lifecycle():
    """Verify user and concept creation with relational constraints."""
    user = CurioUser.objects.create(
        email="test@curio.local",
    )
    assert user.id is not None

    concept = Concept.objects.create(
        user=user,
        client_id="concept_101",
        term="Python Iterators",
        selected_text="An object representing a stream of data returning elements one at a time.",
        category="Python",
        understanding_level=UnderstandingStatus.REVIEWING,
        notes="Important for generator functions",
    )
    assert concept.id is not None
    assert concept.understanding_level == UnderstandingStatus.REVIEWING
    assert concept.category == "Python"

    # Explanation attached to concept
    explanation = Explanation.objects.create(
        concept=concept,
        mode="intermediate",
        title="Python Iterators",
        summary="Implements __iter__() and __next__().",
        key_points=["Stateful traversal", "StopIteration on finish"],
        code_example={"language": "python", "code": "it = iter([1, 2])"},
    )
    assert explanation.id is not None
    assert concept.explanations.count() == 1

    # Relation attached to user and concept
    relation = ConceptRelation.objects.create(
        user=user,
        from_concept=concept,
        to_term="Generators",
        relation_type=RelationshipType.USED_WITH,
        label="Iterators power generators",
    )
    assert relation.id is not None

    # Event attached to user and concept
    event = ExplorationEvent.objects.create(
        user=user,
        concept=concept,
        trigger_source="shortcut",
        mode="intermediate",
    )
    assert event.id is not None

    # Cascade deletion test: deleting user removes concepts, explanations, relations, and events
    user_id = user.id
    user.delete()
    assert Concept.objects.filter(id=concept.id).count() == 0
    assert Explanation.objects.filter(id=explanation.id).count() == 0
    assert ConceptRelation.objects.filter(id=relation.id).count() == 0
    assert ExplorationEvent.objects.filter(id=event.id).count() == 0

@pytest.mark.django_db
def test_unique_user_concept_constraint():
    """Verify duplicate client_id for the same user violates unique constraint."""
    user = CurioUser.objects.create(email="unique_test@curio.local")
    Concept.objects.create(
        user=user,
        client_id="c_dup_1",
        term="Generators",
        selected_text="Generator expressions in Python",
    )

    with pytest.raises(IntegrityError):
        Concept.objects.create(
            user=user,
            client_id="c_dup_1",
            term="Generators Duplicate",
            selected_text="Duplicate client_id",
        )
