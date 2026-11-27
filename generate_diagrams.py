import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

DIR = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development"

def create_vertical_architecture_diagram():
    fig, ax = plt.subplots(figsize=(8, 12), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 15)
    ax.axis("off")
    fig.patch.set_facecolor('#ffffff')

    layers = [
        {
            "y": 12.3, "h": 2.0, "color": "#0288d1", "title": "1. PRESENTATION LAYER (Client / Frontend)",
            "sub": "React 19 SPA + Vite | Responsive Single Page Architecture",
            "items": ["• Dynamic Role Dashboards (Tenant, Landlord, Mediator, Admin)",
                      "• Case Review Studio & 4-Stage Lifecycle Stepper",
                      "• Real-Time Cryptographic Hash Visualizer (SHA-256)"]
        },
        {
            "y": 9.4, "h": 2.0, "color": "#0288d1", "title": "2. API GATEWAY & SECURITY LAYER",
            "sub": "Flask WSGI REST Service (:5000) | HMAC-SHA256 JWT Security",
            "items": ["• Stateless Bearer Token Authorization & Claims Parsing",
                      "• Role-Based Access Control (@require_auth RBAC Filter)",
                      "• Request Validation & Defensive Payload Sanitization"]
        },
        {
            "y": 6.5, "h": 2.0, "color": "#0288d1", "title": "3. BUSINESS & APPLICATION LOGIC LAYER",
            "sub": "Domain Controllers & Stateful Event Dispatchers",
            "items": ["• Agreement & Contractual Clause Relational Engine",
                      "• 4-Stage Dispute State Machine (OPEN ➔ REVIEW ➔ MEDIATION ➔ RESOLVED)",
                      "• Cryptographic Evidence Vault (Buffer SHA-256 Checksum Engine)"]
        },
        {
            "y": 3.6, "h": 2.0, "color": "#0288d1", "title": "4. MACHINE LEARNING DECISION SUPPORT ENGINE",
            "sub": "Scikit-Learn NLP Pipeline | Clause Extraction & Risk Assessment",
            "items": ["• N-gram (1,2) TF-IDF Vectorizer with Stop-Word Removal",
                      "• Pairwise Cosine Similarity Clause Relevance Matcher",
                      "• Linear Support Vector Machine (LinearSVC) Dispute Classifier"]
        },
        {
            "y": 0.7, "h": 2.0, "color": "#0288d1", "title": "5. PERSISTENCE & AUDIT LOGGING LAYER",
            "sub": "PostgreSQL 18 Relational Engine + Tamper-Proof Audit Store",
            "items": ["• 8 Relational Tables (users, agreements, clauses, disputes, evidence)",
                      "• Referential Foreign Key Integrity & Unique Constraint Enforcements",
                      "• Immutable Append-Only Audit Trail for All Mutations"]
        }
    ]

    for i, l in enumerate(layers):
        # Outer Card
        card = patches.FancyBboxPatch((0.5, l["y"]), 9.0, l["h"],
                                      boxstyle="round,pad=0.2,rounding_size=0.15",
                                      facecolor="#f0f7fc", edgecolor=l["color"], linewidth=2.0)
        ax.add_patch(card)

        # Header Pill inside Card
        hpill = patches.FancyBboxPatch((0.7, l["y"] + l["h"] - 0.55), 8.6, 0.45,
                                       boxstyle="round,pad=0.1,rounding_size=0.1",
                                       facecolor=l["color"], edgecolor="none")
        ax.add_patch(hpill)
        ax.text(5.0, l["y"] + l["h"] - 0.32, l["title"], color="white", fontsize=10.5,
                fontweight="bold", ha="center", va="center", family="sans-serif")

        # Subtitle
        ax.text(5.0, l["y"] + l["h"] - 0.78, l["sub"], color="#0d233a", fontsize=8.5,
                fontweight="bold", ha="center", va="center", family="sans-serif")

        # Bullet items
        for idx, text in enumerate(l["items"]):
            ax.text(0.9, l["y"] + l["h"] - 1.10 - (idx * 0.32), text, color="#2d3748",
                    fontsize=8.0, va="center", family="sans-serif")

        # Downward Arrow between layers
        if i < len(layers) - 1:
            arrow_y = l["y"] - 0.1
            ax.annotate("", xy=(5.0, arrow_y - 0.7), xytext=(5.0, arrow_y),
                        arrowprops=dict(facecolor="#f57c00", edgecolor="#e65100", width=3, headwidth=9, shrink=0.05))

    plt.tight_layout()
    out_path = os.path.join(DIR, "diagram_architecture_vertical.png")
    plt.savefig(out_path, dpi=250, bbox_inches="tight")
    plt.close()
    print("Generated:", out_path)

