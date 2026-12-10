# rag/abstention.py - Evaluates retrieval confidence and enforces safe abstention.
# Rejects out-of-scope queries and weak matches so IP-SHAKTI never fabricates legal advice.

import re

CONFIDENCE_THRESHOLD = 0.28

OUT_OF_SCOPE_PATTERNS = [
    r"\bcalifornia\b",
    r"\bsoftware copyright\b",
    r"\bbitcoin\b|\bcrypto\b",
    r"\breal estate\b",
    r"\bdivorce law\b",
    r"\btraffic violation\b",
    r"\buspto software\b",
    r"\bquantum computing\b",
]


def check_out_of_scope(query: str) -> bool:
    return any(re.search(p, query, re.IGNORECASE) for p in OUT_OF_SCOPE_PATTERNS)


def evaluate_abstention(query: str, retrieved_chunks: list[dict], threshold: float = CONFIDENCE_THRESHOLD) -> dict:
    if check_out_of_scope(query):
        return {
            "should_abstain": True,
            "reason": "Query falls outside the statutory scope of Ayurveda, Siddha, Unani (ASU) IP and regulatory regimes.",
            "top_score": 0.0,
            "facilitator_link": "/about/#facilitator",
        }

    if not retrieved_chunks:
        return {
            "should_abstain": True,
            "reason": "No matching statutory chunks were found in the ingested corpus.",
            "top_score": 0.0,
            "facilitator_link": "/about/#facilitator",
        }

    top_score = retrieved_chunks[0].get("score", 0.0)
    if top_score < threshold:
        return {
            "should_abstain": True,
            "reason": f"Retrieval confidence ({top_score:.2f}) is below the required threshold ({threshold:.2f}). IP-SHAKTI abstains to prevent ungrounded answers.",
            "top_score": top_score,
            "facilitator_link": "/about/#facilitator",
        }

    return {
        "should_abstain": False,
        "reason": "",
        "top_score": top_score,
        "facilitator_link": "",
    }
