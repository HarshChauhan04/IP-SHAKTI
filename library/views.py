"""
library/views.py - Serves the curated statute library and effective-date timeline.
"""
from django.shortcuts import render
from documents.models import Document


def library_index(request):
    documents = list(Document.objects.prefetch_related("chunks").all().order_by("effective_from"))
    return render(request, "library/index.html", {
        "documents": documents,
        "national_count": sum(1 for d in documents if d.jurisdiction == "IN"),
        "intl_count": sum(1 for d in documents if d.jurisdiction == "INTL"),
    })