def create_vertical_ml_flow_diagram():
    fig, ax = plt.subplots(figsize=(8, 12), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 16)
    ax.axis("off")
    fig.patch.set_facecolor('#ffffff')

    steps = [
        {
            "y": 13.5, "h": 1.7, "color": "#0288d1",
            "title": "STAGE 1: INPUT ACQUISITION",
            "main": "Free-Text Dispute Narrative + Linked Contract Clauses",
            "desc": "Tenant/Landlord claim narrative is ingested alongside all registered\nlease clauses from the active PostgreSQL agreement record."
        },
        {
            "y": 10.9, "h": 1.7, "color": "#0288d1",
            "title": "STAGE 2: TEXT PREPROCESSING & CLEANING",
            "main": "Normalization & Tokenization Pipeline",
            "desc": "Case folding (lowercase), punctuation stripping, whitespace normalization,\nand English stop-word filtering to eliminate lexical noise."
        },
        {
            "y": 8.3, "h": 1.7, "color": "#0288d1",
            "title": "STAGE 3: TF-IDF FEATURE VECTORIZATION",
            "main": "Sparse N-gram Matrix Formulation (1, 2)",
            "desc": "Computes Term Frequency-Inverse Document Frequency weights:\nTF-IDF(t, d) = TF(t, d) × log[(1 + n) / (1 + DF(t))] + 1"
        },
        {
            "y": 5.4, "h": 2.0, "color": "#0288d1",
            "title": "STAGE 4: DUAL DECISION SUPPORT ASSESSOR",
            "main": "Cosine Similarity Clause Matcher + LinearSVC Estimator",
            "desc": "• Cosine Matcher: cos(θ) = (A · B) / (||A|| × ||B||) across lease clauses\n• LinearSVC: Evaluates maximal-margin hyperplane for dispute type\n• Provides both exact governing clause match AND risk categorization."
        },
        {
            "y": 2.7, "h": 1.8, "color": "#0288d1",
            "title": "STAGE 5: SYNTHESIZED DECISION SUPPORT PAYLOAD",
            "main": "Structured JSON Result Formulation",
            "desc": "Assembles top identified contractual clause, relevance score (%),\npredicted dispute category, and actionable legal compromise recommendation."
        },
        {
            "y": 0.4, "h": 1.5, "color": "#2e7d32",
            "title": "STAGE 6: REAL-TIME MEDIATOR PRESENTATION",
            "main": "Case Review Studio Live UI Rendering",
            "desc": "Delivers visual AI card directly into Mediator dashboard to guide\nobjective settlement negotiation and dispute resolution."
        }
    ]

    for i, s in enumerate(steps):
        card = patches.FancyBboxPatch((0.6, s["y"]), 8.8, s["h"],
                                      boxstyle="round,pad=0.2,rounding_size=0.15",
                                      facecolor="#f0f7fc", edgecolor=s["color"], linewidth=2.0)
        ax.add_patch(card)

        # Header Pill
        hpill = patches.FancyBboxPatch((0.8, s["y"] + s["h"] - 0.48), 8.4, 0.38,
                                       boxstyle="round,pad=0.1,rounding_size=0.1",
                                       facecolor=s["color"], edgecolor="none")
        ax.add_patch(hpill)
        ax.text(5.0, s["y"] + s["h"] - 0.29, s["title"], color="white", fontsize=10,
                fontweight="bold", ha="center", va="center", family="sans-serif")

        # Main Headline
        ax.text(5.0, s["y"] + s["h"] - 0.72, s["main"], color="#0d233a", fontsize=9,
                fontweight="bold", ha="center", va="center", family="sans-serif")

        # Description
        ax.text(5.0, s["y"] + (s["h"] - 0.75)/2 - 0.05, s["desc"], color="#334155",
                fontsize=7.8, ha="center", va="center", family="sans-serif", linespacing=1.2)

        # Arrow
        if i < len(steps) - 1:
            arrow_y = s["y"] - 0.1
            ax.annotate("", xy=(5.0, arrow_y - 0.65), xytext=(5.0, arrow_y),
                        arrowprops=dict(facecolor="#f57c00", edgecolor="#e65100", width=3, headwidth=9, shrink=0.05))

    plt.tight_layout()
    out_path = os.path.join(DIR, "diagram_ml_flow_vertical.png")
    plt.savefig(out_path, dpi=250, bbox_inches="tight")
    plt.close()
    print("Generated:", out_path)

