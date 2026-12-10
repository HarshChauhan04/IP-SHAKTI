"""
Generates curated National (India) and International statutory/regulatory PDFs in data/raw_pdfs/.
"""
import pymupdf
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent
RAW_PDFS_DIR = DATA_DIR / "raw_pdfs"
RAW_PDFS_DIR.mkdir(parents=True, exist_ok=True)

CORPUS_DOCS = [
    {
        "filename": "patents_act_1970.pdf",
        "title": "The Patents Act, 1970 (Act No. 39 of 1970) & IP India TK Guidelines",
        "pages": [
            """THE PATENTS ACT, 1970
CHAPTER II: INVENTIONS NOT PATENTABLE

Section 3. What are not inventions.
The following are not inventions within the meaning of this Act,—
(c) the mere discovery of a scientific principle or the formulation of an abstract theory or discovery of any living thing or non-living substance occurring in nature;
(e) a substance obtained by a mere admixture resulting only in the aggregation of the properties of the components thereof or a process for producing such substance;
(p) an invention which in effect, is traditional knowledge or which is an aggregation or duplication of known properties of traditionally known component or components.

Section 2(1)(j). "invention" means a new product or process involving an inventive step and capable of industrial application.
Section 2(1)(ja). "inventive step" means a feature of an invention that involves technical advance as compared to the existing knowledge or having economic significance or both and that makes the invention not obvious to a person skilled in the art.
""",
            """THE PATENTS ACT, 1970 & IP INDIA GUIDELINES FOR TRADITIONAL KNOWLEDGE
CHAPTER III: APPLICATIONS FOR PATENTS

Section 10. Contents of specifications.
(4) Every complete specification shall—
(a) fully and particularly describe the invention and its operation or use and the method by which it is to be performed;
(d) disclose the source and geographical origin of the biological material in the specification, when used in an invention.

Section 25. Opposition to the patent.
(1) Where an application for a patent has been published but a patent has not been granted, any person may represent by way of opposition to the Controller on the ground that—
(k) that the complete specification does not disclose or wrongly mentions the source or geographical origin of biological material used for the invention;
(l) that the invention was anticipated having regard to the knowledge, oral or otherwise, available within any local or indigenous community in India or elsewhere.

IP India Examination Guidelines for AYUSH & Traditional Knowledge:
Examiners must check TKDL prior art before granting any patent claiming herbal extracts, churnas, or formulations. A mere change of dosage form (e.g. turning a classical churna into a tablet) without unexpected synergistic efficacy is rejected under Section 3(e) and Section 3(p).
""",
        ],
    },
    {
        "filename": "drugs_cosmetics_act_1940.pdf",
        "title": "The Drugs and Cosmetics Act, 1940 & Rules, 1945 (Ayurveda Provisions)",
        "pages": [
            """THE DRUGS AND COSMETICS ACT, 1940
CHAPTER IVA: PROVISIONS RELATING TO AYURVEDIC, SIDDHA AND UNANI DRUGS

Section 3(a). "Ayurvedic, Siddha or Unani drug" includes all medicines intended for internal or external use for or in the diagnosis, treatment, mitigation or prevention of disease or disorder in human beings or animals, and manufactured exclusively in accordance with the formulae described in the authoritative books of Ayurvedic, Siddha and Unani systems of medicine, specified in the First Schedule.

Section 3(h). "patent or proprietary medicine" in relation to Ayurvedic, Siddha or Unani systems means a formulation containing only such ingredients mentioned in the formulae described in the authoritative books of Ayurvedic, Siddha and Unani systems specified in the First Schedule, but does not include a medicine which is administered by parenteral route and also a formulation included in the authoritative books as specified in the First Schedule.
""",
            """THE DRUGS AND COSMETICS ACT, 1940 & RULES, 1945
THE FIRST SCHEDULE: AUTHORITATIVE BOOKS OF AYURVEDA SYSTEM

1. Charaka Samhita  2. Sushruta Samhita  3. Ashtanga Hridaya  4. Sharangadhara Samhita
5. Bhavaprakasha    6. Bhaishajya Ratnavali  7. Sahasrayogam  8. Rasendrasara Sangraha
9. Yogaratnakara    10. Ayurvedic Formulary of India (AFI)

Rule 158. Application for license to manufacture for sale of Ayurvedic, Siddha and Unani drugs.
An application for grant or renewal of a license to manufacture for sale of any Ayurvedic, Siddha or Unani drugs shall be made in Form 24D to the State Licensing Authority (SLA). The manufacturing license is granted in Form 25D.

Rule 158B. Guidelines for issue of license with respect to patent or proprietary medicine.
For patent or proprietary ASU medicine, the applicant shall submit published scientific literature, proof of safety and effectiveness, and acute toxicity data as prescribed. Classical formulations adhering strictly to First Schedule texts are exempted from human clinical trials.

Schedule T: Good Manufacturing Practices (GMP) for Ayurvedic, Siddha and Unani Medicines.
Manufacturers must comply with Schedule T hygiene, raw material authentication, quality control testing, and batch record requirements.
""",
        ],
    },
    {
        "filename": "biological_diversity_act_2002.pdf",
        "title": "The Biological Diversity Act, 2002 & Amendment Act, 2023",
        "pages": [
            """THE BIOLOGICAL DIVERSITY ACT, 2002 (ACT NO. 18 OF 2003)
CHAPTER II: REGULATION OF ACCESS TO BIOLOGICAL DIVERSITY

Section 6. Prior approval of National Biodiversity Authority for applying for Intellectual Property Rights.
(1) No person shall apply for any intellectual property right, by whatever name called, in or outside India for any invention based on any research or information on a biological resource obtained from India, without obtaining the previous approval of the National Biodiversity Authority before making such application.
Provided that if a person applies for a patent, permission of the National Biodiversity Authority may be obtained after the acceptance of the patent but before the sealing of the patent by the patent authority concerned.
(2) The National Biodiversity Authority may, while granting the approval under this section, impose benefit sharing fee or royalty or both or impose conditions including the sharing of financial benefits arising out of the commercial utilization of such rights.

Section 19. Application for approval by National Biodiversity Authority.
Any person who intends to apply for intellectual property right in India or outside India for any invention based on biological resource shall make application in Form III with the prescribed fee.
""",
            """THE BIOLOGICAL DIVERSITY (AMENDMENT) ACT, 2023
AMENDMENT TO SECTIONS 6, 7 AND 40

Section 7. Prior intimation to State Biodiversity Board.
Provided that no intimation shall be required to be given to the State Biodiversity Board by the local people and communities of the area, including registered AYUSH practitioners (vaids, hakims), and growers of cultivated medicinal plants.

Key Highlights of 2023 Amendment:
1. Codified exemptions for traditional healers and registered AYUSH practitioners utilizing biological resources for personal practice.
2. Cultivated medicinal plants are distinguished from wild biological resources to facilitate ASU supply chains while conserving endangered wild flora.
3. Decriminalized minor non-compliances, replacing criminal penalties with civil pecuniary penalties under Section 55A.
""",
        ],
    },
    {
        "filename": "tkdl_access_policy.pdf",
        "title": "Traditional Knowledge Digital Library (TKDL) Overview & Access Policy",
        "pages": [
            """TRADITIONAL KNOWLEDGE DIGITAL LIBRARY (TKDL)
MINISTRY OF AYUSH & COUNCIL OF SCIENTIFIC AND INDUSTRIAL RESEARCH (CSIR)

1. Purpose and Defensive Prior Art Framework:
The Traditional Knowledge Digital Library (TKDL) is an Indian digital knowledge repository established to prevent misappropriation of traditional knowledge at international patent offices (biopiracy). It transcribes classical Ayurveda, Siddha, and Unani formulations from ancient Sanskrit, Arabic, Persian, and Tamil texts into five international languages: English, French, German, Japanese, and Spanish.

2. Legal Status Under International Patent Law:
Over 250,000 classical formulations documented from First Schedule authoritative texts (such as Charaka Samhita and Sushruta Samhita) are accessible to international patent examiners at the European Patent Office (EPO), United States Patent and Trademark Office (USPTO), Japan Patent Office (JPO), and IP India under non-disclosure access agreements.

3. Impact on Patent Claims:
Under Patent Cooperation Treaty (PCT) Rule 34 and Section 3(p) of the Indian Patents Act, TKDL references serve as published prior art. Patent claims attempting to monopolize known Ayurvedic churnas, bhasmas, or plant aggregations are rejected for lack of novelty and obviousness (inventive step).
""",
        ],
    },
    {
        "filename": "geographical_indications_act_1999.pdf",
        "title": "The Geographical Indications Act, 1999 & Trade Marks Act, 1999",
        "pages": [
            """THE GEOGRAPHICAL INDICATIONS OF GOODS ACT, 1999 & TRADE MARKS ACT, 1999

Section 2(1)(e). "geographical indication" in relation to goods, means an indication which identifies such goods as agricultural goods, natural goods or manufactured goods as originating in a territory or region where a given quality, reputation or other characteristic is essentially attributable to its geographical origin.

Section 9. Prohibition of registration of certain geographical indications.
A geographical indication likely to deceive or cause confusion, or contrary to any law for the time being in force, shall not be registered.

Trade Marks Act, 1999 (Sections 9 and 11) for Ayush Brands:
While classical formulation names (like Triphala Churna or Chyawanprash) are generic traditional names and cannot be monopolized as exclusive trademarks by one company, distinctive brand names, logos, and certification marks combining proprietary house marks with classical product names can be registered under Class 5 (pharmaceuticals) and Class 3 (cosmetics).
""",
        ],
    },
    {
        "filename": "ayush_aahar_regulations_2022.pdf",
        "title": "Food Safety and Standards (Ayush Aahar) Regulations, 2022",
        "pages": [
            """FOOD SAFETY AND STANDARDS (AYUSH AAHAR) REGULATIONS, 2022
GAZETTE NOTIFICATION FSSAI / MINISTRY OF AYUSH

1. Scope and Category Definition:
"Ayush Aahar" means food manufactured in accordance with the recipes or books or processes documented in the authoritative books of Ayurveda, Siddha, Unani, or Sowa-Rigpa systems specified under the First Schedule of the Drugs and Cosmetics Act, 1940. It includes foods intended for dietary sustenance or health promotion, but excludes Ayurvedic medicines and drugs covered under Schedule E of the D&C Act.

2. Regulatory Compliance:
Ayush Aahar food business operators (FBOs) must obtain FSSAI licensing and register under the specialized Ayush Aahar portal. Products must not carry medical treatment claims or disease prevention claims without clinical substantiation.

3. Mandatory Labeling and Logo:
Every package of Ayush Aahar must conspicuously display the official Ayush Aahar Logo alongside the FSSAI license number and a clear statement: "This product is an Ayush Aahar food product and not for medicinal use."
""",
        ],
    },
    {
        "filename": "wipo_cbd_treaties.pdf",
        "title": "WIPO 2024 Treaty, PCT Rules & CBD Nagoya Protocol",
        "pages": [
            """WIPO TREATY ON IP, GENETIC RESOURCES & ASSOCIATED TRADITIONAL KNOWLEDGE (2024)
& CBD NAGOYA PROTOCOL ON ACCESS AND BENEFIT-SHARING

Article 3 (WIPO 2024 Treaty). Mandatory Disclosure Requirement.
Where the claimed invention in a patent application is based on genetic resources or associated traditional knowledge, each Contracting Party shall require applicants to disclose the country of origin of the genetic resources, or the Indigenous Peoples or local community that provided the associated traditional knowledge.

Article 15 (Convention on Biological Diversity) & Nagoya Protocol:
Recognizing sovereign rights of States over natural resources, access to genetic resources and traditional knowledge for international research requires Prior Informed Consent (PIC) and Mutually Agreed Terms (MAT) for fair Access and Benefit-Sharing (ABS).

PCT Rule 34 & International Prior-Art Search (EPO / USPTO / JPO):
International Searching Authorities under the Patent Cooperation Treaty (PCT) consult the Traditional Knowledge Digital Library (TKDL) as non-patent literature prior art. Even outside India, classical churna or First Schedule formulations fail novelty and inventive-step examination when TKDL documents prior traditional use.
""",
        ],
    },
    {
        "filename": "who_ema_usp_botanical_frameworks.pdf",
        "title": "WHO, EMA (2004/24/EC) & US FDA / USP Botanical Regulatory Pathways",
        "pages": [
            """INTERNATIONAL BOTANICAL & HERBAL REGULATORY FRAMEWORKS
WHO TRADITIONAL MEDICINE STRATEGY, EMA HMPC & US FDA / USP

1. European Union — EMA Herbal Medicinal Products (Directive 2004/24/EC):
Under Article 16a of Directive 2004/24/EC (Traditional Herbal Medicinal Products), simplified registration is available for herbal products with documented safe medicinal use for at least 30 years worldwide, including at least 15 years within the European Union. Products must meet European Pharmacopoeia quality standards and GMP.

2. United States — US FDA Botanical Drug Guidance & USP Monographs:
In the US, classical Ayurvedic churnas without FDA New Drug Approval (NDA) cannot make disease cure/treatment claims; they are typically marketed as Dietary Supplements under DSHEA (1994) using United States Pharmacopeia (USP) botanical quality monographs, or evaluated via FDA Botanical Drug Development Guidance for clinical NDA/IND pathways.

3. World Health Organization (WHO) Monographs & GMP:
WHO Monographs on Selected Medicinal Plants provide harmonized scientific quality, heavy-metal, pesticide, and identity benchmarks accepted globally for cross-border herbal trade and regulatory dossiers.
""",
        ],
    },
]


def generate_all_pdfs():
    print(f"Generating statutory corpus PDFs in: {RAW_PDFS_DIR}")
    for item in CORPUS_DOCS:
        file_path = RAW_PDFS_DIR / item["filename"]
        doc = pymupdf.open()
        for page_text in item["pages"]:
            page = doc.new_page(width=595, height=842)
            page.insert_text(pymupdf.Point(50, 50), item["title"], fontsize=12, fontname="helv", color=(0.04, 0.04, 0.04))
            rect = pymupdf.Rect(50, 75, 545, 800)
            page.insert_textbox(rect, page_text.strip(), fontsize=10, fontname="helv", color=(0.07, 0.07, 0.07), lineheight=1.35)
        doc.save(str(file_path))
        print(f"Saved: {file_path.name} ({len(item['pages'])} pages)")


if __name__ == "__main__":
    generate_all_pdfs()
