"""Generate a 10-page fictional sample insurance policy PDF for InsureAI development."""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors

OUTPUT_PATH = Path(__file__).resolve().parents[2] / "sample-data" / "insureai-health-secure-gold-sample.pdf"

PAGES: list[tuple[str, list[str]]] = [
    (
        "SECTION 1 — INTRODUCTION & POLICY OVERVIEW",
        [
            "DEMONSTRATION ONLY — FICTIONAL SAMPLE POLICY. This document is generated purely for software development and testing inside InsureAI. It does not constitute real insurance advice, coverage, or an offer of insurance.",
            "Policy Name: InsureAI Health Secure Gold — Sample Policy (Version 2026.1).",
            "Category: HEALTH | Document Type: POLICY | Effective From: 2026-01-01 to 2026-12-31.",
            "InsureAI Health Secure Gold provides inpatient hospitalization coverage, day-care procedures, maternity benefits (subject to waiting periods), pre- and post-hospitalization expenses, and cashless/reimbursement claim options at network and non-network hospitals.",
            "Base Sum Insured Options: INR 5,00,000, INR 10,00,000, and INR 20,00,000 per policy year.",
        ],
    ),
    (
        "SECTION 2 — POLICY DEFINITIONS",
        [
            "1. Pre-Existing Disease (PED): Any condition, ailment, injury, or disease diagnosed by a physician within 36 months prior to the effective date of the first policy issued by the insurer.",
            "2. Waiting Period: The specified continuous coverage duration during which certain benefits or conditions are not payable under the policy.",
            "3. Cashless Facility: Direct settlement of admissible hospitalization expenses by the insurer/TPA to an empanelled Network Hospital.",
            "4. Reimbursement Claim: Settlement of admissible expenses directly to the policyholder after discharge and submission of required documents.",
            "5. Medically Necessary Treatment: Any treatment, test, medication, or stay in hospital required for the diagnosis or treatment of a covered illness or injury, certified by a qualified medical practitioner.",
            "6. Reasonable and Customary Charges: Charges for services or supplies that are the standard charges for the specific provider and consistent with the prevailing charges in the geographical area.",
        ],
    ),
    (
        "SECTION 3 — HOSPITALIZATION COVERAGE",
        [
            "Inpatient Hospitalization: Covers room rent, boarding, nursing expenses, ICU charges, surgeon fees, anesthetist fees, blood, oxygen, operating theater charges, surgical appliances, medicines, and diagnostic tests when hospitalization exceeds 24 consecutive hours.",
            "Room Rent Limit: Single private A/C room up to the sum insured for policies of INR 10,00,000 and above; up to 1% of sum insured per day for INR 5,00,000 plans.",
            "Pre-Hospitalization Expenses: Medical expenses incurred up to 30 days immediately prior to the date of hospitalization for the same condition.",
            "Post-Hospitalization Expenses: Medical expenses incurred up to 60 days immediately after discharge from the hospital for the same condition.",
            "Day-Care Procedures: Covers 450+ listed procedures requiring less than 24 hours of hospitalization due to technological advancement, such as cataract surgery, dialysis, and chemotherapy.",
            "Ambulance Charges: Up to INR 2,500 per hospitalization event for road ambulance transport to the nearest hospital.",
        ],
    ),
    (
        "SECTION 4 — MATERNITY BENEFITS",
        [
            "Maternity Expenses Covered: Normal delivery, caesarean (C-section) delivery, and medically necessary termination of pregnancy as advised by a licensed obstetrician.",
            "Maternity Waiting Period: A waiting period of 24 months of continuous coverage under this policy applies before maternity benefits become eligible.",
            "Maximum Maternity Benefit Limit: The maximum maternity benefit payable is INR 50,000 per delivery, inclusive of pre-natal and post-natal expenses related to the delivery.",
            "Delivery Limit: Coverage is restricted to a maximum of two (2) live deliveries during the lifetime of the insured person under this policy.",
            "Newborn Baby Cover: Covered from Day 1 up to the maternity sub-limit for medically necessary inpatient hospitalization caused by illness or injury within the first 90 days.",
            "Note: Routine vaccination schedules and non-medical nursery charges beyond 90 days are excluded unless an optional rider is active.",
        ],
    ),
    (
        "SECTION 5 — WAITING PERIODS SUMMARY",
        [
            "Initial Waiting Period: 30 days from the first policy start date for all illnesses, except accidental injuries which are covered from Day 1.",
            "Pre-Existing Diseases (PED) Waiting Period: 36 months of continuous coverage.",
            "Maternity Benefit Waiting Period: 24 months of continuous coverage.",
            "Specified Illness Waiting Period: 24 months for cataract, hernia, hydrocele, benign prostatic hypertrophy, sinusitis, tonsillitis, gallstones, kidney stones, joint replacement (unless due to accident), and spinal disorders.",
            "Continuous Coverage Rule: Waiting periods are waived proportionally only upon uninterrupted annual renewal without break in policy coverage.",
        ],
    ),
    (
        "SECTION 6 — PRE-EXISTING DISEASE CONDITIONS",
        [
            "Pre-existing diseases such as diabetes, hypertension, asthma, or thyroid disorders are covered ONLY after completing 36 months of continuous coverage under this policy.",
            "Full Disclosure Requirement: All known pre-existing conditions must be honestly disclosed at the time of proposal. Non-disclosure of material facts may lead to claim rejection or policy cancellation.",
            "Acute Complications: Complications directly arising from an undisclosed pre-existing condition during the 36-month waiting period are not payable.",
            "Portability Credit: Insured members porting from an equivalent prior health policy may carry forward accrued waiting period credits subject to underwriting verification.",
        ],
    ),
    (
        "SECTION 7 — DENTAL COVERAGE & CONDITIONS",
        [
            "General Dental Rule: Routine dental treatment, scaling, polishing, braces, dentures, crowns, implants, and orthodontic procedures are NOT covered under the base policy.",
            "Covered Exception: Dental treatment IS covered only when it is necessitated by a bodily injury caused by an accident and requires inpatient hospitalization exceeding 24 hours.",
            "Outpatient Dental Surgery: Minor outpatient dental procedures are excluded unless explicitly covered by a separate Dental Care Rider.",
            "Cosmetic Dental Work: Teeth whitening, veneers, and smile-designing procedures are strictly excluded under all plans.",
        ],
    ),
    (
        "SECTION 8 — GENERAL EXCLUSIONS",
        [
            "The following items and treatments are strictly excluded from coverage under InsureAI Health Secure Gold:",
            "1. Cosmetic or Plastic Surgery: Any cosmetic, aesthetic, or plastic surgery unless medically necessary for reconstruction following an accident, burn, or cancer treatment.",
            "2. Weight-Loss & Obesity Treatments: Bariatric surgery, liposuction, and weight-control programs unless specific severe BMI and comorbidity criteria are met and pre-authorized.",
            "3. Experimental or Unproven Treatments: Stem-cell therapies (except approved bone marrow transplants) and unproven procedures lacking clinical validation.",
            "4. Self-Inflicted Injuries & Substance Abuse: Injuries resulting from intentional self-harm, suicide attempts, alcohol abuse, or illegal drug use.",
            "5. Non-Medical Consumables: Registration fees, admission charges, toiletries, diapers, gloves, masks, and administrative service charges.",
            "6. War & Hazardous Activities: Injuries sustained during war, invasion, nuclear hazard, or participation in professional adventure/extreme sports.",
            "7. Routine Health Check-ups & Glasses: Corrective lenses, spectacles, contact lenses, and hearing aids.",
        ],
    ),
    (
        "SECTION 9 — REIMBURSEMENT & CASHLESS CLAIM PROCEDURES",
        [
            "A. Cashless Hospitalization Procedure (Network Hospitals):",
            "Step 1: Select an empanelled Network Hospital and present your InsureAI Health Card along with a valid government photo ID at the insurance desk.",
            "Step 2: For planned hospitalizations, submit the Cashless Pre-Authorization Form at least 48 hours before admission. For emergencies, notify within 24 hours of admission.",
            "Step 3: The insurer/TPA reviews medical documents and issues an approval letter, query, or denial. Approval is subject to policy terms and limits.",
            "Step 4: Upon discharge, the insurer settles the admissible bill directly with the hospital; the policyholder pays only non-payable items and deductibles.",
            "B. Reimbursement Claim Procedure (Non-Network or Unapproved Cashless):",
            "Step 1: Notify the support team within 24 hours of emergency admission or 48 hours prior to planned admission.",
            "Step 2: Settle hospital bills directly upon discharge and collect all original itemized bills, receipts, and medical records.",
            "Step 3: Submit the completed Claim Form and all required documents within 30 days of hospital discharge.",
            "Step 4: Claim assessment is typically completed within 15 working days of receiving all complete documents. Admissible amounts are transferred via NEFT.",
        ],
    ),
    (
        "SECTION 10 — REQUIRED DOCUMENTS & FREQUENTLY ASKED QUESTIONS",
        [
            "Required Documents for Reimbursement Claims:",
            "- Duly filled and signed Claim Form (Parts A and B).",
            "- Original hospital discharge summary and detailed case sheet.",
            "- Original itemized hospital final bill with payment receipts.",
            "- Original pharmacy bills supported by doctor prescriptions.",
            "- All diagnostic test reports (lab, X-ray, MRI, CT scan) with original bills and doctor advice.",
            "- Cancelled cheque or bank account proof (IFSC and account number) for NEFT payout.",
            "- Valid photo ID proof of the policyholder/patient; FIR/MLC copy in case of road traffic accident.",
            "Frequently Asked Questions:",
            "Q: What is the maternity waiting period? A: 24 months of continuous coverage.",
            "Q: What is the maximum maternity benefit? A: INR 50,000 per delivery, for up to 2 live deliveries.",
            "Q: Are pre-existing diseases covered? A: Yes, after a 36-month continuous waiting period, provided they were disclosed.",
            "Q: Is cosmetic surgery covered? A: No, cosmetic surgery is excluded unless required for reconstruction after an accident, burn, or cancer treatment.",
            "Q: How can I confirm claim approval? A: Final claim approval depends on policy terms, waiting periods, exclusions, and medical review. InsureAI cannot guarantee approval.",
        ],
    ),
]


