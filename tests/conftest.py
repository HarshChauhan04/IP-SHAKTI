"""
Pytest configuration and shared fixtures for IP-SHAKTI tests.
"""
import pytest
from datetime import date
from django.conf import settings
from documents.ingest import ingest_pdf_file


@pytest.fixture(autouse=True)
def populate_test_corpus(db):
    raw_dir = getattr(settings, "RAW_PDFS_DIR", settings.BASE_DIR / "data" / "raw_pdfs")
    specs = [
        ("patents_act_1970.pdf", "The Patents Act, 1970 & IP India TK Guidelines", "PATENTS", date(1972, 4, 20), "IN"),
        ("drugs_cosmetics_act_1940.pdf", "The Drugs and Cosmetics Act, 1940 & Rules, 1945 (First Schedule & Schedule T)", "DRUGS_COSMETICS", date(1940, 4, 10), "IN"),
        ("biological_diversity_act_2002.pdf", "The Biological Diversity Act, 2002 & Amendment Act, 2023", "BIODIVERSITY", date(2003, 2, 5), "IN"),
        ("tkdl_access_policy.pdf", "Traditional Knowledge Digital Library (TKDL) Prior-Art Policy", "TKDL", date(2001, 10, 1), "IN"),
        ("geographical_indications_act_1999.pdf", "The Geographical Indications Act, 1999 & Trade Marks Act, 1999", "GI", date(2003, 9, 15), "IN"),
        ("ayush_aahar_regulations_2022.pdf", "Food Safety and Standards (Ayush Aahar) Regulations, 2022", "FSSAI_AAHAR", date(2022, 5, 9), "IN"),
        ("wipo_cbd_treaties.pdf", "WIPO 2024 Treaty, PCT Rule 34 & CBD Nagoya Protocol", "INTL_TREATY", date(2024, 5, 24), "INTL"),
        ("who_ema_usp_botanical_frameworks.pdf", "WHO, EMA Directive 2004/24/EC & US FDA / USP Botanical Pathways", "INTL_TREATY", date(2004, 4, 30), "INTL"),
    ]

    for fname, title, regime, eff_from, jur in specs:
        pdf_path = raw_dir / fname
        if pdf_path.exists():
            ingest_pdf_file(
                file_path=str(pdf_path),
                title=title,
                regime=regime,
                effective_from=eff_from,
                effective_to=None,
                jurisdiction=jur,
                source_url=f"https://laws.gov.in/{fname}",
            )
