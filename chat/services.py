"""
chat/services.py - End-to-end query orchestration pipeline.
"""
from django.utils import timezone
from .models import Conversation, Message
from classification.flow import classify_product
from classification.routing import get_applicable_regimes, get_tkdl_pointer, get_abs_checklist
from rag.retriever import retrieve_chunks
from rag.abstention import evaluate_abstention
from rag.generator import generate_rag_response


def process_user_query(
    query: str,
    conversation_id: str | None = None,
    jurisdiction: str = "IN",
    user_category_override: str | None = None,
) -> dict:
    query = query.strip()
    if not query:
        return {"error": "Query cannot be empty.", "is_abstained": True}

    conversation = None
    if conversation_id:
        conversation = Conversation.objects.filter(id=conversation_id).first()
    if not conversation:
        conversation = Conversation.objects.create()

    if user_category_override:
        category_info = {
            "category": user_category_override,
            "description": f"Selected regime: {user_category_override}",
            "confidence": 1.0,
            "reason": "Explicit category selection.",
        }
    else:
        category_info = classify_product(query)

    assumed_category = category_info["category"]
    regimes = get_applicable_regimes(assumed_category, jurisdiction=jurisdiction)
    tkdl_info = get_tkdl_pointer(assumed_category)
    abs_checklist = get_abs_checklist(assumed_category)

    retrieved_chunks = retrieve_chunks(
        query=query,
        regimes=regimes,
        jurisdiction=jurisdiction,
        top_k=6,
        as_of_date=timezone.now().date(),
    )

    abstention = evaluate_abstention(query, retrieved_chunks)
    if abstention["should_abstain"]:
        msg = Message.objects.create(
            conversation=conversation,
            query=query,
            assumed_category=assumed_category,
            answer=abstention["reason"],
            confidence="LOW",
            cited_chunk_ids=[],
            is_abstained=True,
            abstention_reason=abstention["reason"],
        )
        return {
            "conversation_id": str(conversation.id),
            "message_id": msg.id,
            "query": query,
            "jurisdiction": jurisdiction,
            "assumed_category": assumed_category,
            "category_description": category_info["description"],
            "is_abstained": True,
            "abstention_reason": abstention["reason"],
            "facilitator_link": abstention["facilitator_link"],
            "confidence": "LOW",
            "answer": abstention["reason"],
            "citations": [],
            "tkdl_info": tkdl_info,
            "abs_checklist": abs_checklist,
            "disclaimer": "Information, not legal advice.",
        }

    rag_output = generate_rag_response(
        query=query,
        chunks=retrieved_chunks,
        assumed_category=assumed_category,
        jurisdiction=jurisdiction,
    )

    citations_data = [
        {
            "index": idx,
            "chunk_id": c["chunk_id"],
            "title": c["title"],
            "regime": c["regime"],
            "jurisdiction": c["jurisdiction"],
            "section_ref": c["section_ref"],
            "page": c["page"],
            "effective_from": c["effective_from"],
            "effective_to": c["effective_to"],
            "source_url": c["source_url"],
            "score": c["score"],
            "snippet": c["text"][:220] + "..." if len(c["text"]) > 220 else c["text"],
            "full_text": c["text"],
        }
        for idx, c in enumerate(retrieved_chunks, 1)
    ]

    msg = Message.objects.create(
        conversation=conversation,
        query=query,
        assumed_category=assumed_category,
        answer=rag_output["answer"],
        confidence=rag_output["confidence"],
        cited_chunk_ids=rag_output["cited_chunk_ids"],
        is_abstained=False,
    )

    return {
        "conversation_id": str(conversation.id),
        "message_id": msg.id,
        "query": query,
        "jurisdiction": jurisdiction,
        "assumed_category": assumed_category,
        "category_description": category_info["description"],
        "is_abstained": False,
        "abstention_reason": "",
        "facilitator_link": "",
        "confidence": rag_output["confidence"],
        "top_score": rag_output["top_score"],
        "answer": rag_output["answer"],
        "citations": citations_data,
        "tkdl_info": tkdl_info,
        "abs_checklist": abs_checklist,
        "disclaimer": "Information, not legal advice.",
    }
