"""
Django management command: ingest_pdfs
Ingests curated National (IN) and International (INTL) statutory PDFs into SQLite.
"""
from datetime import date
from django.core.management.base import BaseCommand
from django.conf import settings
from documents.ingest import ingest_pdf_file
from documents.models import Document

INGESTION_METADATA = {
    "patents_act_1970.pdf": {
        "title": "The Patents Act, 1970 & IP India TK Guidelines",
        "regime": "PATENTS",
        "effective_from": date(1972, 4, 20),
        "effective_to": None,
        "jurisdiction": "IN",
        "source_url": "https://ipindia.gov.in/writereaddata/Portal/IPOAct/1_31_1_patent-act-1970-11march2015.pdf",
    },
    "drugs_cosmetics_act_1940.pdf": {
        "title": "The Drugs and Cosmetics Act, 1940 & Rules, 1945 (First Schedule & Schedule T)",
        "regime": "DRUGS_COSMETICS",
        "effective_from": date(1940, 4, 10),
        "effective_to": None,
        "jurisdiction": "IN",
        "source_url": "https://cdsco.gov.in/opencms/export/sites/CDSCO_Docs/ActsRules/Drugs_Cosmetics_Act_1940.pdf",
    },
    "biological_diversity_act_2002.pdf": {
        "title": "The Biological Diversity Act, 2002 & Amendment Act, 2023",
        "regime": "BIODIVERSITY",
        "effective_from": date(2003, 2, 5),
        "effective_to": None,
        "jurisdiction": "IN",
        "source_url": "https://nbaindia.org/uploaded/act/BiologicalDiversityAct2002.pdf",
    },
    "tkdl_access_policy.pdf": {
        "title": "Traditional Knowledge Digital Library (TKDL) Prior-Art Policy",
        "regime": "TKDL",
        "effective_from": date(2001, 10, 1),
        "effective_to": None,
        "jurisdiction": "IN",
        "source_url": "https://www.tkdl.res.in",
    },
    "geographical_indications_act_1999.pdf": {
        "title": "The Geographical Indications Act, 1999 & Trade Marks Act, 1999",
        "regime": "GI",
        "effective_from": date(2003, 9, 15),
        "effective_to": None,
        "jurisdiction": "IN",
        "source_url": "https://ipindia.gov.in/gi-act-1999.htm",
    },
    "ayush_aahar_regulations_2022.pdf": {
        "title": "Food Safety and Standards (Ayush Aahar) Regulations, 2022",
        "regime": "FSSAI_AAHAR",
        "effective_from": date(2022, 5, 9),
        "effective_to": None,
        "jurisdiction": "IN",
        "source_url": "https://www.fssai.gov.in/upload/notifications/2022/05/627bb577603c6Gazette_Notification_Ayush_09_05_2022.pdf",
    },
    "wipo_cbd_treaties.pdf": {
        "title": "WIPO 2024 Treaty, PCT Rule 34 & CBD Nagoya Protocol",
        "regime": "INTL_TREATY",
        "effective_from": date(2024, 5, 24),
        "effective_to": None,
        "jurisdiction": "INTL",
        "source_url": "https://www.wipo.int/treaties/en/ip/genetic-resources/",
    },
    "who_ema_usp_botanical_frameworks.pdf": {
        "title": "WHO, EMA Directive 2004/24/EC & US FDA / USP Botanical Pathways",
        "regime": "INTL_TREATY",
        "effective_from": date(2004, 4, 30),
        "effective_to": None,
        "jurisdiction": "INTL",
        "source_url": "https://www.ema.europa.eu/en/human-regulatory-overview/herbal-medicinal-products",
    },
}


class Command(BaseCommand):
    help = "Ingests National and International statutory PDFs into SQLite Document and Chunk records"

    def handle(self, *args, **options):
        raw_dir = getattr(settings, "RAW_PDFS_DIR", settings.BASE_DIR / "data" / "raw_pdfs")
        active_titles = {meta["title"] for meta in INGESTION_METADATA.values()}
        Document.objects.exclude(title__in=active_titles).delete()
        total_docs = 0
        total_chunks = 0

        for filename, meta in INGESTION_METADATA.items():
            pdf_path = raw_dir / filename
            if not pdf_path.exists():
                self.stderr.write(f"Missing PDF: {pdf_path}")
                continue

            doc = ingest_pdf_file(
                file_path=str(pdf_path),
                title=meta["title"],
                regime=meta["regime"],
                effective_from=meta["effective_from"],
                effective_to=meta["effective_to"],
                jurisdiction=meta["jurisdiction"],
                source_url=meta["source_url"],
            )
            count = doc.chunks.count()
            total_docs += 1
            total_chunks += count
            self.stdout.write(self.style.SUCCESS(f"[{doc.jurisdiction}] {doc.title}: {count} chunks"))

        self.stdout.write(self.style.SUCCESS(f"Ingested {total_docs} documents ({total_chunks} total chunks)."))
