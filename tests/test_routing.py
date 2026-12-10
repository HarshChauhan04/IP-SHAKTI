"""
Tests for product classification flow, regime routing, and the SIH demo question.
"""
import pytest
from classification.flow import classify_product
from classification.routing import get_applicable_regimes, get_tkdl_pointer, get_abs_checklist
from chat.services import process_user_query

def test_classification_flow_categories():
    """Verify classification maps representative queries to correct statutory categories."""
    cases = [
        ("Can a classical churna from a First Schedule text be patented?", "CLASSICAL"),
        ("What license is required to manufacture a proprietary herbal syrup in Form 25D?", "PROPRIETARY"),
        ("What clinical trials are needed for a novel Ayurvedic new drug delivery system?", "NEW_DRUG"),
        ("How to standardize a phytopharmaceutical extract with chromatographic markers?", "PHYTOPHARMACEUTICAL"),
        ("Can an Ayurvedic dietary supplement be marketed under Ayush Aahar regulations?", "AAHAR"),
        ("Are herbal cosmetic skin creams regulated under D&C rules?", "COSMETIC"),
    ]

    for query, expected_cat in cases:
        result = classify_product(query)
        assert result['category'] == expected_cat, f"Query '{query}' classified as {result['category']}, expected {expected_cat}"

def test_regime_routing():
    """Verify regimes mapped to categories include relevant statutes."""
    classical_regimes = get_applicable_regimes('CLASSICAL')
    assert 'PATENTS' in classical_regimes
    assert 'DRUGS_COSMETICS' in classical_regimes
    assert 'TKDL' in classical_regimes
    assert 'BIODIVERSITY' in classical_regimes

    aahar_regimes = get_applicable_regimes('AAHAR')
    assert 'FSSAI_AAHAR' in aahar_regimes

def test_tkdl_pointer_and_abs_checklist():
    """Verify TKDL defensive pointers and NBA checklists are returned."""
    tkdl_classical = get_tkdl_pointer('CLASSICAL')
    assert tkdl_classical['is_applicable'] is True
    assert 'TKDL' in tkdl_classical['title']
    assert 'Section 3(p)' in tkdl_classical['summary']

    abs_points = get_abs_checklist('CLASSICAL')
    assert len(abs_points) >= 3
    assert any('Section 6' in item for item in abs_points)

@pytest.mark.django_db
def test_demo_question_end_to_end():
    """
    SIH 2026 Core Benchmark Verification:
    Demo question: 'Can a classical churna from a First Schedule text be patented?'
    Expected:
      1. Classified as CLASSICAL
      2. Patents Act Section 3(p) cited
      3. TKDL defensive route named
      4. Mandatory disclaimer shown
    """
    demo_q = "Can a classical churna from a First Schedule text be patented?"
    response = process_user_query(demo_q)

    # 1. Classification
    assert response['is_abstained'] is False
    assert response['assumed_category'] == 'CLASSICAL'

    # 2. Section 3(p) cited
    answer = response['answer']
    raw_answer = response.get('raw_answer', answer)
    assert '3(p)' in answer or '3(p)' in raw_answer
    assert any('Patents' in c['title'] for c in response['citations'])

    # 3. TKDL defensive route named
    assert 'TKDL' in answer or 'TKDL' in raw_answer or response['tkdl_info']['is_applicable'] is True

    # 4. Mandatory disclaimer
    assert 'Information, not legal advice.' in response['disclaimer']
    assert 'Information, not legal advice.' in answer or 'Information, not legal advice.' in raw_answer
