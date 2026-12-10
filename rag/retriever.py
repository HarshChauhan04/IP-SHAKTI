# rag/retriever.py - Retrieves top statutory chunks via cached NumPy cosine similarity and date filtering.
# Filters expired laws, enforces IN/INTL jurisdiction isolation, and applies statutory keyword boosting.

import numpy as np
from datetime import date
from django.utils import timezone
from documents.models import Chunk, Document
from rag.embedder import embed_text, EMBEDDING_DIM

KEYWORD_BOOSTS = {
    "section 3(p)": 0.30,
    "sec 3(p)": 0.30,
    "3(p)": 0.25,
    "section 3(c)": 0.25,
    "section 3(e)": 0.25,
    "patent": 0.22,
    "patented": 0.22,
    "patentable": 0.22,
    "patenting": 0.22,
    "traditional knowledge": 0.25,
    "first schedule": 0.20,
    "classical": 0.18,
    "churna": 0.18,
    "tkdl": 0.22,
    "nba": 0.18,
    "form": 0.22,
    "form iii": 0.20,
    "section 6": 0.18,
    "biological diversity": 0.15,
    "ayush aahar": 0.20,
    "rule 158": 0.18,
    "schedule t": 0.18,
    "proprietary": 0.15,
    "trademark": 0.20,
    "geographical indication": 0.20,
    "wipo": 0.25,
    "treaty": 0.20,
    "nagoya": 0.22,
    "genetic resources": 0.25,
    "who": 0.18,
    "ema": 0.22,
    "2004/24/ec": 0.25,
    "usp": 0.20,
    "fda": 0.20,
    "botanical": 0.18,
    "pct": 0.20,
}

# In-memory cache holding vectorized chunk embeddings so SQLite isn't deserialized per query
_VECTOR_CACHE = {
    "signature": None,
    "records": [],
    "matrix": None,
}


def invalidate_cache() -> None:
    _VECTOR_CACHE["signature"] = None
    _VECTOR_CACHE["records"] = []
    _VECTOR_CACHE["matrix"] = None


def _get_db_signature() -> tuple:
    chunk_count = Chunk.objects.count()
    doc_count = Document.objects.count()
    max_chunk_id = Chunk.objects.order_by("-id").values_list("id", flat=True).first() or 0
    return (chunk_count, doc_count, max_chunk_id)


def _load_cached_vectors() -> tuple[list[dict], np.ndarray]:
    sig = _get_db_signature()
    if _VECTOR_CACHE["signature"] == sig and _VECTOR_CACHE["matrix"] is not None:
        return _VECTOR_CACHE["records"], _VECTOR_CACHE["matrix"]

    rows = list(Chunk.objects.select_related("document").all().order_by("id"))
    if not rows:
        empty = np.zeros((0, EMBEDDING_DIM), dtype=np.float32)
        _VECTOR_CACHE.update({"signature": sig, "records": [], "matrix": empty})
        return [], empty

    records = []
    vectors = []
    for chunk in rows:
        vec = chunk.get_embedding()
        if not vec or len(vec) != EMBEDDING_DIM:
            vec = [0.0] * EMBEDDING_DIM
        vectors.append(vec)
        records.append({
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "title": chunk.document.title,
            "regime": chunk.document.regime,
            "jurisdiction": chunk.document.jurisdiction,
            "section_ref": chunk.section_ref,
            "page": chunk.page,
            "effective_from": chunk.document.effective_from,
            "effective_to": chunk.document.effective_to,
            "source_url": chunk.document.source_url,
            "text": chunk.text,
        })

    matrix = np.asarray(vectors, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    matrix = matrix / norms

    _VECTOR_CACHE.update({"signature": sig, "records": records, "matrix": matrix})
    return records, matrix


def calculate_keyword_boost(query: str, chunk_text: str, section_ref: str) -> float:
    query_lower = query.lower()
    text_lower = chunk_text.lower()
    ref_lower = section_ref.lower()

    boost = 0.0
    for keyword, weight in KEYWORD_BOOSTS.items():
        if keyword in query_lower:
            if keyword in text_lower or keyword in ref_lower:
                boost += weight
            elif keyword in ("patent", "patented", "patentable", "patenting") and (
                "patent" in text_lower or "patent" in ref_lower
            ):
                boost += weight
    return min(boost, 0.40)


def retrieve_chunks(
    query: str,
    regimes: list[str] | None = None,
    jurisdiction: str = "IN",
    top_k: int = 6,
    as_of_date: date | None = None,
) -> list[dict]:
    target_date = as_of_date or timezone.now().date()
    records, matrix = _load_cached_vectors()
    if not records:
        return []

    def is_valid_record(rec: dict, enforce_regime: bool = True) -> bool:
        if rec["effective_from"] > target_date:
            return False
        if rec["effective_to"] is not None and rec["effective_to"] < target_date:
            return False
        if jurisdiction and rec["jurisdiction"] != jurisdiction:
            return False
        if enforce_regime and regimes and rec["regime"] not in regimes:
            return False
        return True

    candidate_indices = [i for i, rec in enumerate(records) if is_valid_record(rec, enforce_regime=True)]
    if not candidate_indices and regimes:
        # Fallback drops regime restriction only, preserving jurisdiction and effective dates
        candidate_indices = [i for i, rec in enumerate(records) if is_valid_record(rec, enforce_regime=False)]

    if not candidate_indices:
        return []

    query_vec = np.asarray(embed_text(query), dtype=np.float32)
    q_norm = np.linalg.norm(query_vec)
    if q_norm > 0:
        query_vec = query_vec / q_norm

    sub_matrix = matrix[candidate_indices]
    cosine_scores = sub_matrix @ query_vec

    scored_results = []
    for pos, idx in enumerate(candidate_indices):
        rec = records[idx]
        cos_sim = float(cosine_scores[pos])
        kw_boost = calculate_keyword_boost(query, rec["text"], rec["section_ref"])
        final_score = round(min(1.0, cos_sim + kw_boost), 4)

        scored_results.append({
            "chunk_id": rec["chunk_id"],
            "document_id": rec["document_id"],
            "title": rec["title"],
            "regime": rec["regime"],
            "jurisdiction": rec["jurisdiction"],
            "section_ref": rec["section_ref"],
            "page": rec["page"],
            "effective_from": str(rec["effective_from"]),
            "effective_to": str(rec["effective_to"]) if rec["effective_to"] else "Active",
            "source_url": rec["source_url"],
            "text": rec["text"],
            "score": final_score,
            "raw_cosine": round(cos_sim, 4),
        })

    scored_results.sort(key=lambda x: x["score"], reverse=True)
    return scored_results[:top_k]
