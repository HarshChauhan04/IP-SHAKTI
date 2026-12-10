"""
rag/embedder.py - Generates L2-normalized 256-dim n-gram embeddings for statutory text and queries.
"""
import re
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

EMBEDDING_DIM = 256

_vectorizer = HashingVectorizer(
    n_features=EMBEDDING_DIM,
    ngram_range=(1, 3),
    alternate_sign=False,
    norm=None,
)


def normalize_text(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip().lower()


def embed_text(text: str) -> list[float]:
    cleaned = normalize_text(text)
    if not cleaned:
        return [0.0] * EMBEDDING_DIM

    raw_vec = _vectorizer.transform([cleaned]).toarray()[0]
    norm = np.linalg.norm(raw_vec)
    norm_vec = (raw_vec / norm) if norm > 0 else raw_vec
    return [round(float(v), 6) for v in norm_vec]


def embed_batch(texts: list[str]) -> list[list[float]]:
    return [embed_text(t) for t in texts]


def cosine_similarity(vec_a: list[float] | np.ndarray, vec_b: list[float] | np.ndarray) -> float:
    a = np.asarray(vec_a, dtype=np.float32)
    b = np.asarray(vec_b, dtype=np.float32)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))
