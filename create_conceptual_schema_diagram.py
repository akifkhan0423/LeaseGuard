import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_PATH = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\diagram_conceptual_schema_widescreen.png"
ARTIFACT_PATH = r"C:\Users\Akif Khan\.gemini\antigravity\brain\fa38f33a-d668-4a1f-81c1-a5cc33d03267\diagram_conceptual_schema_widescreen.png"

def create_conceptual_schema():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    fig.patch.set_facecolor('#ffffff')

    DARK_NAVY = "#0a2540"
    PRIMARY_BLUE = "#0288d1"
    ORANGE = "#ea580c"
    PURPLE = "#7c3aed"
    GREEN = "#059669"
    AMBER = "#d97706"

    # ==========================================
    # 0. HEADER BANNER
    # ==========================================
    title_box = patches.FancyBboxPatch((0.5, 8.22), 15.0, 0.58,
                                      boxstyle="round,pad=0.08,rounding_size=0.08",
                                      facecolor=DARK_NAVY, edgecolor="none")
    ax.add_patch(title_box)
    ax.text(8.0, 8.51, "Database Design: Conceptual Schema (Entity-Relationship Topology & Business Rules)",
            color="white", fontsize=15.0, fontweight="bold", ha="center", va="center", family="sans-serif")

    # ==========================================
    # TOP ROW ENTITIES
    # ==========================================

    # 1. USER
    u_box = patches.FancyBboxPatch((0.6, 4.5), 3.4, 3.40,
                                  boxstyle="round,pad=0.08,rounding_size=0.08",
                                  facecolor="#f0f7fc", edgecolor=PRIMARY_BLUE, linewidth=1.8)
    ax.add_patch(u_box)
    u_pill = patches.FancyBboxPatch((0.8, 7.42), 3.0, 0.36,
                                   boxstyle="round,pad=0.05,rounding_size=0.06",
                                   facecolor=PRIMARY_BLUE, edgecolor="none")
    ax.add_patch(u_pill)
    ax.text(2.3, 7.60, "USER (Identity / RBAC)", color="white", fontsize=10, fontweight="bold", ha="center", va="center")

    user_attrs = [
        "PK  user_id : SERIAL",
        "UK  email : VARCHAR(255)",
        "•  name : VARCHAR(255)",
        "•  password_hash : VARCHAR",
        "•  role : VARCHAR(50) [CHECK]",
        "    ('Tenant', 'Landlord',",
        "     'Mediator', 'Admin')",
        "•  phone : VARCHAR(50)",
        "•  created_at : TIMESTAMP"
    ]
    for i, a in enumerate(user_attrs):
        clr = "#b91c1c" if a.startswith("PK") else "#0369a1" if a.startswith("UK") else "#334155"
        wt = "bold" if a.startswith("PK") or a.startswith("UK") else "normal"
        ax.text(0.85, 7.12 - i*0.27, a, color=clr, fontsize=8.0, fontweight=wt, va="center", family="monospace")

    # 2. AGREEMENT
    agr_box = patches.FancyBboxPatch((6.2, 4.5), 3.6, 3.40,
                                    boxstyle="round,pad=0.08,rounding_size=0.08",
                                    facecolor="#f0fdf4", edgecolor=GREEN, linewidth=1.8)
    ax.add_patch(agr_box)
    agr_pill = patches.FancyBboxPatch((6.4, 7.42), 3.2, 0.36,
                                     boxstyle="round,pad=0.05,rounding_size=0.06",
                                     facecolor=GREEN, edgecolor="none")
    ax.add_patch(agr_pill)
    ax.text(8.0, 7.60, "AGREEMENT (Lease & Escrow)", color="white", fontsize=10, fontweight="bold", ha="center", va="center")

    agr_attrs = [
        "PK  agreement_id : SERIAL",
        "UK  code : VARCHAR(50)",
        "FK  landlord_id : INT (users)",
        "FK  tenant_id : INT (users)",
        "•  property_address : TEXT",
        "•  monthly_rent : DECIMAL",
        "•  deposit : DECIMAL (Escrow)",
        "•  status : VARCHAR(50)",
        "•  start_date / end_date : DATE"
    ]
    for i, a in enumerate(agr_attrs):
        clr = "#b91c1c" if a.startswith("PK") else "#0369a1" if a.startswith("UK") or a.startswith("FK") else "#334155"
        wt = "bold" if a.startswith("PK") or a.startswith("UK") or a.startswith("FK") else "normal"
        ax.text(6.45, 7.12 - i*0.27, a, color=clr, fontsize=8.0, fontweight=wt, va="center", family="monospace")

    # 3. CLAUSE
    c_box = patches.FancyBboxPatch((11.8, 4.5), 3.6, 3.40,
                                  boxstyle="round,pad=0.08,rounding_size=0.08",
                                  facecolor="#f8fafc", edgecolor="#475569", linewidth=1.8)
    ax.add_patch(c_box)
    c_pill = patches.FancyBboxPatch((12.0, 7.42), 3.2, 0.36,
                                   boxstyle="round,pad=0.05,rounding_size=0.06",
                                   facecolor="#475569", edgecolor="none")
    ax.add_patch(c_pill)
    ax.text(13.6, 7.60, "CLAUSE (MTA Terms)", color="white", fontsize=10, fontweight="bold", ha="center", va="center")

    c_attrs = [
        "PK  clause_id : SERIAL",
        "FK  agreement_id : INT (agr)",
        "•  clause_no : INT",
        "•  title : VARCHAR(255)",
        "•  clause_text : TEXT",
        "•  category : VARCHAR(100)",
        "    ('Deposit Refund',",
        "     'Damage Deduction',",
        "     'Maintenance & Repairs')"
    ]
    for i, a in enumerate(c_attrs):
        clr = "#b91c1c" if a.startswith("PK") else "#0369a1" if a.startswith("FK") else "#334155"
        wt = "bold" if a.startswith("PK") or a.startswith("FK") else "normal"
        ax.text(12.05, 7.12 - i*0.27, a, color=clr, fontsize=8.0, fontweight=wt, va="center", family="monospace")

    # --- TOP RELATIONSHIPS ---
    # USER -> Authors/Signs -> AGREEMENT
    ax.annotate("", xy=(4.3, 6.2), xytext=(4.0, 6.2),
                arrowprops=dict(arrowstyle="-", color=DARK_NAVY, lw=1.8))
    rel1 = patches.FancyBboxPatch((4.3, 5.85), 1.6, 0.70,
                                  boxstyle="round,pad=0.04,rounding_size=0.06",
                                  facecolor="#e0f2fe", edgecolor=PRIMARY_BLUE, linewidth=1.4)
    ax.add_patch(rel1)
    ax.text(5.1, 6.30, "authors (1:N)", color="#0369a1", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(5.1, 6.05, "signs (1:N)", color="#0369a1", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.annotate("", xy=(6.2, 6.2), xytext=(5.9, 6.2),
                arrowprops=dict(arrowstyle="->", color=DARK_NAVY, lw=1.8, mutation_scale=12))

    # AGREEMENT -> Contains -> CLAUSE
    ax.annotate("", xy=(10.0, 6.2), xytext=(9.8, 6.2),
                arrowprops=dict(arrowstyle="-", color=DARK_NAVY, lw=1.8))
    rel2 = patches.FancyBboxPatch((10.0, 5.92), 1.5, 0.55,
                                  boxstyle="round,pad=0.04,rounding_size=0.06",
                                  facecolor="#f1f5f9", edgecolor="#475569", linewidth=1.4)
    ax.add_patch(rel2)
    ax.text(10.75, 6.28, "contains", color="#334155", fontsize=8.0, fontweight="bold", ha="center", va="center")
    ax.text(10.75, 6.07, "(1 : N)", color="#64748b", fontsize=7.2, fontweight="bold", ha="center", va="center")
    ax.annotate("", xy=(11.8, 6.2), xytext=(11.5, 6.2),
                arrowprops=dict(arrowstyle="->", color=DARK_NAVY, lw=1.8, mutation_scale=12))

    # ==========================================
    # BOTTOM ROW ENTITIES
    # ==========================================

    # 4. AUDIT & EVENTS (Far Left)
    aud_box = patches.FancyBboxPatch((0.6, 0.45), 2.8, 3.35,
                                    boxstyle="round,pad=0.08,rounding_size=0.08",
                                    facecolor="#f0fdf4", edgecolor=GREEN, linewidth=1.6)
    ax.add_patch(aud_box)
    aud_pill = patches.FancyBboxPatch((0.75, 3.32), 2.5, 0.36,
                                     boxstyle="round,pad=0.05,rounding_size=0.06",
                                     facecolor=GREEN, edgecolor="none")
    ax.add_patch(aud_pill)
    ax.text(2.0, 3.50, "AUDIT & EVENTS", color="white", fontsize=9.5, fontweight="bold", ha="center", va="center")

    aud_attrs = [
        "audit_log : TABLE",
        "  PK log_id : SERIAL",
        "  FK user_id : INT",
        "  • action : VARCHAR",
        "  • entity_type : VARCHAR",
        "  • details : TEXT",
        "  • timestamp : TIME",
        "",
        "message : TABLE",
        "  PK message_id : SERIAL",
        "  FK dispute_id : INT",
        "  FK sender_id : INT",
        "  • body : TEXT"
    ]
    for i, a in enumerate(aud_attrs):
        clr = "#b91c1c" if "PK" in a else "#0369a1" if "FK" in a else "#166534" if "TABLE" in a else "#475569"
        wt = "bold" if "TABLE" in a or "PK" in a or "FK" in a else "normal"
        ax.text(0.80, 3.08 - i*0.21, a, color=clr, fontsize=7.5, fontweight=wt, va="center", family="monospace")

    # 5. DISPUTE (Center-Left)
    d_box = patches.FancyBboxPatch((3.9, 0.45), 3.9, 3.35,
                                  boxstyle="round,pad=0.08,rounding_size=0.08",
                                  facecolor="#fff7ed", edgecolor=ORANGE, linewidth=1.8)
    ax.add_patch(d_box)
    d_pill = patches.FancyBboxPatch((4.1, 3.32), 3.5, 0.36,
                                   boxstyle="round,pad=0.05,rounding_size=0.06",
                                   facecolor=ORANGE, edgecolor="none")
    ax.add_patch(d_pill)
    ax.text(5.85, 3.50, "DISPUTE (ODR Case File)", color="white", fontsize=10, fontweight="bold", ha="center", va="center")

    disp_attrs = [
        "PK  dispute_id : SERIAL",
        "UK  code : VARCHAR(50) (DSP-xxx)",
        "FK  agreement_id : INT (agr)",
        "FK  raised_by : INT (users)",
        "FK  mediator_id : INT (users)",
        "•  category : VARCHAR(100)",
        "•  amount : DECIMAL (Claim ₹)",
        "•  status : VARCHAR(50) [CHECK]",
        "    ('OPEN', 'REVIEW', 'RESOLVED')",
        "•  outcome : TEXT (Binding ruling)"
    ]
    for i, a in enumerate(disp_attrs):
        clr = "#b91c1c" if a.startswith("PK") else "#0369a1" if a.startswith("UK") or a.startswith("FK") else "#334155"
        wt = "bold" if a.startswith("PK") or a.startswith("UK") or a.startswith("FK") else "normal"
        ax.text(4.15, 3.08 - i*0.26, a, color=clr, fontsize=7.8, fontweight=wt, va="center", family="monospace")

    # 6. EVIDENCE (Center-Right)
    ev_box = patches.FancyBboxPatch((8.4, 0.45), 3.7, 3.35,
                                   boxstyle="round,pad=0.08,rounding_size=0.08",
                                   facecolor="#fefce8", edgecolor=AMBER, linewidth=1.8)
    ax.add_patch(ev_box)
    ev_pill = patches.FancyBboxPatch((8.6, 3.32), 3.3, 0.36,
                                    boxstyle="round,pad=0.05,rounding_size=0.06",
                                    facecolor=AMBER, edgecolor="none")
    ax.add_patch(ev_pill)
    ax.text(10.25, 3.50, "EVIDENCE (Cryptographic Vault)", color="white", fontsize=10, fontweight="bold", ha="center", va="center")

    ev_attrs = [
        "PK  evidence_id : SERIAL",
        "UK  code : VARCHAR(50) (EV-xxx)",
        "FK  dispute_id : INT (dispute)",
        "FK  uploaded_by : INT (users)",
        "•  file_name : VARCHAR(255)",
        "•  sha256 : CHAR(64) [Tamper-Proof]",
        "•  type : VARCHAR(50)",
        "    ('Visual', 'Financial', 'Doc')",
        "•  status : VARCHAR(50) [Verified]",
        "•  uploaded_at : TIMESTAMP"
    ]
    for i, a in enumerate(ev_attrs):
        clr = "#b91c1c" if a.startswith("PK") else "#0369a1" if a.startswith("UK") or a.startswith("FK") else "#334155"
        wt = "bold" if a.startswith("PK") or a.startswith("UK") or a.startswith("FK") else "normal"
        ax.text(8.65, 3.08 - i*0.26, a, color=clr, fontsize=7.8, fontweight=wt, va="center", family="monospace")

    # 7. ML_RESULT (Far Right)
    ml_box = patches.FancyBboxPatch((12.6, 0.45), 2.8, 3.35,
                                   boxstyle="round,pad=0.08,rounding_size=0.08",
                                   facecolor="#faf5ff", edgecolor=PURPLE, linewidth=1.6)
    ax.add_patch(ml_box)
    ml_pill = patches.FancyBboxPatch((12.75, 3.32), 2.5, 0.36,
                                    boxstyle="round,pad=0.05,rounding_size=0.06",
                                    facecolor=PURPLE, edgecolor="none")
    ax.add_patch(ml_pill)
    ax.text(14.0, 3.50, "ML_RESULT (HITL)", color="white", fontsize=9.5, fontweight="bold", ha="center", va="center")

    ml_attrs = [
        "PK  result_id : SERIAL",
        "FK  dispute_id : INT",
        "FK  clause_id : INT",
        "•  label : VARCHAR(100)",
        "•  confidence : FLOAT",
        "•  matched_clause : TEXT",
        "•  recommendation : TEXT",
        "•  risk_level : VARCHAR",
        "•  review_status : VARCHAR",
        "    ('Accepted', 'Rejected')",
        "FK  reviewed_by : INT"
    ]
    for i, a in enumerate(ml_attrs):
        clr = "#b91c1c" if a.startswith("PK") else "#0369a1" if a.startswith("FK") else "#581c87" if "review_status" in a else "#334155"
        wt = "bold" if a.startswith("PK") or a.startswith("FK") else "normal"
        ax.text(12.80, 3.08 - i*0.24, a, color=clr, fontsize=7.5, fontweight=wt, va="center", family="monospace")

    # ==========================================
    # CROSS-TIER CONNECTING RELATIONSHIPS
    # ==========================================

    # AGREEMENT -> Governs -> DISPUTE
    ax.annotate("", xy=(7.2, 4.05), xytext=(7.2, 4.5),
                arrowprops=dict(arrowstyle="-", color=DARK_NAVY, lw=1.8))
    rel3 = patches.FancyBboxPatch((6.4, 3.95), 1.6, 0.45,
                                  boxstyle="round,pad=0.04,rounding_size=0.06",
                                  facecolor="#fef3c7", edgecolor=AMBER, linewidth=1.2)
    ax.add_patch(rel3)
    ax.text(7.2, 4.23, "governs", color="#92400e", fontsize=7.6, fontweight="bold", ha="center", va="center")
    ax.text(7.2, 4.07, "(1 : N)", color="#92400e", fontsize=7.0, fontweight="bold", ha="center", va="center")
    ax.annotate("", xy=(6.5, 3.80), xytext=(7.2, 3.95),
                arrowprops=dict(arrowstyle="->", color=DARK_NAVY, lw=1.8, mutation_scale=12))

    # DISPUTE -> Supported By -> EVIDENCE
    ax.annotate("", xy=(8.4, 2.1), xytext=(7.8, 2.1),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.8, mutation_scale=12))
    rel4 = patches.FancyBboxPatch((7.65, 2.25), 1.0, 0.38,
                                  boxstyle="round,pad=0.03,rounding_size=0.05",
                                  facecolor="#fff7ed", edgecolor=ORANGE, linewidth=1.1)
    ax.add_patch(rel4)
    ax.text(8.15, 2.50, "has", color="#c2410c", fontsize=7.4, fontweight="bold", ha="center", va="center")
    ax.text(8.15, 2.35, "(1 : N)", color="#c2410c", fontsize=7.0, fontweight="bold", ha="center", va="center")

    # DISPUTE -> Evaluated By -> ML_RESULT
    ax.annotate("", xy=(12.6, 2.1), xytext=(12.1, 2.1),
                arrowprops=dict(arrowstyle="->", color=PURPLE, lw=1.8, mutation_scale=12))
    rel5 = patches.FancyBboxPatch((12.0, 2.25), 1.0, 0.38,
                                  boxstyle="round,pad=0.03,rounding_size=0.05",
                                  facecolor="#faf5ff", edgecolor=PURPLE, linewidth=1.1)
    ax.add_patch(rel5)
    ax.text(12.5, 2.50, "assists", color="#7c3aed", fontsize=7.2, fontweight="bold", ha="center", va="center")
    ax.text(12.5, 2.35, "(1 : 1)", color="#7c3aed", fontsize=7.0, fontweight="bold", ha="center", va="center")

    # USER -> Triggers -> AUDIT_LOG
    ax.annotate("", xy=(2.0, 3.80), xytext=(2.0, 4.5),
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.8, mutation_scale=12))
    rel6 = patches.FancyBboxPatch((1.3, 3.95), 1.4, 0.45,
                                  boxstyle="round,pad=0.04,rounding_size=0.06",
                                  facecolor="#f0fdf4", edgecolor=GREEN, linewidth=1.2)
    ax.add_patch(rel6)
    ax.text(2.0, 4.23, "audits", color="#166534", fontsize=7.5, fontweight="bold", ha="center", va="center")
    ax.text(2.0, 4.07, "(1 : N)", color="#166534", fontsize=7.0, fontweight="bold", ha="center", va="center")

    plt.tight_layout()
    plt.savefig(OUT_PATH, format="png", dpi=300, bbox_inches="tight")
    plt.savefig(ARTIFACT_PATH, format="png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Regenerated clean Conceptual Schema Diagram successfully!")

create_conceptual_schema()
