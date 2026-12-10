# classification/flow.py - Classifies user queries into 1 of 6 statutory Ayurveda regimes.
# Prevents cross-regime mixing before retrieval runs.

CATEGORIES = [
    "CLASSICAL",
    "PROPRIETARY",
    "NEW_DRUG",
    "PHYTOPHARMACEUTICAL",
    "AAHAR",
    "COSMETIC",
]

CATEGORY_DESCRIPTIONS = {
    "CLASSICAL": "Classical ASU Medicine (First Schedule texts; barred from patenting under Sec 3(p)).",
    "PROPRIETARY": "Proprietary ASU Medicine (First Schedule ingredients in novel ratio/dosage; Rule 158B).",
    "NEW_DRUG": "Ayurvedic New Drug (Novel chemical modification or clinical indication requiring trials).",
    "PHYTOPHARMACEUTICAL": "Phytopharmaceutical Drug (Purified standardized fraction with chemical markers).",
    "AAHAR": "Ayush Aahar (Dietary food product under FSSAI-Ayush Regulations 2022).",
    "COSMETIC": "Ayurvedic Cosmetic (Topical personal-care preparations under D&C Rules).",
}

_KEYWORD_RULES = [
    ("CLASSICAL", 0.95, ["classical", "churna", "first schedule", "samhita", "charaka", "sushruta", "bhasma", "taila", "arishta", "asava", "traditional knowledge"], "Matches classical ASU dosage form, First Schedule text, or traditional knowledge."),
    ("AAHAR", 0.90, ["aahar", "dietary supplement", "food supplement", "nutraceutical", "herbal tea", "ayush aahar", "fssai"], "Matches Ayush Aahar dietary or food regulation criteria."),
    ("COSMETIC", 0.90, ["cosmetic", "skin cream", "hair oil", "lotion", "face wash", "beauty", "topical aesthetic"], "Matches topical or personal-care cosmetic criteria."),
    ("PHYTOPHARMACEUTICAL", 0.88, ["phytopharmaceutical", "standardized extract", "marker compound", "purified fraction", "bioactive marker"], "Matches standardized botanical fraction or chromatographic marker rules."),
    ("NEW_DRUG", 0.85, ["new drug", "novel chemical", "phase 1", "clinical trial phase", "modified molecule"], "Matches novel clinical drug development criteria."),
    ("PROPRIETARY", 0.85, ["proprietary", "patent medicine", "syrup", "tablet", "capsule", "brand", "herbal formulation"], "Matches proprietary ASU formulation criteria."),
]


def classify_product(query: str) -> dict:
    q = query.lower()
    for category, confidence, keywords, reason in _KEYWORD_RULES:
        if any(kw in q for kw in keywords):
            return {
                "category": category,
                "description": CATEGORY_DESCRIPTIONS[category],
                "confidence": confidence,
                "reason": reason,
            }

    return {
        "category": "CLASSICAL",
        "description": CATEGORY_DESCRIPTIONS["CLASSICAL"],
        "confidence": 0.65,
        "reason": "Defaulted to Classical ASU regime for preliminary statutory assessment.",
    }