def create_horizontal_database_schema_diagram():
    fig, ax = plt.subplots(figsize=(12, 7), dpi=200)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.patch.set_facecolor('#ffffff')

    tables = [
        {
            "name": "users", "x": 0.6, "y": 5.2, "w": 4.2, "h": 4.2, "color": "#0288d1",
            "cols": ["PK  user_id : SERIAL", "UK  email : VARCHAR(120)", "    password_hash : VARCHAR(255)",
                     "    full_name : VARCHAR(100)", "    role : VARCHAR(20) [CHECK]", "    phone : VARCHAR(20)", "    created_at : TIMESTAMP"]
        },
        {
            "name": "agreements", "x": 5.8, "y": 5.2, "w": 4.5, "h": 4.2, "color": "#0288d1",
            "cols": ["PK  agreement_id : SERIAL", "UK  agreement_code : VARCHAR(30)", "FK  landlord_id : INT (users)",
                     "FK  tenant_id : INT (users)", "    property_address : TEXT", "    monthly_rent : NUMERIC",
                     "    security_deposit : NUMERIC", "    status : VARCHAR(20)"]
        },
        {
            "name": "clauses", "x": 11.2, "y": 5.2, "w": 4.2, "h": 4.2, "color": "#0288d1",
            "cols": ["PK  clause_id : SERIAL", "FK  agreement_id : INT (agreements)", "    clause_number : VARCHAR(20)",
                     "    title : VARCHAR(150)", "    content : TEXT", "    category : VARCHAR(50)"]
        },
        {
            "name": "disputes", "x": 0.6, "y": 0.5, "w": 4.5, "h": 4.2, "color": "#f57c00",
            "cols": ["PK  dispute_id : SERIAL", "UK  dispute_code : VARCHAR(30)", "FK  agreement_id : INT (agreements)",
                     "FK  raised_by : INT (users)", "    title : VARCHAR(200)", "    category : VARCHAR(50)",
                     "    disputed_amount : NUMERIC", "    status : VARCHAR(30) [CHECK]"]
        },
        {
            "name": "evidence", "x": 5.8, "y": 0.5, "w": 4.5, "h": 4.2, "color": "#f57c00",
            "cols": ["PK  evidence_id : SERIAL", "FK  dispute_id : INT (disputes)", "FK  uploaded_by : INT (users)",
                     "    file_name : VARCHAR(255)", "    file_url : TEXT", "    sha256_hash : CHAR(64)",
                     "    description : TEXT", "    uploaded_at : TIMESTAMP"]
        },
        {
            "name": "audit_logs", "x": 11.2, "y": 0.5, "w": 4.2, "h": 4.2, "color": "#2e7d32",
            "cols": ["PK  log_id : SERIAL", "FK  actor_id : INT (users)", "    action_name : VARCHAR(100)",
                     "    entity_type : VARCHAR(50)", "    entity_id : INT", "    details : JSONB",
                     "    created_at : TIMESTAMP"]
        }
    ]

    for t in tables:
        card = patches.FancyBboxPatch((t["x"], t["y"]), t["w"], t["h"],
                                      boxstyle="round,pad=0.1,rounding_size=0.1",
                                      facecolor="#f8fafc", edgecolor=t["color"], linewidth=1.8)
        ax.add_patch(card)

        # Header
        tpill = patches.FancyBboxPatch((t["x"] + 0.1, t["y"] + t["h"] - 0.65), t["w"] - 0.2, 0.55,
                                       boxstyle="round,pad=0.05,rounding_size=0.08",
                                       facecolor=t["color"], edgecolor="none")
        ax.add_patch(tpill)
        ax.text(t["x"] + t["w"]/2, t["y"] + t["h"] - 0.38, t["name"].upper(), color="white",
                fontsize=11, fontweight="bold", ha="center", va="center", family="sans-serif")

        # Columns
        for idx, col in enumerate(t["cols"]):
            is_pk = "PK" in col
            is_fk = "FK" in col
            col_color = "#b91c1c" if is_pk else ("#0369a1" if is_fk else "#334155")
            weight = "bold" if (is_pk or is_fk) else "normal"
            ax.text(t["x"] + 0.3, t["y"] + t["h"] - 1.0 - (idx * 0.42), col, color=col_color,
                    fontsize=8.2, fontweight=weight, va="center", family="monospace")

    # Connectors
    ax.annotate("", xy=(5.8, 7.3), xytext=(4.8, 7.3),
                arrowprops=dict(arrowstyle="->", color="#0288d1", lw=2))
    ax.annotate("", xy=(11.2, 7.3), xytext=(10.3, 7.3),
                arrowprops=dict(arrowstyle="->", color="#0288d1", lw=2))
    ax.annotate("", xy=(2.8, 4.7), xytext=(2.8, 5.2),
                arrowprops=dict(arrowstyle="->", color="#f57c00", lw=2))
    ax.annotate("", xy=(5.8, 2.6), xytext=(5.1, 2.6),
                arrowprops=dict(arrowstyle="->", color="#f57c00", lw=2))

    plt.tight_layout()
    out_path = os.path.join(DIR, "diagram_database_schema_horizontal.png")
    plt.savefig(out_path, dpi=250, bbox_inches="tight")
    plt.close()
    print("Generated:", out_path)

if __name__ == "__main__":
    create_vertical_architecture_diagram()
    create_vertical_ml_flow_diagram()
    create_horizontal_database_schema_diagram()
