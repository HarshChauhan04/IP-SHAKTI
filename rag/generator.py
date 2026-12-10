"""
rag/generator.py - Computes confidence badges, extracts cited chunk IDs, and injects clickable [n] chips.
"""
import re
from .llm_client import generate_grounded_answer


def calculate_confidence(top_score: float) -> str:
    if top_score >= 0.50:
        return "HIGH"
    if top_score >= 0.35:
        return "MEDIUM"
    return "LOW"


def extract_cited_chunk_indices(text: str) -> list[int]:
    seen = []
    for match in re.findall(r"\[(\d+)\]", text):
        val = int(match)
        if val not in seen:
            seen.append(val)
    return sorted(seen)


def enrich_answer_with_citation_chips(answer_text: str, chunks: list[dict]) -> str:
    def replace_tag(match):
        idx = int(match.group(1))
        pos = idx - 1
        if 0 <= pos < len(chunks):
            c = chunks[pos]
            title = c.get("title", "").replace('"', "&quot;")
            regime = c.get("regime", "").replace('"', "&quot;")
            section = c.get("section_ref", "").replace('"', "&quot;")
            page = str(c.get("page", "1"))
            effective = f"{c.get('effective_from', '')} to {c.get('effective_to', 'Active')}"
            source = c.get("source_url", "#")
            raw_text = c.get("text", "").replace('"', "&quot;").replace("\n", " ")

            return (
                f'<button type="button" class="citation-chip" '
                f'data-title="{title}" data-regime="{regime}" data-section="{section}" '
                f'data-page="{page}" data-effective="{effective}" data-source="{source}" '
                f'data-text="{raw_text}" aria-label="View citation [{idx}]">[{idx}]</button>'
            )
        return match.group(0)

    return re.sub(r"\[(\d+)\]", replace_tag, answer_text)


def generate_rag_response(
    query: str,
    chunks: list[dict],
    assumed_category: str,
    jurisdiction: str = "IN",
) -> dict:
    if not chunks:
        return {
            "answer": "No statutory chunks available to generate an answer. Information, not legal advice.",
            "confidence": "LOW",
            "cited_chunk_ids": [],
            "raw_answer": "",
            "top_score": 0.0,
        }

    top_score = chunks[0].get("score", 0.0)
    confidence = calculate_confidence(top_score)
    raw_answer = generate_grounded_answer(query, chunks, assumed_category, jurisdiction=jurisdiction)

    if "Information, not legal advice." not in raw_answer:
        raw_answer += "\n\n*Information, not legal advice.*"

    cited_indices = extract_cited_chunk_indices(raw_answer)
    cited_chunk_ids = [
        chunks[i - 1]["chunk_id"] for i in cited_indices if 0 <= i - 1 < len(chunks)
    ]

    return {
        "answer": enrich_answer_with_citation_chips(raw_answer, chunks),
        "raw_answer": raw_answer,
        "confidence": confidence,
        "cited_chunk_ids": cited_chunk_ids,
        "top_score": top_score,
    }
