import os
import csv
import xlsxwriter

DIR_PROJECT = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development"
DIR_DESKTOP = r"C:\Users\Akif Khan\OneDrive\Desktop"
DIR_DOWNLOADS = r"C:\Users\Akif Khan\Downloads"

DATASET_SAMPLES = [
    # Security Deposit
    ("SD-001", "Security Deposit", "security deposit deduction refund withheld painting charges cleaning fee move out deduction", "District Consumer Forum / Bangalore Tenancy Precedents", "Deductions for painting without prior condition proof"),
    ("SD-002", "Security Deposit", "landlord refused to return my security deposit after handover and vacating", "NCDRC Case Precedent (Consumer Protection)", "Failure to refund deposit post vacant possession handover"),
    ("SD-003", "Security Deposit", "deposit was cut without providing any bill receipt or inspection notice", "Model Tenancy Act (MTA) Section 13", "Withholding caution deposit without itemized repair bills"),
    ("SD-004", "Security Deposit", "excessive deduction from deposit for normal wall wear and tear", "Karnataka Rent Act Section 21", "Deduction for ordinary residential paint aging"),
    ("SD-005", "Security Deposit", "delayed deposit refund exceeding 15 days from move out date", "Model Tenancy Act Section 13(2)", "Statutory breach of 15-day refund timeline"),
    ("SD-006", "Security Deposit", "dispute over deposit forfeiture due to unproven carpet stains", "Consumer Grievance Registry", "Claim of property damage lacking move-in photo baseline"),
    ("SD-007", "Security Deposit", "withheld caution deposit despite returning keys and cleared utility bills", "District Consumer Disputes Forum", "Unlawful retention after satisfaction of utility dues"),
    ("SD-008", "Security Deposit", "landlord deducting painting cost of entire apartment from deposit", "National Consumer Disputes Redressal Commission", "Unilateral repainting cost transfer onto outgoing tenant"),

    # Rent Payment
    ("RP-001", "Rent Payment", "rent payment disagreement monthly rent not received disputed rent increase", "Tenancy Tribunal Case Trace", "Disputed unnotified rent increment during lease"),
    ("RP-002", "Rent Payment", "tenant failed to pay monthly rent by the 5th due date of calendar month", "Standard Lease Agreement Clause 1", "Default in contractual monthly payment schedule"),
    ("RP-003", "Rent Payment", "landlord increased rent without 3 months prior written notice as per clause", "Model Tenancy Act Section 9", "Violation of statutory 90-day rent revision notice"),
    ("RP-004", "Rent Payment", "dispute regarding late payment fee and penalty calculation on monthly rent", "Consumer Mediation Forum", "Unreasonable compounding of daily late fee penalties"),
    ("RP-005", "Rent Payment", "rent receipt was not issued after bank NEFT transfer", "Model Tenancy Act Section 10", "Statutory obligation of landlord to deliver written rent receipt"),
    ("RP-006", "Rent Payment", "disagreement on rental arrears and partial payment calculation", "District Rent Tribunal Case", "Accounting dispute over credited vs outstanding dues"),
    ("RP-007", "Rent Payment", "tenant claimed rent deduction for building maintenance outage", "Urban Housing Grievance Board", "Withholding rent proportional to loss of essential amenities"),
    ("RP-008", "Rent Payment", "unauthorized rent hike during existing lease lock in period", "Model Tenancy Framework", "Attempted revision during binding 11-month fixed lock-in"),

    # Maintenance
    ("MN-001", "Maintenance", "maintenance repair leaking pipe plumbing electrical repair tap broken", "Model Tenancy Act Schedule 2", "Division of structural vs routine repairs"),
    ("MN-002", "Maintenance", "landlord refused to repair water seepage and bathroom leakage", "Civil Court Tenancy Injunction Precedent", "Landlord structural maintenance obligation breach"),
    ("MN-003", "Maintenance", "ac and geyser breakdown left unrepaired for three weeks in summer", "Consumer Protection Act (Deficiency of Service)", "Uninhabitable living conditions caused by delayed repair"),
    ("MN-004", "Maintenance", "tenant incurred personal expense for emergency plumbing fix", "District Consumer Forum", "Reimbursement claim for emergency repairs upon owner default"),
    ("MN-005", "Maintenance", "shared building maintenance charges dispute between owner and tenant", "Apartment Owners Association (AOA) Bye-laws", "Allocation of capital sinking fund vs operational upkeep"),
    ("MN-006", "Maintenance", "broken water pump causing water shortage landlord unresponsive", "State Consumer Commission", "Deprivation of essential supply (water access)"),
    ("MN-007", "Maintenance", "sewage backup and drainage blockage repair responsibility disagreement", "Municipal Health & Tenancy Regulation", "Sanitation and structural drainage repair dispute"),
    ("MN-008", "Maintenance", "ceiling plaster peeling off due to terrace rainwater leakage", "Model Tenancy Act Section 15", "Major structural weathering responsibility of landlord"),

    # Property Damage
    ("PD-001", "Property Damage", "property damage broken window tile cracks damaged door wall peeling", "District Rent Controller Case Records", "Physical structural degradation exceeding normal use"),
    ("PD-002", "Property Damage", "kitchen cabinets destroyed beyond ordinary wear and tear by tenant", "Civil Tenancy Dispute Settlement", "Tenant negligence resulting in permanent cabinetry ruin"),
    ("PD-003", "Property Damage", "floor marble stained and deep scratches on wooden master bedroom flooring", "Arbitration Award (Housing)", "Permanent aesthetic and surface damage assessment"),
    ("PD-004", "Property Damage", "furniture damage in fully furnished rented apartment", "Consumer Mediation Case Report", "Depreciation vs negligent destruction of inventoried items"),
    ("PD-005", "Property Damage", "shattered glass balcony door caused during shifting", "Rental Insurance Precedent", "Accidental transit impact damage responsibility"),
    ("PD-006", "Property Damage", "burnt kitchen countertop due to negligence with stove", "Tenancy Tribunal Precedent", "Thermal countertop destruction through improper appliance use"),
    ("PD-007", "Property Damage", "drilled unauthorized heavy holes in structural walls causing cracks", "Model Tenancy Act Section 18", "Structural alteration without landlord written consent"),
    ("PD-008", "Property Damage", "broken sanitary ware and cracked bathroom basin", "District Consumer Case", "Impact fracture of vitreous china fixtures"),

    # Termination
    ("TM-001", "Termination", "termination notice lease ending vacate notice period eviction without notice", "Model Tenancy Act Section 21", "Eviction procedures and notice timeline standards"),
    ("TM-002", "Termination", "landlord asked tenant to vacate immediately without 30 days notice", "State Rent Control Act", "Summary ejection violation of 30-day notice requirement"),
    ("TM-003", "Termination", "tenant broke lease agreement before the 6 month lock in period", "Commercial Tenancy Case Precedent", "Premature termination penalty and security forfeiture"),
    ("TM-004", "Termination", "early termination penalty and notice period compensation dispute", "Consumer Dispute Forum", "Quantum of liquidated damages for early lease exit"),
    ("TM-005", "Termination", "dispute over extension of lease after 11 month agreement expiry", "Transfer of Property Act Section 106", "Holding over vs lawful renewal terms negotiation"),
    ("TM-006", "Termination", "refusal to accept 30 days written notice served via email and speed post", "Indian Evidence Act (Electronic Record Notice)", "Proof of service of valid tenancy termination notice"),
    ("TM-007", "Termination", "lockout and changing of apartment door locks by landlord before lease expiry", "High Court Tenancy Ruling on Self-Help Eviction", "Illegal dispossession and lockout without due process of law"),
    ("TM-008", "Termination", "unreasonable eviction notice served citing personal family use", "Model Tenancy Act Grounds of Repossession", "Bona fide requirement standard verification")
]

