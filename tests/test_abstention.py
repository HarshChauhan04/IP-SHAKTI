"""
Tests for safe abstention when out of scope or low retrieval confidence.
"""
import pytest
from rag.abstention import evaluate_abstention, check_out_of_scope
from chat.services import process_user_query

def test_out_of_scope_detection():
    """Verify explicit out-of-scope triggers are caught."""
    assert check_out_of_scope("How to file California software copyright?") is True
    assert check_out_of_scope("What is the bitcoin mining difficulty?") is True
    assert check_out_of_scope("Can a classical churna be patented?") is False

def test_evaluate_abstention_on_empty_chunks():
    """Verify abstention is triggered when no chunks are found."""
    result = evaluate_abstention("valid query", [])
    assert result['should_abstain'] is True
    assert 'No matching statutory chunks' in result['reason']

def test_evaluate_abstention_on_low_score():
    """Verify abstention is triggered when top score is below threshold."""
    low_chunks = [{'score': 0.12, 'title': 'Some Doc', 'text': 'text'}]
    result = evaluate_abstention("unrelated query", low_chunks, threshold=0.28)
    assert result['should_abstain'] is True
    assert 'below the required threshold' in result['reason']

@pytest.mark.django_db
def test_end_to_end_abstention():
    """Verify chat service correctly abstains on out-of-scope query."""
    res = process_user_query("How do I register a software copyright in California?")
    assert res['is_abstained'] is True
    assert 'facilitat' in res['facilitator_link']
    assert res['citations'] == []

@pytest.mark.django_db
def test_end_to_end_cited_answer():
    """Verify chat service generates source-cited answer for classical churna query."""
    res = process_user_query("Can a classical churna from a First Schedule text be patented?")
    assert res['is_abstained'] is False
    assert res['assumed_category'] == 'CLASSICAL'
    assert len(res['citations']) > 0
    assert 'Information, not legal advice.' in res['answer']
    assert ('[1]' in res['answer'] or '[2]' in res['answer'] or 'citation-chip' in res['answer'])
