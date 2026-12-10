# AGENTS.md: IP-SHAKTI

Read `docs/WORKFLOW.md`, `docs/PLAN.md`, and `docs/DESIGN.md` before making changes.

## Core Rules
- Answers rely ONLY on retrieved SQLite chunks. Every claim cites `[n]`; weak or out-of-scope queries trigger abstention.
- Keep business logic in `documents/`, `rag/`, `classification/`, and `chat/services.py` — views only handle HTTP request/response.
- Keep the stack simple: Django 5, SQLite, Django templates, vanilla JS, PyMuPDF, NumPy.
- UI follows `docs/DESIGN.md`: Black (`#0A0A0A`), White (`#FFFFFF`), and Accent Green (`#16A34A`), fast responses, calm Ask page.
- Always show: "Information, not legal advice."
