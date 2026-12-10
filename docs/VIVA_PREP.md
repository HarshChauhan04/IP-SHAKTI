# Viva & Evaluation Q&A Bank — IP-SHAKTI (28 Questions)

## Section A: General Project & Problem Statement (For Both)

**Q1. What problem does IP-SHAKTI solve?**
It solves the lack of accessible, source-cited Intellectual Property and regulatory guidance for Ayurveda innovators. Startups often waste money filing unpatentable traditional formulations or violate Biodiversity Act rules; IP-SHAKTI gives instant, statute-cited answers or safely abstains.

**Q2. Why can't a classical churna from a First Schedule text be patented in India?**
Under **Section 3(p) of the Patents Act, 1970**, traditional knowledge or an aggregation of known properties of traditionally known components is not an invention. Since First Schedule texts (e.g. *Charaka Samhita*) are documented traditional knowledge, they are barred from patenting and protected defensively via **TKDL**.

**Q3. What is TKDL and how does it prevent biopiracy?**
The **Traditional Knowledge Digital Library (TKDL)** translates over 250,000 classical Ayurveda, Siddha, Unani, and Sowa-Rigpa formulations into five international languages (English, French, German, Japanese, Spanish) and gives non-disclosure access to EPO, USPTO, JPO, and IP India patent examiners to reject biopiracy patent claims as prior art.

**Q4. What happens if someone asks IP-SHAKTI an unrelated question like US copyright law or crypto taxes?**
IP-SHAKTI triggers **safe abstention** (`rag/abstention.py`), refuses to generate an answer, displays the abstention reason, and directs the user to a human **Ayush Facilitation Cell** (`/about/#facilitator`).

**Q5. Why does every answer display "Information, not legal advice."?**
An AI retrieval tool cannot substitute for a registered Patent Agent or advocate. The disclaimer prevents users from treating retrieved statutory summaries as formal legal counsel.

**Q6. What happens when the user switches the National vs. International toggle?**
In **National (`IN`)** mode, retrieval is strictly isolated to Indian statutes (Patents Act, D&C Act, BDA 2002/2023, TKDL, FSSAI Ayush Aahar). In **International (`INTL`)** mode, it routes strictly to global treaties and export frameworks (WIPO 2024 Treaty, CBD Nagoya Protocol, PCT Rule 34, EMA Directive 2004/24/EC, WHO, and US FDA/USP). They never mix.

---

## Section B: Frontend, Dataset & UI/UX (Anvesha)

**Q7. Why did you choose a Black, White, and Accent Green palette instead of heavy green backgrounds?**
Legal and regulatory reading requires high contrast and visual calm. White (`#FFFFFF`) with dark text (`#111111`) ensures effortless long-form reading on the Ask page, black (`#0A0A0A`) anchors hero and navigation sections, and emerald green (`#16A34A`) highlights primary actions and confidence badges without causing eye strain.

**Q8. Why is the Ask page kept calm while Home and Library have kinetic elements?**
Per `docs/DESIGN.md`, readability beats spectacle on a legal tool. Users reading statutory citations need zero distracting animations on answer text, whereas Home and Library use lightweight GPU-composited motion (kinetic ribbon, horizontal timeline, hover reveal) to orient the user.

**Q9. How did you fix UI lag and slow page transitions?**
We removed Three.js WebGL `requestAnimationFrame` vertex loops, removed Lenis smooth-scroll hijacking, stripped out the blocking lime wipe-out page overlay (`transitions.js`), and throttled scroll/cursor listeners with `requestAnimationFrame`. The pull-down menu uses GPU-composited `transform: translateY()`.

**Q10. How does the Citation Pop-Up work in the UI?**
Both inline `[1]` buttons inside the answer and citation cards in the right-hand panel carry `data-*` attributes (`data-title`, `data-section`, `data-page`, `data-effective`, `data-text`, `data-source`). Clicking any of them triggers `showCitationModal()` in `static/js/citation_popup.js`, which opens `#citationModal` with keyboard Escape/focus restoration.

**Q11. How did you curate and verify the dataset in `data/raw_pdfs/`?**
We compiled 8 targeted statutory/regulatory documents (6 National India, 2 International) modeled directly on official sources (`indiacode.nic.in`, `tkdl.res.in`, `nbaindia.org`, `fssai.gov.in`, `wipo.int`, `ema.europa.eu`) and built a 20-question evaluation file (`data/eval_questions.json`) to verify retrieval accuracy.

**Q12. How does the Classify page help a non-expert user?**
Users can either drag/click across the 6 product categories (`CLASSICAL`, `PROPRIETARY`, `NEW_DRUG`, `PHYTOPHARMACEUTICAL`, `AAHAR`, `COSMETIC`) to compare patentability and licensing rules, or type a plain-English product description to auto-classify via `/api/classify/` and jump straight to Ask.

**Q13. How does accessibility work across interactive components?**
All interactive controls (menu trigger, modal close, category tabs, range slider, statute library rows) support keyboard navigation (`Tab`, `Enter`, `ArrowLeft`/`ArrowRight`, `Escape`), ARIA attributes (`aria-modal`, `aria-selected`, `aria-expanded`), visible green focus outlines, and `prefers-reduced-motion` media queries.

---

## Section C: Django Backend, SQLite, NumPy Math & RAG (Harsh)

**Q14. Why do you classify the product BEFORE retrieving chunks?**
Different Ayush categories fall under completely different laws—for example, *Ayush Aahar* falls under FSSAI food regulations while a *Classical Churna* falls under Drugs & Cosmetics Rule 158 and Patents Act Section 3(p). Classifying first in `classification/flow.py` lets `routing.py` filter retrieval to only the applicable regimes, preventing cross-regime errors.

