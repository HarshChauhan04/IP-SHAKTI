"""
rag/llm_client.py - Unified LLM client for IP-SHAKTI.
Supports deterministic offline grounding ('mock') plus Gemini, OpenAI, and Ollama via .env.
"""
import requests
from django.conf import settings
from .prompts import SYSTEM_PROMPT, build_rag_prompt


def _find_chunk_index(chunks: list[dict], *terms: str) -> int | None:
    for idx, c in enumerate(chunks, 1):
        haystack = f"{c.get('title', '')} {c.get('section_ref', '')} {c.get('text', '')}".lower()
        if any(term in haystack for term in terms):
            return idx
    return None


def generate_mock_grounded_response(
    query: str,
    chunks: list[dict],
    assumed_category: str,
    jurisdiction: str = "IN",
) -> str:
    query_lower = query.lower()
    sec3p_idx = _find_chunk_index(chunks, "3(p)")
    tkdl_idx = _find_chunk_index(chunks, "tkdl", "traditional knowledge digital library")
    bda_idx = _find_chunk_index(chunks, "biodiversity", "section 6", "form iii")
    dc_idx = _find_chunk_index(chunks, "drugs and cosmetics", "first schedule", "rule 158")
    wipo_idx = _find_chunk_index(chunks, "wipo", "nagoya", "genetic resources", "pct rule 34")
    who_ema_idx = _find_chunk_index(chunks, "2004/24/ec", "ema", "who", "usp", "botanical")

    lines = [f"**Assumed Product Category:** `{assumed_category}` ({'International' if jurisdiction == 'INTL' else 'National — India'})\n"]

    if jurisdiction == "INTL" and ("classical" in query_lower or "churna" in query_lower or "patent" in query_lower):
        c_wipo = f"[{wipo_idx}]" if wipo_idx else "[1]"
        c_reg = f"[{who_ema_idx}]" if who_ema_idx else c_wipo
        lines.append(
            f"**1. International Patentability & Prior-Art Search (PCT / WIPO / TKDL)**\n"
            f"Outside India, a classical First Schedule churna still faces rejection for lack of novelty and inventive step because "
            f"the Traditional Knowledge Digital Library (TKDL) is indexed by EPO, USPTO, and JPO examiners under PCT Rule 34 {c_wipo}. "
            f"Under the **WIPO Treaty on IP, Genetic Resources and Associated Traditional Knowledge (2024)**, patent applicants must also disclose the country of origin or source of genetic resources and associated traditional knowledge {c_wipo}.\n"
        )
        lines.append(
            f"**2. Nagoya Protocol Access & Benefit-Sharing (CBD)**\n"
            f"Cross-border R&D or commercialization utilizing Indian biological resources requires **Prior Informed Consent (PIC)** and **Mutually Agreed Terms (MAT)** under the CBD Nagoya Protocol {c_wipo}.\n"
        )
        lines.append(
            f"**3. International Market & Export Pathways (WHO / EMA / US FDA)**\n"
            f"For export, classical formulations are generally marketed via EU **Traditional Herbal Medicinal Products Directive 2004/24/EC** (30 years traditional use, 15 in EU), **WHO** quality monographs, or **USP / US FDA** dietary supplement or botanical drug pathways {c_reg}.\n"
        )
    elif "classical" in query_lower and ("patent" in query_lower or "churna" in query_lower):
        c1 = f"[{sec3p_idx}]" if sec3p_idx else "[1]"
        c2 = f"[{dc_idx}]" if dc_idx else "[2]"
        c3 = f"[{tkdl_idx}]" if tkdl_idx else "[3]"
        lines.append(
            f"**1. Statutory Patentability Bar (Section 3(p))**\n"
            f"A classical Ayurvedic formulation (such as a churna from a First Schedule text under the Drugs and Cosmetics Act, 1940 {c2}) **cannot be patented** in India {c1}. "
            f"**Section 3(p) of the Patents Act, 1970** excludes inventions that are traditional knowledge or an aggregation of known properties of traditionally known components {c1}.\n"
        )
        lines.append(
            f"**2. Defensive Protection via TKDL**\n"
            f"Classical formulations are protected defensively via the **Traditional Knowledge Digital Library (TKDL)** {c3}, which translates First Schedule texts into five international languages so patent offices reject third-party biopiracy claims as prior art {c3}.\n"
        )
        lines.append(
            f"**3. Regulatory Manufacturing Route**\n"
            f"Manufacturing requires a State Licensing Authority license in **Form 24D / Form 25D** under **Rule 158** of the Drugs and Cosmetics Rules; strict First Schedule adherence is exempt from human clinical trials {c2}.\n"
        )
    else:
        lines.append("**Statutory & Regulatory Findings:**")
        for idx, c in enumerate(chunks[:3], 1):
            excerpt = c["text"][:240].rstrip()
            lines.append(f"- **{c['title']} ({c['section_ref']})** [{idx}]: \"{excerpt}...\" [{idx}].")
        lines.append("")

    if jurisdiction == "IN" and bda_idx:
        lines.append(
            f"**Biological Diversity Act Compliance:** Commercial utilization or IP filings using Indian biological resources require prior National Biodiversity Authority approval (**Form III**, Section 6) unless covered by the 2023 Amendment exemptions [{bda_idx}].\n"
        )

    lines.append("*Information, not legal advice.*")
    return "\n".join(lines)


def _call_gemini(prompt: str, api_key: str, model: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{prompt}"}]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 1024},
    }
    resp = requests.post(url, json=payload, timeout=25)
    resp.raise_for_status()
    return resp.json()["candidates"][0]["content"]["parts"][0]["text"]


def _call_openai(prompt: str, api_key: str, model: str) -> str:
    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model or "gpt-4o-mini",
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}],
            "temperature": 0.1,
        },
        timeout=25,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _call_ollama(prompt: str, endpoint: str, model: str) -> str:
    resp = requests.post(
        endpoint,
        json={"model": model or "llama3", "system": SYSTEM_PROMPT, "prompt": prompt, "stream": False},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("response", "")


def generate_grounded_answer(
    query: str,
    chunks: list[dict],
    assumed_category: str,
    jurisdiction: str = "IN",
) -> str:
    provider = getattr(settings, "LLM_PROVIDER", "mock").lower()
    api_key = getattr(settings, "LLM_API_KEY", "").strip()
    model = getattr(settings, "LLM_MODEL", "gemini-1.5-flash")
    endpoint = getattr(settings, "LLM_ENDPOINT", "http://localhost:11434/api/generate")

    if provider in ("gemini", "openai", "ollama"):
        prompt = build_rag_prompt(query, chunks, assumed_category, jurisdiction=jurisdiction)
        try:
            if provider == "gemini" and api_key:
                return _call_gemini(prompt, api_key, model)
            if provider == "openai" and api_key:
                return _call_openai(prompt, api_key, model)
            if provider == "ollama":
                return _call_ollama(prompt, endpoint, model)
        except Exception:
            pass

    return generate_mock_grounded_response(query, chunks, assumed_category, jurisdiction=jurisdiction)
