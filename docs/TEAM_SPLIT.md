# Team Work Division — IP-SHAKTI (SIH 2026, PS SIH26045)

This document divides **IP-SHAKTI** into two clear, independent ownership tracks so **Anvesha** and **Harsh** can each present, demo, and defend their respective components during evaluation.

---

## Part 1 — Anvesha: Frontend Architecture, Dataset Curation & Documentation Track

**Role Title:** *Frontend, Dataset Curation & Documentation*

### Responsibilities
1. **Design System & Visual Identity (`static/css/*`):**
   - Built the high-contrast **Black (`#0A0A0A`), White (`#FFFFFF`), and Accent Green (`#16A34A`)** palette in `static/css/tokens.css`.
   - Engineered flat 1px-border layouts, typography hierarchy (`Bricolage Grotesque`, `Plus Jakarta Sans`, `JetBrains Mono`), and calm reading surfaces in `static/css/base.css` and `static/css/components.css`.
   - Eliminated heavy WebGL/animation bottlenecks and lime wipe-out overlays, keeping GPU-only CSS keyframes in `static/css/motion.css` with `prefers-reduced-motion` support.
2. **Templates & Interactive UI (`templates/*`, `static/js/*`):**
   - `templates/base.html`, `templates/components/nav_panel.html`, `templates/components/footer.html`, `templates/components/citation_popup.html`: Shared shell, accessible pull-down menu (`static/js/nav.js`), and citation inspection modal (`static/js/citation_popup.js`).
   - `templates/home.html` & `templates/about.html`: Project explanation, step-by-step RAG workflow visual, National vs. International sources table, Ayush Facilitation Cell guide (`#facilitator`), and Team section (`templates/components/team_section.html`, `static/images/anvesha.jpg`, `static/images/harsh.jpg`).
   - `templates/chat/ask.html` & `static/js/ask.js`: Calm two-column Ask workspace, National/International toggle, inline Markdown rendering, clickable citations, and inline feedback controls.
   - `templates/classify/slider.html` & `static/js/slider.js`: Interactive range slider, keyboard tabs, and clarifying form for the 6 Ayurveda regimes.
   - `templates/library/index.html` & `static/js/hover_reveal.js`: Live database statute list, effective-date horizontal timeline, and hover/focus excerpt reveal.
   - `templates/chat/evaluate.html`: Live benchmark dashboard displaying hit-rate@6, citation correctness, and abstention metrics.
3. **Legal Dataset Curation & Evaluation Benchmark (`data/*`):**
   - `data/generate_corpus_pdfs.py` & `data/raw_pdfs/`: Curated 8 National (India) and International statutory/regulatory PDFs covering Patents Act 1970 (Sec 3(p)), Drugs & Cosmetics Act 1940 (First Schedule), Biological Diversity Act 2002/2023, TKDL Policy, GI/Trade Marks Acts, FSSAI Ayush Aahar 2022, WIPO 2024 Treaty/Nagoya Protocol, and WHO/EMA/US FDA botanical pathways.
   - `data/eval_questions.json`: Authored 20 evaluation cases (15 National + International ground-truth queries and 5 out-of-scope abstention traps).
4. **Documentation (`docs/*`, `README.md`):**
   - Maintained `README.md`, `docs/DESIGN.md`, `docs/PLAN.md`, `docs/TEAM_SPLIT.md`, `docs/PROJECT_GUIDE.md`, and `docs/VIVA_PREP.md`.

---

## Part 2 — Harsh: Core Backend, RAG Engine & SQLite Vector DB Track

**Role Title:** *Core Backend, RAG Engine & SQLite Vector DB*

### Responsibilities
1. **Django 5 Architecture & Routing (`config/*`, `chat/*`, `library/*`, `classification/*`):**
   - `config/settings.py` & `config/urls.py`: Configured Django 5, SQLite, environment variables (`.env`), and clean URL routing (`/`, `/ask/`, `/classify/`, `/library/`, `/evaluate/`, `/about/`).
   - `chat/views.py`, `chat/urls.py`, `library/views.py`, `classification/views.py`: Thin HTTP controllers and JSON API endpoints (`/api/ask/`, `/api/feedback/`, `/api/classify/`) keeping all business logic decoupled in service modules.
   - `chat/models.py` & `classification/models.py`: Persistent `Conversation`, `Message` (storing `assumed_category`, `confidence`, `cited_chunk_ids`, `is_abstained`), `Feedback`, and `ClassificationQuery` audit models.
2. **Corpus Schema & PDF Ingestion Pipeline (`documents/*`):**
   - `documents/models.py`: `Document` (`regime`, `jurisdiction` `IN`/`INTL`, `effective_from`, `effective_to`, `source_url`) and `Chunk` (`page`, `section_ref`, `text`, `embedding_json`).
   - `documents/ingest.py` & `documents/management/commands/ingest_pdfs.py`: PyMuPDF (`pymupdf`) extraction, regex boundary splitting (`Section`, `Rule`, `Schedule`, `Article`), overlapping window chunking, and SQLite bulk insertion (47 section-level chunks across 8 documents).
3. **NumPy Vector Retrieval, Caching & Grounding Engine (`rag/*`):**
   - `rag/embedder.py`: Deterministic 256-dimensional n-gram vectorization via `HashingVectorizer(ngram_range=(1, 3))` with L2 normalization.
   - `rag/retriever.py`: In-memory vector matrix cache (`_VECTOR_CACHE` keyed by DB signature) performing vectorized `sub_matrix @ query_vec` NumPy cosine similarity, statutory keyword boosting, `effective_to` expiration filtering, and strict `IN`/`INTL` jurisdiction isolation.
   - `rag/abstention.py`: Out-of-scope pattern detection and confidence threshold gate (`< 0.28`) enforcing safe abstention and facilitator escalation.
   - `rag/prompts.py`, `rag/llm_client.py`, `rag/generator.py`: Grounded answer synthesis (`mock` deterministic engine + optional Gemini/OpenAI/Ollama APIs), `HIGH`/`MEDIUM`/`LOW` confidence scoring, `[n]` citation chip injection, and mandatory *"Information, not legal advice."* enforcement.
   - `rag/eval_runner.py`: Cached evaluation benchmark runner computing hit-rate@6, citation accuracy, and abstention rate.
4. **Product Classification & Regime Routing (`classification/*`):**
   - `classification/flow.py` & `classification/routing.py`: 6-category classifier (`CLASSICAL`, `PROPRIETARY`, `NEW_DRUG`, `PHYTOPHARMACEUTICAL`, `AAHAR`, `COSMETIC`), regime routing map, TKDL defensive prior-art pointers, and NBA Form III ABS checklists.
   - `chat/services.py`: End-to-end orchestrator joining classification, routing, cached retrieval, abstention, synthesis, and database logging.
5. **Automated Test Suite (`tests/*`):**
   - Authored and verified unit/integration tests across `test_stage0.py`, `test_chunking.py`, `test_retriever.py`, `test_abstention.py`, `test_routing.py`, `test_eval.py`, and `test_jurisdiction.py`.