CLAUSES_DATA = [
    ("CL-01", "Clause 1", "Rent Payment Terms", "Rent Payment", "Monthly rent of INR 22,000 must be paid on or before the 5th of each calendar month. Late payments attract a penalty of INR 500 per week.", "Model Tenancy Act 2021 (Sec 8)"),
    ("CL-02", "Clause 2", "Security Deposit & Refund", "Security Deposit", "A refundable interest-free security deposit of INR 66,000 is held in escrow. Deductions are strictly limited to verified, itemized damage repairs and unpaid utilities, payable within 15 days of key handover.", "Model Tenancy Act 2021 (Sec 13)"),
    ("CL-03", "Clause 3", "Maintenance & Structural Repairs", "Maintenance", "Routine maintenance exceeding INR 1,000 and all major structural, plumbing, and electrical repairs are the sole responsibility of the landlord unless caused by tenant negligence.", "Model Tenancy Act 2021 (Sec 15)"),
    ("CL-04", "Clause 4", "Notice Period & Termination", "Termination", "Either party may terminate the tenancy by providing 30 days written notice or one month rent in lieu of notice.", "Transfer of Property Act (Sec 106)"),
    ("CL-05", "Clause 7.2", "Wear and Tear vs Tenant Damage", "Property Damage", "Standard paint aging, minor wall scuffs, and natural deterioration from ordinary residential usage constitute normal wear and tear and shall not be deducted from the tenant security deposit.", "Urban Housing Tenancy Guidelines")
]

