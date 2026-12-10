"""
Tests for benchmark evaluation runner: hit-rate@k, citation accuracy, and abstention rate.
"""
import pytest
from rag.eval_runner import run_evaluation, load_eval_dataset

def test_eval_dataset_integrity():
    """Verify evaluation questions dataset is well-formed with 20 test cases."""
    data = load_eval_dataset()
    assert len(data) >= 15
    out_of_scope = [d for d in data if d.get('expected_abstain', False)]
    assert len(out_of_scope) >= 5
    # Verify demo question presence
    demo = [d for d in data if d.get('id') == 'Q01_DEMO']
    assert len(demo) == 1
    assert "classical churna" in demo[0]['question']

@pytest.mark.django_db
def test_evaluation_metrics_benchmark():
    """
    Run full eval benchmark across 20 test questions:
    - Target Hit-Rate@6 >= 85%
    - Target Abstention Rate == 100%
    - Target Citation Accuracy >= 80%
    """
    results = run_evaluation()
    print(f"\nBenchmark Summary: Hit-rate@6={results['hit_rate_at_k']}%, Citation-acc={results['citation_accuracy']}%, Abstention-rate={results['abstention_rate']}%")

    # Strict compliance assertions
    assert results['abstention_rate'] == 100.0, f"Abstention rate was {results['abstention_rate']}%, expected 100%"
    assert results['passed_all_abstentions'] is True
    assert results['hit_rate_at_k'] >= 85.0, f"Hit-rate was {results['hit_rate_at_k']}%, expected >= 85%"
    assert results['citation_accuracy'] >= 80.0, f"Citation accuracy was {results['citation_accuracy']}%, expected >= 80%"

    # Verify demo question explicitly passed
    demo_res = next((d for d in results['details'] if d['id'] == 'Q01_DEMO'), None)
    assert demo_res is not None
    assert demo_res['passed'] is True
    assert demo_res['hit'] is True
