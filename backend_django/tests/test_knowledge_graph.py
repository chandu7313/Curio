"""
Tests for Curio Knowledge Graph, Semantic Relations & Concept Analysis
"""
import pytest
from rest_framework import status
from apps.knowledge.services.knowledge_graph import (
    infer_concept_category,
    get_related_concepts,
    validate_relationship,
    get_curated_recommendations,
    normalize_relation_type,
)

def test_infer_concept_category():
    """Verify accurate heuristic category inference across languages."""
    assert infer_concept_category("Python Iterables") == "Python"
    assert infer_concept_category("useEffect hook") == "React"
    assert infer_concept_category("Promise.all", language="javascript") == "JavaScript"
    assert infer_concept_category("CAP Theorem") == "Architecture"
    assert infer_concept_category("Big-O Notation") == "Algorithms"
    assert infer_concept_category("Content Security Policy") == "Security"
    assert infer_concept_category("Shadow DOM") == "Web Standards"
    assert infer_concept_category("Random Concept") == "General"

def test_get_related_concepts():
    """Verify curated knowledge relations for core concepts."""
    iter_rels = get_related_concepts("iterators")
    assert len(iter_rels) > 0
    assert any(r['term'] == 'Iterables' for r in iter_rels)

    # Dynamic fallback relations
    dyn_rels = get_related_concepts("CustomHookComponent")
    assert len(dyn_rels) >= 3

def test_validate_relationship():
    """Verify relationship validator blocks self-loops and invalid types."""
    # Valid
    assert validate_relationship("Iterables", "Iterators", "prerequisite")['valid'] is True

    # Self-referential loop
    assert validate_relationship("Iterators", "iterators", "related")['valid'] is False

    # Invalid type
    assert validate_relationship("A", "B", "invalid_type")['valid'] is False

def test_get_curated_recommendations():
    """Verify 3-4 bounded recommendations generated for next steps."""
    recs = get_curated_recommendations("generator")
    assert 1 <= len(recs) <= 4
    for r in recs:
        assert 'term' in r
        assert 'action' in r
        assert 'reason' in r

def test_analyze_concept_api(api_client):
    """Verify POST /api/v1/learning/analyze-concept returns valid relations."""
    payload = {
        "term": "Iterators",
        "context": "Python iterators implement the iterator protocol.",
        "category": "Python"
    }
    response = api_client.post('/api/v1/learning/analyze-concept', payload, format='json')
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data['success'] is True
    assert data['data']['term'] == 'Iterators'
    assert data['data']['category'] == 'Python'
    assert len(data['data']['relationships']) > 0
    assert len(data['data']['recommendations']) > 0

