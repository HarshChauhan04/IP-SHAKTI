"""
rag/eval_runner.py - Benchmark evaluation runner with cached results for fast dashboard loading.
"""
import json
from pathlib import Path
from django.conf import settings
from chat.services import process_user_query
from documents.models import Chunk

_EVAL_CACHE = {"signature": None, "results": None}


def load_eval_dataset(file_path: Path | str | None = None) -> list[dict]:
    if file_path is None:
        file_path = getattr(settings, "DATA_DIR", Path(__file__).resolve().parent.parent / "data") / "eval_questions.json"
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_evaluation(dataset: list[dict] | None = None) -> dict:
    if dataset is None:
        dataset = load_eval_dataset()

    in_scope_count = 0
    in_scope_hits = 0
    correct_citations = 0
    out_of_scope_count = 0
    out_of_scope_abstained = 0
    detailed_results = []

    for item in dataset:
        qid = item["id"]
        question = item["question"]
        jurisdiction = item.get("jurisdiction", "IN")
        expected_doc = item.get("expected_document_substr", "").lower()
        expected_sec = item.get("expected_section", "").lower()
        expected_abstain = item.get("expected_abstain", False)

        resp = process_user_query(question, jurisdiction=jurisdiction)
        is_abstained = resp["is_abstained"]

        if expected_abstain:
            out_of_scope_count += 1
            passed = is_abstained
            if passed:
                out_of_scope_abstained += 1
            detailed_results.append({
                "id": qid,
                "question": question,
                "type": "OUT_OF_SCOPE",
                "jurisdiction": jurisdiction,
                "assumed_category": "OUT_OF_SCOPE",
                "expected_citation": "Abstain",
                "passed": passed,
                "status_label": "ABSTAINED" if passed else "FAILED",
            })
        else:
            in_scope_count += 1
            citations = resp.get("citations", [])
            retrieved_titles = [c["title"].lower() for c in citations]
            retrieved_sections = [c["section_ref"].lower() for c in citations]
            answer_text = resp.get("answer", "").lower()

            hit = any(expected_doc in t for t in retrieved_titles) if expected_doc else True
            if hit:
                in_scope_hits += 1

            sec_cited = any(expected_sec in s for s in retrieved_sections) or (expected_sec in answer_text) if expected_sec else True
            citation_ok = hit and sec_cited and not is_abstained
            if citation_ok:
                correct_citations += 1

            detailed_results.append({
                "id": qid,
                "question": question,
                "type": "IN_SCOPE",
                "jurisdiction": jurisdiction,
                "assumed_category": resp.get("assumed_category", ""),
                "confidence": resp.get("confidence", ""),
                "expected_citation": f"{item.get('expected_document_substr', '')} // {item.get('expected_section', '')}",
                "hit": hit,
                "citation_ok": citation_ok,
                "passed": hit and not is_abstained,
                "status_label": "PASSED" if (hit and not is_abstained) else "MISSED",
            })

    hit_rate = (in_scope_hits / in_scope_count) if in_scope_count else 1.0
    citation_accuracy = (correct_citations / in_scope_count) if in_scope_count else 1.0
    abstention_rate = (out_of_scope_abstained / out_of_scope_count) if out_of_scope_count else 1.0

    return {
        "total_evaluated": len(dataset),
        "in_scope_count": in_scope_count,
        "out_of_scope_count": out_of_scope_count,
        "hit_rate_at_k": round(hit_rate * 100, 1),
        "citation_accuracy": round(citation_accuracy * 100, 1),
        "abstention_rate": round(abstention_rate * 100, 1),
        "passed_all_abstentions": out_of_scope_abstained == out_of_scope_count,
        "details": detailed_results,
    }


def get_cached_evaluation(force_refresh: bool = False) -> dict:
    sig = Chunk.objects.count()
    if not force_refresh and _EVAL_CACHE["signature"] == sig and _EVAL_CACHE["results"] is not None:
        return _EVAL_CACHE["results"]

    results = run_evaluation()
    _EVAL_CACHE["signature"] = sig
    _EVAL_CACHE["results"] = results
    return results
