# Working Style

1. **Concise & direct:** Keep code, docs, and explanations clean with zero filler.
2. **Logic in modules, not views:** Views stay thin; business logic lives in `rag/`, `classification/`, `documents/`, and `chat/services.py`.
3. **No unapproved dependencies:** Stick to Django 5, SQLite, PyMuPDF, NumPy, scikit-learn, and vanilla JS.
4. **Definition of done:** Feature works end-to-end, passes `pytest`, and follows `docs/DESIGN.md`.
5. **Core file headers:** Keep a concise 2-line comment at the top of `rag/retriever.py`, `rag/abstention.py`, `classification/flow.py`, and `documents/ingest.py`.
6. **Report format:** Summarize changes using Done / Files changed / Tests / Blockers / Next.
