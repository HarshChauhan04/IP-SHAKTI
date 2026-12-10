# Project Deep-Dive Guide — IP-SHAKTI

## 1. What IP-SHAKTI Is & How It Works
**IP-SHAKTI** (SIH 2026 Problem Statement **SIH26045**, Ministry of Ayush) is a source-cited legal and regulatory assistant for Ayurveda, Siddha, and Unani (ASU) products.

### The Problem It Solves
1. **Preventing Biopiracy & False Patent Filings:** Startups and researchers often assume any herbal formulation can be patented. Under Indian law (**Patents Act Section 3(p)**), classical formulations from First Schedule texts are traditional knowledge and **cannot be patented**; they are protected defensively via the **Traditional Knowledge Digital Library (TKDL)**.
2. **Navigating Overlapping Laws:** Depending on whether a product is a classical *churna*, proprietary syrup, phytopharmaceutical, food (*Ayush Aahar*), or cosmetic, different laws apply (Patents Act, Drugs & Cosmetics Act, Biological Diversity Act, FSSAI, WIPO/EMA/FDA).
3. **Eliminating AI Hallucinations:** Generic LLMs invent fake section numbers. IP-SHAKTI **refuses to answer** if retrieval similarity is weak (`< 0.28`) or out-of-scope, and every valid answer cites exact `[n]` chunks stored in SQLite.

---

## 2. Data & Sources Stored in SQLite

All legal texts are ingested from `data/raw_pdfs/` via `python manage.py ingest_pdfs` into SQLite (`db.sqlite3`). Currently the corpus holds **8 statutory/regulatory PDFs split into 47 section-level chunks**:

| Scope | Document Title | Regime | Key Provisions in SQLite | Chunks |
|---|---|---|---|---|
| **IN** | The Patents Act, 1970 & IP India TK Guidelines | `PATENTS` | Sec 2(1)(j)/(ja), Sec 3(c), 3(e), **3(p)**, Sec 10(4)(d) origin disclosure, Sec 25 opposition, IP India TK guidelines | 8 |
| **IN** | The Drugs and Cosmetics Act, 1940 & Rules, 1945 | `DRUGS_COSMETICS` | Sec 3(a), Sec 3(h), **First Schedule** classical texts, **Rule 158** (Form 24D/25D), **Rule 158B**, **Schedule T** GMP | 11 |
| **IN** | The Biological Diversity Act, 2002 & Amendment Act, 2023 | `BIODIVERSITY` | **Sec 6** NBA prior approval, **Sec 19** (Form III), **Sec 7** & 2023 Amendment exemptions for AYUSH practitioners & cultivated plants | 8 |
| **IN** | Traditional Knowledge Digital Library (TKDL) Prior-Art Policy | `TKDL` | Defensive prior-art framework, 5-language transcription of 250,000+ formulations, EPO/USPTO/JPO access, PCT Rule 34 | 4 |
| **IN** | The Geographical Indications Act, 1999 & Trade Marks Act, 1999 | `GI` | GI Sec 2(1)(e), Sec 9, Trade Marks Act Sec 9/11 for Class 5 & Class 3 Ayush brands | 4 |
| **IN** | Food Safety and Standards (Ayush Aahar) Regulations, 2022 | `FSSAI_AAHAR` | Ayush Aahar scope, First Schedule recipe eligibility, FSSAI licensing, mandatory logo & non-medicinal disclaimer | 4 |
| **INTL** | WIPO 2024 Treaty, PCT Rule 34 & CBD Nagoya Protocol | `INTL_TREATY` | WIPO 2024 **Article 3** origin disclosure, CBD **Article 15** & Nagoya PIC/MAT, PCT Rule 34 TKDL prior-art searches | 4 |
| **INTL** | WHO, EMA Directive 2004/24/EC & US FDA / USP Botanical Pathways | `INTL_TREATY` | EU Directive **2004/24/EC** (30/15-yr traditional use), US FDA Botanical Drug / DSHEA + USP monographs, WHO monographs | 4 |

### How Data Is Structured in SQLite
- **`documents_document` table:** Stores `title`, `regime`, `jurisdiction` (`IN` or `INTL`), `effective_from`, `effective_to` (nullable — used to skip repealed/expired laws), and `source_url`.
- **`documents_chunk` table:** Stores foreign key `document_id`, `page`, `section_ref` (extracted via regex such as `Section 3(p)` or `Rule 158B`), `text`, and `embedding_json` (a 256-float JSON array).

---

## 3. File-by-File Repository Map