def build_sample_pdf(output_path: Path = OUTPUT_PATH) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="InsureAI Health Secure Gold - Sample Policy",
        author="InsureAI Demo Generator",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleStyle", parent=styles["Heading1"], fontSize=16, spaceAfter=12, textColor=colors.HexColor("#1E3A8A")
    )
    heading_style = ParagraphStyle(
        "HeadingStyle", parent=styles["Heading2"], fontSize=13, spaceBefore=6, spaceAfter=10, textColor=colors.HexColor("#111827")
    )
    body_style = ParagraphStyle(
        "BodyStyle", parent=styles["Normal"], fontSize=10.5, leading=15, spaceAfter=8, textColor=colors.HexColor("#1F2937")
    )
    banner_style = ParagraphStyle(
        "BannerStyle", parent=styles["Normal"], fontSize=9, textColor=colors.HexColor("#64748B"), spaceAfter=12
    )

    story = []
    for idx, (heading, paragraphs) in enumerate(PAGES):
        if idx == 0:
            story.append(Paragraph("InsureAI Health Secure Gold — Sample Policy (2026)", title_style))
            story.append(Paragraph("FICTIONAL SAMPLE DOCUMENT — FOR DEVELOPMENT AND DEMONSTRATION ONLY", banner_style))

        story.append(Paragraph(heading, heading_style))
        for p in paragraphs:
            story.append(Paragraph(p, body_style))

        if idx == 4:
            table_data = [
                ["Benefit / Condition", "Waiting Period", "Key Limit"],
                ["Initial Illness Waiting Period", "30 days", "Accidents covered from Day 1"],
                ["Maternity Benefits", "24 months", "INR 50,000 per delivery (max 2)"],
                ["Pre-Existing Diseases (PED)", "36 months", "Must be disclosed at proposal"],
                ["Specified Illnesses (e.g. Cataract)", "24 months", "Up to Sum Insured"],
            ]
            t = Table(table_data, colWidths=[6.5 * cm, 3.8 * cm, 6.2 * cm])
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFF6FF")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                        ("PADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            story.append(Spacer(1, 0.3 * cm))
            story.append(t)

        if idx < len(PAGES) - 1:
            story.append(PageBreak())

    doc.build(story)
    return output_path


if __name__ == "__main__":
    path = build_sample_pdf()
    print(f"Generated sample PDF: {path}")