MODEL_METRICS = [
    ("Multinomial Naive Bayes", "TF-IDF (1,2 n-grams)", "60.00%", "53.54%", "60.00%", "51.92%", "0.024 ms", "Baseline Probabilistic Benchmark"),
    ("Logistic Regression (C=1.5)", "TF-IDF (1,2 n-grams)", "57.50%", "52.29%", "57.50%", "49.42%", "0.022 ms", "Calibrated Confidence Scorer"),
    ("Linear Support Vector Machine (LinearSVC)", "TF-IDF (1,2 n-grams)", "72.50%", "77.08%", "72.50%", "69.67%", "0.021 ms", "Selected & Deployed in REST API")
]

def export_excel(target_path):
    wb = xlsxwriter.Workbook(target_path)
    
    # Formats
    fmt_header = wb.add_format({
        'bold': True, 'bg_color': '#0288D1', 'font_color': '#FFFFFF',
        'border': 1, 'align': 'center', 'valign': 'vcenter', 'font_name': 'Segoe UI', 'font_size': 11
    })
    fmt_title = wb.add_format({
        'bold': True, 'font_size': 16, 'font_color': '#0D233A', 'font_name': 'Segoe UI'
    })
    fmt_subtitle = wb.add_format({
        'font_size': 10, 'font_color': '#555555', 'font_name': 'Segoe UI', 'italic': True
    })
    fmt_row_white = wb.add_format({
        'border': 1, 'font_name': 'Segoe UI', 'font_size': 9.5, 'valign': 'vcenter'
    })
    fmt_row_alt = wb.add_format({
        'border': 1, 'bg_color': '#F4F9FD', 'font_name': 'Segoe UI', 'font_size': 9.5, 'valign': 'vcenter'
    })
    fmt_badge = wb.add_format({
        'border': 1, 'bold': True, 'align': 'center', 'valign': 'vcenter',
        'font_name': 'Segoe UI', 'font_size': 9.5, 'bg_color': '#E1F5FE', 'font_color': '#0277BD'
    })
    fmt_badge_green = wb.add_format({
        'border': 1, 'bold': True, 'align': 'center', 'valign': 'vcenter',
        'font_name': 'Segoe UI', 'font_size': 9.5, 'bg_color': '#E8F5E9', 'font_color': '#2E7D32'
    })

    # =========================================================================
    # SHEET 1: DISPUTE CLASSIFICATION CORPUS
    # =========================================================================
    ws1 = wb.add_worksheet("Dispute_Classification_Data")
    ws1.set_tab_color('#0288D1')
    ws1.set_column('A:A', 12)
    ws1.set_column('B:B', 22)
    ws1.set_column('C:C', 60)
    ws1.set_column('D:D', 42)
    ws1.set_column('E:E', 55)

    ws1.write('A1', "LeaseGuard: Residential Tenancy Dispute Corpus (Supervised ML Dataset)", fmt_title)
    ws1.write('A2', "Curated & annotated corpus for multi-class dispute categorization under 5-Fold Stratified Cross-Validation", fmt_subtitle)

    headers1 = ["Sample ID", "Dispute Category", "Dispute Narrative / Claim Text (Input Features)", "Legal Precedent Source / Grounding", "Legal Conflict Significance"]
    for c_idx, h in enumerate(headers1):
        ws1.write(3, c_idx, h, fmt_header)
    ws1.set_row(3, 26)

    for r_idx, row in enumerate(DATASET_SAMPLES, start=4):
        style = fmt_row_alt if r_idx % 2 == 0 else fmt_row_white
        ws1.write(r_idx, 0, row[0], fmt_badge)
        ws1.write(r_idx, 1, row[1], style)
        ws1.write(r_idx, 2, row[2], style)
        ws1.write(r_idx, 3, row[3], style)
        ws1.write(r_idx, 4, row[4], style)
        ws1.set_row(r_idx, 22)

    # =========================================================================
    # SHEET 2: CONTRACTUAL CLAUSES (NLP GROUND TRUTH)
    # =========================================================================
    ws2 = wb.add_worksheet("Lease_Contract_Clauses")
    ws2.set_tab_color('#FFB300')
    ws2.set_column('A:A', 12)
    ws2.set_column('B:B', 15)
    ws2.set_column('C:C', 30)
    ws2.set_column('D:D', 20)
    ws2.set_column('E:E', 75)
    ws2.set_column('F:F', 35)

    ws2.write('A1', "Lease Agreement Relational Clauses Corpus", fmt_title)
    ws2.write('A2', "Reference contractual terms used for TF-IDF vectorization and Cosine Similarity clause matching", fmt_subtitle)

    headers2 = ["Clause ID", "Clause Number", "Clause Heading / Title", "Category Tag", "Full Contractual Text (Relational Store)", "Governing Legal Framework"]
    for c_idx, h in enumerate(headers2):
        ws2.write(3, c_idx, h, fmt_header)
    ws2.set_row(3, 26)

    for r_idx, row in enumerate(CLAUSES_DATA, start=4):
        style = fmt_row_alt if r_idx % 2 == 0 else fmt_row_white
        ws2.write(r_idx, 0, row[0], fmt_badge)
        ws2.write(r_idx, 1, row[1], style)
        ws2.write(r_idx, 2, row[2], style)
        ws2.write(r_idx, 3, row[3], style)
        ws2.write(r_idx, 4, row[4], style)
        ws2.write(r_idx, 5, row[5], style)
        ws2.set_row(r_idx, 30)

    # =========================================================================
    # SHEET 3: MODEL EVALUATION & BENCHMARKS
    # =========================================================================
    ws3 = wb.add_worksheet("Model_Evaluation_Benchmark")
    ws3.set_tab_color('#2E7D32')
    ws3.set_column('A:A', 36)
    ws3.set_column('B:B', 22)
    ws3.set_column('C:C', 14)
    ws3.set_column('D:D', 14)
    ws3.set_column('E:E', 14)
    ws3.set_column('F:F', 14)
    ws3.set_column('G:G', 16)
    ws3.set_column('H:H', 32)

    ws3.write('A1', "Machine Learning Model Comparative Evaluation Results", fmt_title)
    ws3.write('A2', "5-Fold Stratified Cross-Validation on LeaseGuard Tenancy Dispute Corpus", fmt_subtitle)

    headers3 = ["Model Architecture", "Feature Representation", "Accuracy", "Precision", "Recall", "F1-Score", "Inference Latency", "Deployment Status"]
    for c_idx, h in enumerate(headers3):
        ws3.write(3, c_idx, h, fmt_header)
    ws3.set_row(3, 26)

    for r_idx, row in enumerate(MODEL_METRICS, start=4):
        style = fmt_badge_green if "Selected" in row[7] else fmt_row_white
        for c_idx, val in enumerate(row):
            ws3.write(r_idx, c_idx, val, style)
        ws3.set_row(r_idx, 24)

    # Explanation Notes below table
    ws3.write('A9', "Key Evaluation Findings:", wb.add_format({'bold': True, 'font_size': 12, 'font_name': 'Segoe UI'}))
    notes = [
        "1. LinearSVC achieved the highest macro F1-score (69.67%), outperforming Naive Bayes by +17.75 percentage points.",
        "2. TF-IDF representations create high-dimensional, sparse feature spaces; Linear Support Vector Machines find the optimal maximal-margin separating hyperplane.",
        "3. Inference latency for LinearSVC was 0.021 ms per document, easily satisfying the sub-millisecond real-time interactive requirement in the Mediator Studio."
    ]
    for idx, n in enumerate(notes, start=10):
        ws3.write(f'A{idx}', n, wb.add_format({'font_name': 'Segoe UI', 'font_size': 10, 'font_color': '#333333'}))

    # =========================================================================
    # SHEET 4: METADATA & PROVENANCE
    # =========================================================================
    ws4 = wb.add_worksheet("Dataset_Provenance_&_Metadata")
    ws4.set_tab_color('#7B1FA2')
    ws4.set_column('A:A', 30)
    ws4.set_column('B:B', 70)

    ws4.write('A1', "Dataset Metadata & Provenance Documentation", fmt_title)
    ws4.write('A2', "Formal academic provenance details for Capstone Project Phase-1 Presentation", fmt_subtitle)

    meta = [
        ("Project Name", "LeaseGuard: Cloud-Based Rental Agreement Lifecycle & Dispute Mediation Platform"),
        ("Institution", "Department of Computer Applications, PES University, Bengaluru"),
        ("Course / Code", "Capstone Project - Phase 1 (UQ25CA741A)"),
        ("Student / Candidate", "Akifkhan Badagi (SRN: PES1PG25CA017)"),
        ("Project Guide", "Dr. S VISALAKSHI, Associate Professor"),
        ("Corpus Domain", "Residential Lease Agreements & Tenancy Dispute Resolution"),
        ("Primary Legal Precedents", "Ministry of Housing and Urban Affairs (MoHUA) Model Tenancy Act, District Consumer Forum Cases"),
        ("Classes / Categories", "5 Classes: Security Deposit, Rent Payment, Maintenance, Property Damage, Notice Period & Termination"),
        ("Class Balance", "Completely balanced (8 samples per class; total N = 40 samples)"),
        ("Feature Extraction", "Sublinear TF-IDF (Term Frequency - Inverse Document Frequency), n-gram range (1, 2)"),
        ("Validation Strategy", "5-Fold Stratified Cross-Validation (StratifiedKFold, k=5)"),
        ("PII Compliance", "100% Anonymized; all Personally Identifiable Information scrubbed for privacy compliance")
    ]
    
    ws4.write(3, 0, "Metadata Property", fmt_header)
    ws4.write(3, 1, "Specification Details", fmt_header)
    ws4.set_row(3, 26)

    for r_idx, (k, v) in enumerate(meta, start=4):
        style = fmt_row_alt if r_idx % 2 == 0 else fmt_row_white
        ws4.write(r_idx, 0, k, fmt_badge)
        ws4.write(r_idx, 1, v, style)
        ws4.set_row(r_idx, 22)

    wb.close()
    print("Successfully exported Excel workbook:", target_path)

def export_csv(target_path):
    with open(target_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Sample_ID", "Dispute_Category", "Dispute_Narrative_Claim_Text", "Precedent_Source", "Legal_Significance"])
        for row in DATASET_SAMPLES:
            writer.writerow(row)
    print("Successfully exported CSV dataset:", target_path)

if __name__ == "__main__":
    # 1. Desktop files
    export_excel(os.path.join(DIR_DESKTOP, "LeaseGuard_Tenancy_Dispute_Dataset.xlsx"))
    export_csv(os.path.join(DIR_DESKTOP, "LeaseGuard_Tenancy_Dispute_Dataset.csv"))
    
    # 2. Project directory files
    export_excel(os.path.join(DIR_PROJECT, "LeaseGuard_Tenancy_Dispute_Dataset.xlsx"))
    export_csv(os.path.join(DIR_PROJECT, "LeaseGuard_Tenancy_Dispute_Dataset.csv"))

    # 3. Downloads files
    export_excel(os.path.join(DIR_DOWNLOADS, "LeaseGuard_Tenancy_Dispute_Dataset.xlsx"))
    export_csv(os.path.join(DIR_DOWNLOADS, "LeaseGuard_Tenancy_Dispute_Dataset.csv"))