| Path | Responsibility |
|---|---|
| `manage.py` | Django CLI entry point (`migrate`, `ingest_pdfs`, `runserver`). |
| `config/settings.py` | SQLite DB config, installed apps, `.env` loading (`LLM_PROVIDER`, `LLM_API_KEY`). |
| `config/urls.py` | Root URL mapping (`/`, `/about/`, `/ask/`, `/classify/`, `/library/`, `/evaluate/`, `/admin/`). |
| `documents/models.py` | `Document` (with `is_active()` date check) and `Chunk` models. |
| `documents/ingest.py` | PyMuPDF PDF extraction, section-boundary splitting, overlap chunking, embedding creation, and cache invalidation. |
| `documents/management/commands/ingest_pdfs.py` | CLI command populating SQLite from `data/raw_pdfs/`. |
| `rag/embedder.py` | Converts text into L2-normalized 256-dim n-gram vectors using `HashingVectorizer`. |
| `rag/retriever.py` | Caches SQLite embeddings in a NumPy `(N, 256)` matrix, filters by date/jurisdiction/regime, runs cosine similarity + keyword boost. |
| `rag/abstention.py` | Rejects out-of-scope regex traps and low-confidence queries (`score < 0.28`). |
| `rag/prompts.py` & `rag/llm_client.py` | Builds grounded prompts; runs deterministic offline synthesis (`mock`) or optional Gemini/OpenAI/Ollama API. |
| `rag/generator.py` | Assigns `HIGH`/`MEDIUM`/`LOW` badge, extracts `[n]` indices, injects clickable HTML citation chips, appends disclaimer. |
| `rag/eval_runner.py` | Runs 20-question benchmark (`data/eval_questions.json`) with in-memory caching for `/evaluate/`. |
| `classification/flow.py` | Classifies queries into 1 of 6 Ayush categories (`CLASSICAL`, `PROPRIETARY`, `NEW_DRUG`, `PHYTOPHARMACEUTICAL`, `AAHAR`, `COSMETIC`). |
| `classification/routing.py` | Maps category + jurisdiction to statutory regimes, TKDL pointers, and NBA Form III checklists. |
| `chat/services.py` | Main pipeline orchestrator saving `Conversation` and `Message` rows in SQLite. |
| `chat/views.py` & `library/views.py` | Thin Django views for UI pages and JSON APIs (`/api/ask/`, `/api/feedback/`, `/api/classify/`). |
| `templates/` & `static/` | High-contrast Black/White/Accent Green Django templates, CSS tokens, lightweight vanilla JS, and `static/images/` team photos. |
| `tests/` | 7 `pytest` test files covering routes, chunking, retrieval, abstention, routing, evaluation, and jurisdiction isolation. |

---

## 4. Type of RAG Used

IP-SHAKTI implements a **Hybrid Vector + Rule-Routed RAG Pipeline** on top of **SQLite + NumPy**:
1. **Local Embeddings (Zero External API Latency):** `rag/embedder.py` uses `scikit-learn`'s `HashingVectorizer(n_features=256, ngram_range=(1, 3))` followed by L2 normalization. Every chunk and query becomes a unit-length 256-dimensional float vector.
2. **In-Memory Vectorized NumPy Retrieval:** Instead of running `json.loads()` on every query, `rag/retriever.py` loads all chunk vectors once into a normalized NumPy matrix `M` of shape `(47, 256)` in `_VECTOR_CACHE` (automatically refreshed whenever DB counts/IDs change). Cosine similarity for the entire corpus is a single fast matrix-vector dot product: `M @ query_vec`.
3. **Hybrid Statutory Keyword Boost:** Legal section citations (like `Section 3(p)`, `Rule 158`, `NBA`, `TKDL`, `WIPO`) receive a capped boost (`<= 0.40`) on top of cosine similarity so exact statutory terms rank reliably at the top.
4. **Deterministic + Optional LLM Grounding:** By default (`LLM_PROVIDER=mock`), `rag/llm_client.py` synthesizes answers directly from the retrieved chunks with zero hallucination and <10ms latency. Switching `.env` to `gemini`, `openai`, or `ollama` uses the exact same retrieved chunks in `rag/prompts.py`.

---

## 5. Step-by-Step Query Flow

Tracing *"Can a classical churna from a First Schedule text be patented?"*:

1. **Frontend Input (`templates/chat/ask.html` + `static/js/ask.js`):** User types the question, selects `NATIONAL (INDIA)` or `INTERNATIONAL`, and clicks **Analyze**. JS sends `POST /api/ask/` with JSON `{query, jurisdiction}`.
2. **Django View (`chat/views.py`):** `api_ask()` validates non-empty input and delegates to `process_user_query()` in `chat/services.py`.
3. **Classification Gate (`classification/flow.py`):** Keywords `classical`, `churna`, `first schedule` trigger **`CLASSICAL`** (confidence `0.95`).
4. **Regime Routing (`classification/routing.py`):**
   - If `jurisdiction == "IN"`: routes to `['PATENTS', 'DRUGS_COSMETICS', 'TKDL', 'BIODIVERSITY']`.
   - If `jurisdiction == "INTL"`: routes to `['INTL_TREATY']`.
5. **Filtered Vector Retrieval (`rag/retriever.py`):**
   - Filters `_VECTOR_CACHE` records where `effective_from <= today`, `effective_to` is null or `>= today`, `jurisdiction` matches, and `regime` matches.
   - Embeds query and runs `sub_matrix @ query_vec` + keyword boosts, returning the **top-6 chunks**.
6. **Abstention Check (`rag/abstention.py`):** Checks out-of-scope regexes and confirms `top_score >= 0.28`. (If below `0.28`, returns `is_abstained=True` with a link to `/about/#facilitator`).
7. **Grounded Synthesis & Chip Injection (`rag/generator.py` + `rag/llm_client.py`):**
   - Builds the grounded answer citing `[1]`, `[2]`, `[3]`, calculates `HIGH` confidence (`>= 0.50`), converts `[n]` tags into `<button class="citation-chip" data-text="...">` elements, and ensures *"Information, not legal advice."* is included.
8. **Persistence & UI Rendering:** Saves a `Message` row in SQLite and returns JSON. `ask.js` renders formatted HTML on the white `.answer-paper` surface, lists clickable citations in the right sidebar, and opens `#citationModal` whenever any `[n]` chip is clicked.
