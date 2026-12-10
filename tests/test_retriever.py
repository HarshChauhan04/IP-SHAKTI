"""
Tests for retriever filtering, date-checking, and ranking.
"""
import pytest
from datetime import date, timedelta
from django.utils import timezone
from documents.models import Document, Chunk
from rag.retriever import retrieve_chunks
from rag.embedder import embed_text

@pytest.mark.django_db
def test_retriever_returns_relevant_chunks():
    """Verify retriever finds Section 3(p) for classical patent query."""
    results = retrieve_chunks("Can a classical churna from a First Schedule text be patented?", top_k=6)
    assert len(results) > 0

    # Section 3(p) or Patents Act should be in top results
    titles = [r['title'] for r in results]
    sections = [r['section_ref'] for r in results]
    assert any('Patents' in t for t in titles)
    assert any('Section 3(p)' in s or 'First Schedule' in s for s in sections)

@pytest.mark.django_db
def test_retriever_filters_expired_documents():
    """Verify documents whose effective_to has passed are excluded from retrieval."""
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    last_year = today - timedelta(days=365)

    expired_doc = Document.objects.create(
        title="Repealed Ancient Ayurvedic Code 1890",
        regime="DRUGS_COSMETICS",
        jurisdiction="IN",
        effective_from=date(1890, 1, 1),
        effective_to=yesterday,
        source_url=""
    )
    chunk = Chunk.objects.create(
        document=expired_doc,
        page=1,
        section_ref="Section 999",
        text="This repealed clause permitted unregulated manufacturing of classical churna.",
    )
    chunk.set_embedding(embed_text(chunk.text))
    chunk.save()

    # Query for repealed clause
    results = retrieve_chunks("unregulated manufacturing of classical churna", as_of_date=today)
    doc_ids = [r['document_id'] for r in results]
    assert expired_doc.id not in doc_ids, "Expired document was not filtered out!"

@pytest.mark.django_db
def test_retriever_regime_filtering():
    """Verify retriever respects regime routing."""
    results_fssai = retrieve_chunks("dietary food supplement recipe", regimes=['FSSAI_AAHAR'])
    if results_fssai:
        for r in results_fssai:
            assert r['regime'] == 'FSSAI_AAHAR'
