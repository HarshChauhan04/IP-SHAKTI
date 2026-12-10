"""
config/urls.py - Root URL routing for IP-SHAKTI.
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from documents.models import Document, Chunk


def home_view(request):
    return render(request, "home.html", {
        "doc_count": Document.objects.count(),
        "chunk_count": Chunk.objects.count(),
    })


def about_view(request):
    return render(request, "about.html", {
        "doc_count": Document.objects.count(),
        "chunk_count": Chunk.objects.count(),
    })


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home_view, name="home"),
    path("about/", about_view, name="about"),
    path("", include("chat.urls")),
    path("", include("classification.urls")),
    path("", include("library.urls")),
]
