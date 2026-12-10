# documents/ingest.py - Ingests Ayush statutory PDFs into section-level Chunk records.
# Extracts text via PyMuPDF, detects section boundaries, and stores L2-normalized embeddings.

import re
import pymupdf
from datetime import date
from django.db import transaction
from .models import Document, Chunk
from rag.embedder import embed_text

SECTION_REGEX = re.compile(
    r'(?:Section\s+([0-9]+[a-zA-Z]*(?:\([a-zA-Z0-9]+\))*)|'
    r'Rule\s+([0-9]+[a-zA-Z]*)|'
    r'(First\s+Schedule)|'
    r'(Second\s+Schedule)|'
    r'Schedule\s+[A-Z0-9]+|'
    r'Article\s+([0-9]+))',
    re.IGNORECASE,
)


def extract_section_ref(text: str, default_ref: str = "General Provision") -> str:
    if re.search(r'Section\s+3\b', text, re.IGNORECASE) and re.search(r'\(p\)', text, re.IGNORECASE):
        return "Section 3(p)"
    match = SECTION_REGEX.search(text)
    if match:
        return re.sub(r'\s+', ' ', match.group(0).strip())
    return default_ref


def chunk_text(text: str, max_words: int = 300, overlap_words: int = 50) -> list[str]:
    words = text.split()
    if len(words) <= max_words:
        return [text.strip()] if text.strip() else []

    chunks = []
    start = 0
    step = max(1, max_words - overlap_words)
    while start < len(words):
        end = min(start + max_words, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start += step
    return chunks


def ingest_pdf_file(
    file_path: str,
    title: str,
    regime: str,
    effective_from: date,
    effective_to: date | None = None,
    jurisdiction: str = "IN",
    source_url: str = "",
) -> Document:
    with pymupdf.open(file_path) as doc:
        with transaction.atomic():
            document, _ = Document.objects.update_or_create(
                title=title,
                defaults={
                    "regime": regime,
                    "jurisdiction": jurisdiction,
                    "effective_from": effective_from,
                    "effective_to": effective_to,
                    "source_url": source_url,
                },
            )
            document.chunks.all().delete()

            chunks_to_create = []
            for page_num in range(len(doc)):
                page_text = doc[page_num].get_text()
                if not page_text or not page_text.strip():
                    continue

                paragraphs = [
                    p.strip()
                    for p in re.split(
                        r"\n\s*\n|\n(?=(?:Section\s+\d|Rule\s+\d|Article\s+\d|Schedule\s+[A-Z]|THE FIRST SCHEDULE|\d+\.\s+[A-Z]|IP India|Trade Marks|PCT Rule|Key Highlights))",
                        page_text,
                    )
                    if p.strip()
                ]
                for para in paragraphs:
                    for sc in chunk_text(para):
                        if len(sc.split()) < 8:
                            continue
                        section_ref = extract_section_ref(sc, default_ref=f"Page {page_num + 1}")
                        chunk_obj = Chunk(
                            document=document,
                            page=page_num + 1,
                            section_ref=section_ref,
                            text=sc,
                        )
                        chunk_obj.set_embedding(embed_text(sc))
                        chunks_to_create.append(chunk_obj)

            Chunk.objects.bulk_create(chunks_to_create)

    from rag.retriever import invalidate_cache
    invalidate_cache()
    return document
