# PLAN.md: IP-SHAKTI (SIH 2026, PS SIH26045, Ministry of Ayush)

## 1. Overview
A Django 5 web application that answers Intellectual Property and regulatory questions for Ayurveda products using ONLY a curated SQLite corpus of public statutes and treaties, always with `[n]` citations, and abstains when confidence is low or out-of-scope.

Demo question: *"Can a classical churna from a First Schedule text be patented?"*
- **National (`IN`):** Classified `CLASSICAL` -> cites Patents Act Section 3(p) -> names TKDL defensive protection -> cites Drugs & Cosmetics Act First Schedule / Rule 158.
- **International (`INTL`):** Classified `CLASSICAL` -> cites WIPO 2024 Treaty on Genetic Resources & Associated TK, CBD Nagoya Protocol (PIC/MAT), PCT Rule 34 TKDL prior-art search, and WHO/EMA/USP botanical pathways.

## 2. Stack
Django 5, SQLite, Django templates, vanilla JS, PyMuPDF (`pymupdf`), NumPy, scikit-learn `HashingVectorizer`, optional LLM API in `rag/llm_client.py` (`mock` default), pytest. No Celery, Redis, Docker, or external vector DB.

## 3. Structure
```
ip-sakti/
├── AGENTS.md, manage.py, requirements.txt, .env.example, README.md
├── docs/ (PLAN.md, DESIGN.md, WORKFLOW.md, TEAM_SPLIT.md, PROJECT_GUIDE.md, VIVA_PREP.md)
├── config/ (settings.py, urls.py, wsgi.py)
├── documents/ (models.py, ingest.py, admin.py, management/commands/ingest_pdfs.py)
├── rag/ (embedder.py, retriever.py, prompts.py, generator.py, abstention.py, llm_client.py, eval_runner.py)
├── classification/ (flow.py, routing.py, models.py, views.py, urls.py)
├── chat/ (models.py, views.py, urls.py, services.py)
├── library/ (views.py, urls.py)
├── templates/ (base.html, home.html, about.html, chat/, classify/, library/, components/)
├── static/ (css/, js/, images/)
├── data/ (raw_pdfs/, generate_corpus_pdfs.py, eval_questions.json)
└── tests/ (test_stage0.py, test_chunking.py, test_retriever.py, test_abstention.py, test_routing.py, test_eval.py, test_jurisdiction.py)
```

## 4. Pipeline Flow
1. **Input & Scope:** User query + Jurisdiction toggle (`IN` National vs. `INTL` International).
2. **Classify (`classification/flow.py`):** Assigns category in `{CLASSICAL, PROPRIETARY, NEW_DRUG, PHYTOPHARMACEUTICAL, AAHAR, COSMETIC}`.
3. **Route (`classification/routing.py`):** Maps category + jurisdiction to applicable statutory regimes, TKDL pointer, and NBA/ABS checklist.
4. **Retrieve (`rag/retriever.py`):** Vectorized NumPy cosine similarity over cached SQLite chunk matrix + keyword boost, filtering expired (`effective_to`) and out-of-jurisdiction documents.
5. **Abstain (`rag/abstention.py`):** Rejects out-of-scope or low-score queries and points to the Ayush Facilitation Cell.
6. **Generate (`rag/generator.py`):** Builds grounded answer with `[n]` citation chips, confidence badge (`HIGH`/`MEDIUM`/`LOW`), and *"Information, not legal advice."*

## 5. Corpus (National + International)
- **National (`IN`):** Patents Act 1970 (Sec 3(c), 3(e), 3(p), 10(4)(d), 25) & IP India TK Guidelines; Drugs & Cosmetics Act 1940 & Rules 1945 (First Schedule, Rule 158, 158B, Schedule T GMP); Biological Diversity Act 2002 & 2023 Amendment; TKDL Access Policy; Geographical Indications Act 1999 & Trade Marks Act 1999; FSSAI Ayush Aahar Regulations 2022.
- **International (`INTL`):** WIPO Treaty on IP, Genetic Resources & Associated TK (2024), CBD Nagoya Protocol & PCT Rule 34 prior-art rules; WHO Monographs & Traditional Medicine Strategy, EMA HMPC Directive 2004/24/EC, and US FDA Botanical Drug / USP Herbal Monographs.
