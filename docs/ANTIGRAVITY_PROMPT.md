# Paste this into Antigravity (Agent Manager)

```
Build a Django 5 full-stack RAG app called "IP-SAKTI Sahayak"
(SIH 2026 PS SIH26045, Ministry of Ayush): a source-cited AI assistant for
Intellectual Property and regulatory guidance in Ayurveda.

FIRST read AGENTS.md, docs/WORKFLOW.md, docs/PLAN.md and docs/DESIGN.md in this project
and follow them exactly. If anything conflicts, docs/PLAN.md wins for scope and structure,
docs/DESIGN.md wins for UI, docs/WORKFLOW.md wins for how you report.

KEEP IT SIMPLE: SQLite, Django templates, vanilla JS, no Celery/Redis/Docker.
Embeddings stored in the DB, searched with numpy cosine similarity.
LLM provider from .env (LLM_PROVIDER, LLM_API_KEY), called only from rag/llm_client.py.

PROCESS: Give me a plan and task list first, then wait for my go-ahead.
Build in the stages defined in docs/PLAN.md (0 -> 4). Finish and test each stage before the next.
After each stage, give the 5-line report from docs/WORKFLOW.md.
Ask before adding any dependency or changing the folder structure.

CORE RULES
- Answers use ONLY retrieved chunks; cite as [1], [2] with document + section/page.
- Confidence badge HIGH/MEDIUM/LOW from retrieval scores.
- Abstain when the best score is below threshold; suggest a human facilitator.
- Always show "Information, not legal advice."
- Classify the product (CLASSICAL, PROPRIETARY, NEW_DRUG, PHYTOPHARMACEUTICAL, AAHAR, COSMETIC)
  before answering; route retrieval to the applicable regimes; state the assumed category.
- Filter out documents whose effective_to has passed.
- Demo question that must work: "Can a classical churna from a First Schedule text be patented?"
  -> CLASSICAL, Patents Act Section 3(p) cited, TKDL defensive route named.

UI RULES (summary; full detail in docs/DESIGN.md)
- Palette: --lime #B6FE00, --forest #0D470C, --ink #062B06, --paper #F3F6EA.
- Must NOT look like generic AI output (no purple gradients, glassmorphism, emoji icons,
  identical card grids, default shadows, Inter/system fonts, lorem ipsum).
- Interactions: pull-down menu, interactive footer, text-hover reveal, category slider,
  3D tape hero, directional marquee, horizontal scroll sections, citation pop-up, page transition.
- Ask (chat) page stays calm. Respect prefers-reduced-motion and keyboard navigation.

TESTS: chunking, retriever filtering and ranking, abstention, routing, eval runner.
```
