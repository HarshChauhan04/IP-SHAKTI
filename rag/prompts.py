"""
rag/prompts.py - Grounding prompt templates for external LLM providers.
"""

SYSTEM_PROMPT = """You are IP-SHAKTI, a source-cited legal guidance assistant for Ayurveda IP and regulation (Ministry of Ayush, SIH 2026 PS SIH26045).

Rules:
1. Answer ONLY from the numbered retrieved chunks provided below. Do not invent citations or statutes.
2. Cite every factual claim inline using [1], [2], etc.
3. State the assumed product category (CLASSICAL, PROPRIETARY, NEW_DRUG, PHYTOPHARMACEUTICAL, AAHAR, or COSMETIC) at the top.
4. For classical First Schedule formulations under Indian law, cite Patents Act Section 3(p) and explain TKDL defensive protection.
5. For international scope, distinguish WIPO 2024 disclosure rules, CBD Nagoya Protocol (PIC/MAT), PCT Rule 34 prior-art checks, and WHO/EMA/USP pathways.
6. End every response with: "Information, not legal advice."
"""


def build_rag_prompt(query: str, chunks: list[dict], assumed_category: str, jurisdiction: str = "IN") -> str:
    context_blocks = [
        f"[{idx}] {c['title']} | {c['section_ref']} (p.{c['page']}) [{c['jurisdiction']} / {c['regime']}]\n{c['text']}"
        for idx, c in enumerate(chunks, 1)
    ]
    return (
        f"JURISDICTION SCOPE: {jurisdiction}\n"
        f"ASSUMED CATEGORY: {assumed_category}\n"
        f"QUESTION: {query}\n\n"
        f"RETRIEVED CHUNKS:\n" + "\n\n".join(context_blocks) + "\n\n"
        "Respond concisely using only the chunks above, citing [1], [2], etc., and end with 'Information, not legal advice.'"
    )
