"""
Tests for Jurisdiction Isolation: verifies IN vs INTL toggle never mixes jurisdictions.
"""
import pytest
from rag.retriever import retrieve_chunks
from chat.services import process_user_query

@pytest.mark.django_db
def test_domestic_jurisdiction_isolation():
    """Verify domestic queries (IN) NEVER retrieve international documents."""
    results_in = retrieve_chunks(
        "biodiversity traditional knowledge treaty and access benefit sharing",
        jurisdiction="IN",
        top_k=6
    )
    for r in results_in:
        assert r['jurisdiction'] == 'IN', f"Found non-domestic chunk in domestic query: {r['title']} ({r['jurisdiction']})"

@pytest.mark.django_db
def test_international_jurisdiction_retrieval():
    """Verify international queries (INTL) retrieve international treaties."""
    results_intl = retrieve_chunks(
        "WIPO treaty country of origin genetic resources disclosure",
        jurisdiction="INTL",
        top_k=6
    )
    assert len(results_intl) > 0
    assert any(r['jurisdiction'] == 'INTL' for r in results_intl)
    assert any('WIPO' in r['title'] or 'CBD' in r['title'] for r in results_intl)

@pytest.mark.django_db
def test_end_to_end_jurisdiction_toggle():
    """Verify chat service respects jurisdiction toggle."""
    res_domestic = process_user_query(
        "Can a classical churna from a First Schedule text be patented?",
        jurisdiction="IN"
    )
    for c in res_domestic['citations']:
        assert c['jurisdiction'] == 'IN'

    res_intl = process_user_query(
        "What are the international disclosure requirements under WIPO 2024 treaty?",
        jurisdiction="INTL"
    )
    assert res_intl['is_abstained'] is False
    assert any(c['jurisdiction'] == 'INTL' for c in res_intl['citations'])
