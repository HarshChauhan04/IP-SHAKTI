# IP-SHAKTI (Ministry of Ayush &bull; SIH 2026, PS SIH26045)

A source-cited AI legal and regulatory guidance assistant for Ayurveda, built with Django 5, SQLite, PyMuPDF, and NumPy cosine similarity.

## Key Features
- **Classification First:** Maps queries to 1 of 6 statutory regimes (`CLASSICAL`, `PROPRIETARY`, `NEW_DRUG`, `PHYTOPHARMACEUTICAL`, `AAHAR`, `COSMETIC`) before retrieval.
- **Section-Level Citations:** Grounds every claim in SQLite chunks (`[1]`, `[2]`) with clickable modal inspection of exact section, page, and effective dates.
- **Safe Abstention:** Refuses out-of-scope or low-confidence (`< 0.28`) queries and routes users to the Ayush Facilitation Cell.
- **National & International Scope Toggle:** Strictly isolates domestic Indian statutes (`IN`) from global treaties and export pathways (`INTL`).
- **High-Contrast UI:** Black (`#0A0A0A`), White (`#FFFFFF`), and Accent Green (`#16A34A`) interface with zero WebGL/heavy-JS overhead.

## Demo Query
> *"Can a classical churna from a First Schedule text be patented?"*

- **National (`IN`):** Classified `CLASSICAL` &rarr; cites Patents Act **Section 3(p)** (traditional knowledge bar) &rarr; names **TKDL** defensive prior art &rarr; cites Drugs &amp; Cosmetics **Rule 158** (Form 24D/25D).
- **International (`INTL`):** Cites **WIPO 2024 Treaty** origin disclosure, **CBD Nagoya Protocol** (PIC/MAT), **PCT Rule 34** TKDL checks, and **EMA 2004/24/EC / US FDA / USP** pathways.
- **Disclaimer:** *"Information, not legal advice."*

## Quick Start
```bash
cd ip-sakti
pip install -r requirements.txt
python manage.py migrate
python manage.py ingest_pdfs
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Tests & Docs
- Run all 24 tests: `python -m pytest tests/`
- Run benchmark suite: `python -m pytest tests/test_eval.py -s`
- Team split: [docs/TEAM_SPLIT.md](docs/TEAM_SPLIT.md)
- Deep-dive guide: [docs/PROJECT_GUIDE.md](docs/PROJECT_GUIDE.md)
- Viva Q&A bank: [docs/VIVA_PREP.md](docs/VIVA_PREP.md)