**Q15. How are PDFs converted into searchable chunks in SQLite?**
`documents/ingest.py` opens PDFs with `pymupdf`, splits text at statutory boundaries (`Section`, `Rule`, `Schedule`, `Article`) and overlapping 300-word windows (`overlap=50`), extracts `section_ref` via regex, computes a 256-dim embedding vector, and saves `Document` and `Chunk` rows in SQLite.

**Q16. How do embeddings work without downloading a huge PyTorch transformer model?**
`rag/embedder.py` uses `scikit-learn`'s `HashingVectorizer(n_features=256, ngram_range=(1, 3))` followed by L2 normalization (`vec / ||vec||_2`). Character/word 1–3 n-grams capture exact statutory phrasing and variations instantaneously on CPU with zero model download latency.

**Q17. Explain the cosine similarity math in `rag/retriever.py`.**
Because every chunk vector $c_i$ and the query vector $q$ are L2-normalized ($\|c_i\|_2 = \|q\|_2 = 1$), cosine similarity simplifies to the dot product: $\cos(\theta) = M \cdot q$, where $M$ is our cached `(N, 256)` NumPy float32 matrix. One matrix multiplication scores the entire corpus at once.

**Q18. How does your hybrid scoring improve legal accuracy over pure cosine similarity?**
Exact legal identifiers like `Section 3(p)` or `Form III` can be diluted in dense embeddings. `calculate_keyword_boost()` adds a bounded bonus (up to `+0.40`) when statutory markers appear in both the query and the chunk text/section reference.

**Q19. How do you ensure outdated or repealed laws are never cited?**
`Document` has `effective_from` and nullable `effective_to` DateFields. In `rag/retriever.py`, `is_valid_record()` skips any document where `effective_from > target_date` or `effective_to < target_date`. This is explicitly verified by `test_retriever_filters_expired_documents` in `tests/test_retriever.py`.

**Q20. How did you optimize SQLite retrieval speed?**
Originally, each query ran `json.loads()` on every chunk in a Python loop. We added `_VECTOR_CACHE` in `rag/retriever.py` keyed by `(chunk_count, doc_count, max_chunk_id)`. After the first load, all chunk vectors sit in a single contiguous NumPy `float32` matrix in RAM, and `ingest_pdf_file()` invalidates the cache on updates.

**Q21. How does the `Evaluate` page measure RAG quality without slowing down page loads?**
`rag/eval_runner.py` runs all 20 benchmark queries in `data/eval_questions.json` and computes **Hit-Rate@6**, **Citation Accuracy**, and **Out-of-Scope Abstention Rate**. `get_cached_evaluation()` caches the result in memory until DB chunk counts change or `?refresh=1` is requested.

**Q22. How is business logic separated from Django views?**
Views (`chat/views.py`, `library/views.py`, `classification/views.py`) only parse HTTP inputs and return HTML/JSON responses. All orchestration lives in `chat/services.py`, `rag/`, `classification/`, and `documents/ingest.py`.

---

## Section D: Tough Cross-Questions

**Q23. Why use NumPy + SQLite instead of Pinecone, Chroma, or FAISS?**
For a curated statutory corpus (dozens to a few thousand legal chunks), an in-memory NumPy matrix backed by SQLite performs exact cosine similarity in **<1 millisecond** with zero network hop, zero external infrastructure (no Docker/Redis/cloud keys), full ACID persistence, and trivial deployment anywhere Python runs.

**Q24. How do you guarantee zero hallucinations even if an external LLM API is enabled?**
Three safeguards: (1) `rag/abstention.py` blocks weak (`< 0.28`) or out-of-scope queries before generation even runs; (2) `rag/prompts.py` instructs the LLM to cite only numbered chunks `[1]`–`[6]` and forbid outside claims; (3) the UI displays the verbatim chunk inside `#citationModal` so users can verify every claim directly against the source text.

**Q25. How would this architecture scale if the corpus grew to 50,000+ chunks?**
First, `sub_matrix @ query_vec` in NumPy easily handles 50,000 x 256 float32 vectors (~50 MB RAM) in a few milliseconds on CPU. Beyond 100k+ chunks, we could swap only `_load_cached_vectors()` / `retrieve_chunks()` in `rag/retriever.py` to use FAISS or `sqlite-vec` without touching views, classification, or templates.

**Q26. What is the difference between `Section 3(p)` and `Section 3(e)` for Ayurveda products?**
`Section 3(p)` bars patents on **traditional knowledge** or duplication of known traditional properties (covering classical First Schedule formulations). `Section 3(e)` bars **mere admixtures** resulting only in the aggregation of known properties—so even a *proprietary* herbal blend must prove unexpected **synergistic efficacy**, not just mixing two herbs together.

**Q27. Why does `retrieve_chunks()` have a fallback when `regimes` filter yields zero results, and how do you prevent jurisdiction leaks?**
If a user asks a question whose classified category has no chunks in a narrow regime filter, the fallback relaxes *only* the `regimes` filter while strictly keeping `jurisdiction` (`IN` vs. `INTL`) and `effective_from`/`effective_to` date checks active—guaranteeing National and International laws never leak into each other.

**Q28. What happens if `LLM_PROVIDER` in `.env` fails or has no internet/API key?**
`rag/llm_client.py` wraps external `gemini`, `openai`, and `ollama` calls in a clean fallback to `generate_mock_grounded_response()`, which synthesizes a deterministic, source-cited answer offline from the retrieved chunks so the demo and system never crash.
