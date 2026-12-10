"""
Classification views for IP-SAKTI Sahayak.
Coordinates classification slider and API; business logic lives in classification/flow.py.
"""
import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .flow import classify_product
from .routing import get_applicable_regimes, get_tkdl_pointer, get_abs_checklist
from .models import ClassificationQuery

def slider_view(request):
    """Render the 6-category interactive slider."""
    return render(request, 'classify/slider.html')

@require_http_methods(["POST"])
def api_classify(request):
    """API endpoint to classify a product query into 1 of 6 categories."""
    try:
        body = json.loads(request.body.decode('utf-8'))
    except Exception:
        body = request.POST

    query = body.get('query', body.get('q', '')).strip()
    if not query:
        return JsonResponse({'error': 'query is required.'}, status=400)

    result = classify_product(query)
    category = result['category']
    regimes = get_applicable_regimes(category, jurisdiction=body.get('jurisdiction', 'IN'))
    tkdl = get_tkdl_pointer(category)
    abs_points = get_abs_checklist(category)

    # Audit log to DB
    ClassificationQuery.objects.create(
        query_text=query,
        detected_category=category,
        explanation=result.get('reason', '')
    )

    return JsonResponse({
        'query': query,
        'category': category,
        'description': result['description'],
        'confidence': result['confidence'],
        'reason': result['reason'],
        'applicable_regimes': regimes,
        'tkdl_pointer': tkdl,
        'abs_checklist': abs_points
    })
