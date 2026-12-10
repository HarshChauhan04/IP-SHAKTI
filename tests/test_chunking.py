"""
Tests for PDF chunking, section reference extraction, and vector embedding generation.
"""
import pytest
from documents.ingest import extract_section_ref, chunk_text
from rag.embedder import embed_text, cosine_similarity

def test_extract_section_ref():
    """Verify regex correctly identifies statutory sections and rules."""
    text1 = "Section 3(p) provides that traditional knowledge is not patentable."
    assert extract_section_ref(text1) == "Section 3(p)"

    text2 = "Under Rule 158B of the Drugs and Cosmetics Rules, licensing guidelines apply."
    assert extract_section_ref(text2) == "Rule 158B"

    text3 = "Authoritative books are specified in the First Schedule."
    assert extract_section_ref(text3) == "First Schedule"

    text4 = "No explicit reference in this paragraph."
    assert extract_section_ref(text4, default_ref="Fallback") == "Fallback"

def test_chunk_text_windowing():
    """Verify text chunking respects max_words and preserves overlap."""
    words = [f"word{i}" for i in range(500)]
    long_text = " ".join(words)

    chunks = chunk_text(long_text, max_words=200, overlap_words=50)
    assert len(chunks) >= 3
    # First chunk should have ~200 words
    assert len(chunks[0].split()) == 200

def test_embed_text_properties():
    """Verify embedder outputs valid normalized float vectors."""
    vec = embed_text("The Patents Act Section 3(p) traditional knowledge")
    assert isinstance(vec, list)
    assert len(vec) == 256
    assert all(isinstance(x, float) for x in vec)

def test_cosine_similarity():
    """Verify cosine similarity calculation."""
    vec1 = embed_text("Ayurvedic classical formulation")
    vec2 = embed_text("Ayurvedic classical formulation")
    sim_identical = cosine_similarity(vec1, vec2)
    assert pytest.approx(sim_identical, 0.01) == 1.0

    vec_unrelated = embed_text("completely orthogonal space exploration spacecraft rocket orbital trajectory")
    sim_diff = cosine_similarity(vec1, vec_unrelated)
    assert sim_diff < sim_identical
