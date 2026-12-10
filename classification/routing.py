"""
classification/routing.py - Maps product categories and jurisdictions to statutory regimes,
TKDL prior-art pointers, and NBA Access & Benefit Sharing (ABS) checklists.
"""

CATEGORY_REGIME_MAP = {
    "CLASSICAL": ["PATENTS", "DRUGS_COSMETICS", "TKDL", "BIODIVERSITY"],
    "PROPRIETARY": ["PATENTS", "DRUGS_COSMETICS", "BIODIVERSITY", "GI"],
    "NEW_DRUG": ["PATENTS", "DRUGS_COSMETICS", "BIODIVERSITY"],
    "PHYTOPHARMACEUTICAL": ["PATENTS", "DRUGS_COSMETICS", "BIODIVERSITY"],
    "AAHAR": ["FSSAI_AAHAR", "DRUGS_COSMETICS", "BIODIVERSITY"],
    "COSMETIC": ["DRUGS_COSMETICS", "BIODIVERSITY", "GI"],
}


def get_applicable_regimes(category: str, jurisdiction: str = "IN") -> list[str]:
    if jurisdiction == "INTL":
        return ["INTL_TREATY"]
    return list(CATEGORY_REGIME_MAP.get(category, ["PATENTS", "DRUGS_COSMETICS", "TKDL", "BIODIVERSITY"]))


def get_tkdl_pointer(category: str) -> dict:
    if category == "CLASSICAL":
        return {
            "is_applicable": True,
            "title": "TKDL Defensive Prior-Art Defense",
            "summary": "Classical formulations in First Schedule texts are transcribed into the Traditional Knowledge Digital Library (TKDL). Patent offices cite TKDL to reject claims under Section 3(p) and lack of novelty.",
            "action": "Verify classical text citation in CSIR-TKDL.",
        }
    if category == "PROPRIETARY":
        return {
            "is_applicable": True,
            "title": "TKDL Prior-Art Clearance Recommended",
            "summary": "Search TKDL before filing patents on proprietary ASU combinations to confirm individual herbs and known synergies are not already documented as prior art.",
            "action": "Run TKDL and InPASS clearance search.",
        }
    return {
        "is_applicable": False,
        "title": "Standard Prior-Art Search",
        "summary": "Conduct InPASS and WIPO Patentscope prior-art searches alongside TKDL verification for botanical leads.",
        "action": "Search InPASS and WIPO Patentscope.",
    }


def get_abs_checklist(category: str) -> list[str]:
    return [
        "Biological Origin: Confirm if raw herbs originate in India (Section 2(c), Biological Diversity Act 2002).",
        "NBA Prior Approval: Filing IP anywhere based on Indian biological resources requires NBA Form III approval (Section 6).",
        "2023 Amendment Relief: Registered AYUSH practitioners (vaids/hakims) and cultivated medicinal plants are exempted from State Biodiversity Board prior intimation.",
        "Commercial Entities: Non-exempt manufacturers must intimate the SBB and maintain benefit-sharing compliance.",
    ]
