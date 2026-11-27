import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_PATH = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\diagram_architecture_widescreen.png"
ARTIFACT_PATH = r"C:\Users\Akif Khan\.gemini\antigravity\brain\fa38f33a-d668-4a1f-81c1-a5cc33d03267\diagram_architecture_widescreen.png"

def create_widescreen_architecture():
    # 16:9 Aspect Ratio (16 x 9 inches at 300 DPI)
    fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    fig.patch.set_facecolor('#ffffff')

    PRIMARY = "#0288d1"      # LeaseGuard Blue
    DARK_BLUE = "#0a2540"    # Navy
    ACCENT_GREEN = "#059669" # Security / Auth
    ACCENT_PURPLE = "#7c3aed"# AI / ML
    ACCENT_AMBER = "#d97706" # PostgreSQL Database

    # ==========================================
    # 0. MAIN TITLE HEADER BANNER
    # ==========================================
    title_box = patches.FancyBboxPatch((0.5, 8.22), 15.0, 0.58,
                                      boxstyle="round,pad=0.08,rounding_size=0.08",
                                      facecolor=DARK_BLUE, edgecolor="none")
    ax.add_patch(title_box)
    ax.text(8.0, 8.51, "LeaseGuard System Architecture — End-to-End Multi-Tier Engineering Blueprint",
            color="white", fontsize=15.5, fontweight="bold", ha="center", va="center", family="sans-serif")

    # ==========================================
    # 1. CLIENT / PRESENTATION LAYER (TIER 1)
    # ==========================================
    t1_box = patches.FancyBboxPatch((0.5, 6.45), 15.0, 1.55,
                                    boxstyle="round,pad=0.1,rounding_size=0.08",
                                    facecolor="#f8fafc", edgecolor="#0288d1", linewidth=1.8)
    ax.add_patch(t1_box)

    t1_pill = patches.FancyBboxPatch((0.7, 7.60), 4.4, 0.30,
                                     boxstyle="round,pad=0.06,rounding_size=0.06",
                                     facecolor=PRIMARY, edgecolor="none")
    ax.add_patch(t1_pill)
    ax.text(2.9, 7.75, "1. CLIENT LAYER (React 19.3 + Vite 8.3 SPA)",
            color="white", fontsize=9.2, fontweight="bold", ha="center", va="center", family="sans-serif")
    ax.text(14.8, 7.75, "Stateless SPA • ECMAScript ES6+ • Port 5174",
            color="#64748b", fontsize=8.5, fontweight="600", ha="right", va="center", family="sans-serif")

    roles = [
        {"name": "Tenant Portal", "x": 0.8, "w": 3.4, "items": ["• Digital Lease Signing & Acceptance", "• Escrow Deposit Tracking (₹)", "• Dispute Filing & Photo Upload"]},
        {"name": "Landlord Portal", "x": 4.5, "w": 3.4, "items": ["• Draft MTA Tenancy Agreements", "• Property Portfolio Management", "• Itemized Deduction Notices"]},
        {"name": "Mediator Portal (ODR)", "x": 8.2, "w": 3.4, "items": ["• 4-Stage Case Review Studio", "• Evidence Vault & High-Res Lightbox", "• Issue Legally Binding Settlements"]},
        {"name": "Admin Console", "x": 11.9, "w": 3.3, "items": ["• System-Wide Audit Oversight", "• User Role Verification (RBAC)", "• Escrow Pool Liquidity Health"]}
    ]
    for r in roles:
        rb = patches.FancyBboxPatch((r["x"], 6.55), r["w"], 0.95,
                                    boxstyle="round,pad=0.06,rounding_size=0.05",
                                    facecolor="#ffffff", edgecolor="#cbd5e1", linewidth=1.2)
        ax.add_patch(rb)
        ax.text(r["x"] + r["w"]/2, 7.30, r["name"], color="#0a2540", fontsize=9.2, fontweight="bold", ha="center", va="center")
        for idx, itm in enumerate(r["items"]):
            ax.text(r["x"] + 0.15, 7.05 - idx*0.20, itm, color="#475569", fontsize=7.4, va="center")

    # --- ARROW TIER 1 -> TIER 2 ---
    arrow1_badge = patches.FancyBboxPatch((4.7, 5.97), 6.6, 0.36,
                                          boxstyle="round,pad=0.05,rounding_size=0.06",
                                          facecolor="#e0f2fe", edgecolor="#38bdf8", linewidth=1.2)
    ax.add_patch(arrow1_badge)
    ax.text(8.0, 6.15, "HTTP REST API Calls  •  Stateless HMAC-SHA256 JWT Bearer Auth",
            color="#0369a1", fontsize=8.2, fontweight="bold", ha="center", va="center")
    
    # Left and right vertical transfer arrows
    ax.annotate("", xy=(4.5, 5.85), xytext=(4.5, 6.45),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.2, mutation_scale=14))
    ax.annotate("", xy=(11.5, 5.85), xytext=(11.5, 6.45),
                arrowprops=dict(arrowstyle="->", color=PRIMARY, lw=2.2, mutation_scale=14))

    # ==========================================
    # 2. API GATEWAY & BUSINESS LOGIC (TIER 2)
    # ==========================================
    t2_box = patches.FancyBboxPatch((0.5, 3.85), 15.0, 1.95,
                                    boxstyle="round,pad=0.1,rounding_size=0.08",
                                    facecolor="#f0f7fc", edgecolor="#0284c7", linewidth=1.8)
    ax.add_patch(t2_box)

    t2_pill = patches.FancyBboxPatch((0.7, 5.40), 4.7, 0.30,
                                     boxstyle="round,pad=0.06,rounding_size=0.06",
                                     facecolor="#0284c7", edgecolor="none")
    ax.add_patch(t2_pill)
    ax.text(3.05, 5.55, "2. API GATEWAY & BUSINESS LOGIC (Flask 3.1.2 WSGI)",
            color="white", fontsize=9.2, fontweight="bold", ha="center", va="center", family="sans-serif")
    ax.text(14.8, 5.55, "Python 3.10.11 Runtime • Werkzeug 3.1 WSGI • Port 5000",
            color="#64748b", fontsize=8.5, fontweight="600", ha="right", va="center", family="sans-serif")

    api_modules = [
        {"title": "Auth & RBAC Middleware", "x": 0.8, "w": 3.4, "clr": ACCENT_GREEN,
         "items": ["• PyJWT 2.15 Token Issuer (HS256)", "• bcrypt 5.0 Salted Hashing", "• @require_auth Role Interceptor"]},
        {"title": "Agreement & Escrow Engine", "x": 4.5, "w": 3.4, "clr": PRIMARY,
         "items": ["• Model Tenancy Act 2021 Rules", "• Dispute Deduction Logic Engine", "• Mutual Verification & State Locking"]},
        {"title": "4-Stage Dispute State Machine", "x": 8.2, "w": 3.4, "clr": "#e11d48",
         "items": ["• OPEN -> EVIDENCE -> REVIEW -> RESOLVED", "• Real-Time Event Audit Dispatcher", "• Multi-Party Dispute Messaging"]},
        {"title": "Evidence Integrity Engine", "x": 11.9, "w": 3.3, "clr": "#0891b2",
         "items": ["• Streaming SHA-256 Buffer Digest", "• Multipart File Intake & Mime Check", "• IT Act 2000 Tamper Evident Proof"]}
    ]
    for m in api_modules:
        mb = patches.FancyBboxPatch((m["x"], 3.98), m["w"], 1.30,
                                    boxstyle="round,pad=0.06,rounding_size=0.05",
                                    facecolor="#ffffff", edgecolor=m["clr"], linewidth=1.4)
        ax.add_patch(mb)
        ax.text(m["x"] + m["w"]/2, 5.08, m["title"], color="#0a2540", fontsize=9.0, fontweight="bold", ha="center", va="center")
        for idx, itm in enumerate(m["items"]):
            ax.text(m["x"] + 0.15, 4.75 - idx*0.24, itm, color="#334155", fontsize=7.4, va="center")

    # --- ARROWS TIER 2 -> TIER 3 & 4 ---
    # Left arrow badge for ML
    arrow_ml_badge = patches.FancyBboxPatch((1.6, 3.48), 5.0, 0.28,
                                           boxstyle="round,pad=0.04,rounding_size=0.05",
                                           facecolor="#f3e8ff", edgecolor="#d8b4fe", linewidth=1.0)
    ax.add_patch(arrow_ml_badge)
    ax.text(4.1, 3.62, "Inference Calls  •  Feature Vectors  •  Confidence Scoring",
            color=ACCENT_PURPLE, fontsize=7.6, fontweight="bold", ha="center", va="center")
    ax.annotate("", xy=(4.1, 3.36), xytext=(4.1, 3.85),
                arrowprops=dict(arrowstyle="->", color=ACCENT_PURPLE, lw=2.2, mutation_scale=14))

    # Right arrow badge for Database
    arrow_db_badge = patches.FancyBboxPatch((9.4, 3.48), 5.0, 0.28,
                                           boxstyle="round,pad=0.04,rounding_size=0.05",
                                           facecolor="#fef3c7", edgecolor="#fde68a", linewidth=1.0)
    ax.add_patch(arrow_db_badge)
    ax.text(11.9, 3.62, "Parameterized SQL via psycopg2 2.9 (Connection Pool)",
            color="#b45309", fontsize=7.6, fontweight="bold", ha="center", va="center")
    ax.annotate("", xy=(11.9, 3.36), xytext=(11.9, 3.85),
                arrowprops=dict(arrowstyle="->", color=ACCENT_AMBER, lw=2.2, mutation_scale=14))

    # ==========================================
    # 3. ML & NLP DECISION ENGINE (TIER 3 - LEFT)
    # ==========================================
    t3_box = patches.FancyBboxPatch((0.5, 0.25), 7.2, 3.10,
                                    boxstyle="round,pad=0.1,rounding_size=0.08",
                                    facecolor="#faf5ff", edgecolor=ACCENT_PURPLE, linewidth=1.8)
    ax.add_patch(t3_box)

    t3_pill = patches.FancyBboxPatch((0.7, 2.95), 4.6, 0.30,
                                     boxstyle="round,pad=0.06,rounding_size=0.06",
                                     facecolor=ACCENT_PURPLE, edgecolor="none")
    ax.add_patch(t3_pill)
    ax.text(3.0, 3.10, "3. ML & NLP DECISION ENGINE (Scikit-Learn 1.7)",
            color="white", fontsize=8.8, fontweight="bold", ha="center", va="center", family="sans-serif")

    ml_steps = [
        {"title": "A. Text Preprocessing & TF-IDF Extraction", "y": 2.10, "h": 0.72,
         "line1": "• Converts natural dispute claims into n-gram (1,2) matrix",
         "line2": "• Stop-words removal + sublinear term-frequency scaling"},
        {"title": "B. Multiclass Dispute Classification", "y": 1.20, "h": 0.72,
         "line1": "• Logistic Regression / LinearSVC classifier with L2 penalty",
         "line2": "• Categorizes into: Deposit, Damage, Rent, Repairs, Notice"},
        {"title": "C. Statutory Clause Matching (Cosine Similarity)", "y": 0.32, "h": 0.72,
         "line1": "• Pairwise cosine distance against Model Tenancy Act clauses",
         "line2": "• Generates Human-in-the-Loop confidence score & guidance"}
    ]
    for s in ml_steps:
        sb = patches.FancyBboxPatch((0.7, s["y"]), 6.8, s["h"],
                                    boxstyle="round,pad=0.05,rounding_size=0.05",
                                    facecolor="#ffffff", edgecolor="#d8b4fe", linewidth=1.1)
        ax.add_patch(sb)
        ax.text(0.85, s["y"] + s["h"] - 0.20, s["title"], color="#581c87", fontsize=8.4, fontweight="bold")
        ax.text(0.95, s["y"] + 0.32, s["line1"], color="#4b5563", fontsize=7.4)
        ax.text(0.95, s["y"] + 0.14, s["line2"], color="#4b5563", fontsize=7.4)

    # ==========================================
    # 4. PERSISTENCE & STORAGE (TIER 4 - RIGHT)
    # ==========================================
    t4_box = patches.FancyBboxPatch((8.3, 0.25), 7.2, 3.10,
                                    boxstyle="round,pad=0.1,rounding_size=0.08",
                                    facecolor="#fefce8", edgecolor="#ca8a04", linewidth=1.8)
    ax.add_patch(t4_box)

    t4_pill = patches.FancyBboxPatch((8.5, 2.95), 4.8, 0.30,
                                     boxstyle="round,pad=0.06,rounding_size=0.06",
                                     facecolor="#ca8a04", edgecolor="none")
    ax.add_patch(t4_pill)
    ax.text(10.9, 3.10, "4. PERSISTENCE & STORAGE (PostgreSQL 18)",
            color="white", fontsize=8.8, fontweight="bold", ha="center", va="center", family="sans-serif")

    db_items = [
        {"title": "A. Relational PostgreSQL Schema (8 Core Tables)", "y": 2.10, "h": 0.72,
         "line1": "• users (RBAC), agreement (escrow leases), clause (MTA terms)",
         "line2": "• dispute (ODR cases), evidence, messages, timeline, audit_log"},
        {"title": "B. Cryptographic Evidence Store & SHA-256 Vault", "y": 1.20, "h": 0.72,
         "line1": "• Immutable 256-bit hexadecimal hash registry for each file",
         "line2": "• Local/Cloud file vault (/uploads/) for condition photos & PDFs"},
        {"title": "C. Tamper-Proof Audit Logging (IT Act 2000)", "y": 0.32, "h": 0.72,
         "line1": "• Append-only chronological audit trail for all system mutations",
         "line2": "• Records logins, lease signings, claims, mediator rulings"}
    ]
    for s in db_items:
        db_b = patches.FancyBboxPatch((8.5, s["y"]), 6.8, s["h"],
                                      boxstyle="round,pad=0.05,rounding_size=0.05",
                                      facecolor="#ffffff", edgecolor="#fde047", linewidth=1.1)
        ax.add_patch(db_b)
        ax.text(8.65, s["y"] + s["h"] - 0.20, s["title"], color="#713f12", fontsize=8.4, fontweight="bold")
        ax.text(8.75, s["y"] + 0.32, s["line1"], color="#4b5563", fontsize=7.4)
        ax.text(8.75, s["y"] + 0.14, s["line2"], color="#4b5563", fontsize=7.4)

    plt.tight_layout()
    plt.savefig(OUT_PATH, format="png", dpi=300, bbox_inches="tight")
    plt.savefig(ARTIFACT_PATH, format="png", dpi=300, bbox_inches="tight")
    plt.close()
    print("Regenerated clean widescreen architecture diagram successfully!")

create_widescreen_architecture()
