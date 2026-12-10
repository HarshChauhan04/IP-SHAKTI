"""
Stage 0 verification tests: Brand shell, routes, and removal of lime wipe-out.
"""
import pytest
from django.conf import settings
from django.test import Client


@pytest.mark.django_db
def test_stage0_installed_apps():
    for app in ["documents", "rag", "classification", "chat", "library"]:
        assert app in settings.INSTALLED_APPS


@pytest.mark.django_db
def test_stage0_routes_render():
    client = Client()
    for route in ["/", "/ask/", "/classify/", "/library/", "/evaluate/", "/about/"]:
        response = client.get(route)
        assert response.status_code == 200, f"Route {route} returned {response.status_code}"
        content = response.content.decode("utf-8")

        assert "tokens.css" in content
        assert "base.css" in content
        assert "components.css" in content
        assert "Information, not legal advice." in content
        assert 'id="navPanel"' in content
        assert 'id="openNavBtn"' in content

        # Verify lime wipe-out has been removed
        assert 'id="pageWipe"' not in content
        assert "transitions.js" not in content


@pytest.mark.django_db
def test_team_section_renders():
    client = Client()
    for route in ["/", "/about/"]:
        content = client.get(route).content.decode("utf-8")
        assert "Anvesha" in content
        assert "Harsh" in content
        assert "/static/images/anvesha.jpg" in content
        assert "/static/images/harsh.jpg" in content
