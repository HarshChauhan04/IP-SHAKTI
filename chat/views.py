"""
chat/views.py - HTTP endpoints for Ask, Evaluate, and user feedback.
"""
import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .services import process_user_query
from .models import Feedback, Message
from rag.eval_runner import get_cached_evaluation


def ask_view(request):
    return render(request, "chat/ask.html", {"initial_q": request.GET.get("q", "")})


def evaluate_view(request):
    force_refresh = request.GET.get("refresh") == "1"
    results = get_cached_evaluation(force_refresh=force_refresh)
    return render(request, "chat/evaluate.html", {"results": results})


@require_http_methods(["POST"])
def api_ask(request):
    try:
        body = json.loads(request.body.decode("utf-8"))
    except Exception:
        body = request.POST

    query = body.get("query", body.get("q", "")).strip()
    if not query:
        return JsonResponse({"error": "Query parameter is required."}, status=400)

    result = process_user_query(
        query=query,
        conversation_id=body.get("conversation_id"),
        jurisdiction=body.get("jurisdiction", "IN"),
        user_category_override=body.get("category"),
    )
    return JsonResponse(result)


@require_http_methods(["POST"])
def api_feedback(request):
    try:
        body = json.loads(request.body.decode("utf-8"))
    except Exception:
        body = request.POST

    message_id = body.get("message_id")
    if not message_id:
        return JsonResponse({"error": "message_id is required."}, status=400)

    message = Message.objects.filter(id=message_id).first()
    if not message:
        return JsonResponse({"error": "Message not found."}, status=404)

    fb = Feedback.objects.create(
        message=message,
        is_accurate=bool(body.get("is_accurate", True)),
        notes=body.get("notes", ""),
    )
    return JsonResponse({"status": "success", "feedback_id": fb.id})
