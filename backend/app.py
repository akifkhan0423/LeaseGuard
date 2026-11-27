import os
from datetime import datetime, timedelta
from functools import wraps
import jwt
from flask import Flask, jsonify, request, send_from_directory, g, render_template_string, Response
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

import db
import ml_support

# Load environment
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "dist"))
app = Flask(__name__, static_folder=FRONTEND_DIST if os.path.isdir(FRONTEND_DIST) else None, static_url_path="")
CORS(app, resources={r"/api/*": {"origins": "*"}})

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR

JWT_SECRET = os.getenv("JWT_SECRET", "leaseguard_jwt_super_secret_key_2026_pes_univ")

# Try initializing database
try:
    db.init_db()
except Exception as e:
    print(f"[LeaseGuard] DB init note: {e}")

# ========================================================
# JWT & RBAC HELPERS (Slide 11, 13, 20)
# ========================================================

def generate_token(user_dict):
    """Generates a role-bearing JWT signed token."""
    user_id = user_dict.get("user_id") or user_dict.get("id")
    payload = {
        "user_id": user_id,
        "name": user_dict.get("name"),
        "email": user_dict.get("email"),
        "role": user_dict.get("role"),
        "exp": datetime.utcnow() + timedelta(days=7),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def decode_token(token):
    """Decodes and validates a JWT token."""
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def require_auth(roles=None):
    """RBAC Middleware: validates token and optional role check."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"message": "Authentication token required"}), 401
            
            token = auth_header.split(" ")[1]
            payload = decode_token(token)
            if not payload:
                return jsonify({"message": "Invalid or expired token"}), 401
            
            if roles and payload.get("role") not in roles:
                return jsonify({"message": f"Access denied. Requires one of roles: {roles}"}), 403
            
            g.current_user = payload
            return f(*args, **kwargs)
        return wrapper
    return decorator

# ========================================================
# ML / NLP PIPELINE (Slide 7, 8, 9, 14, 16)
# ========================================================

VEC = ml_support.VEC
MODEL = ml_support.MODEL

# ========================================================
# 1. API SERVER STATUS & AUTHENTICATION ENDPOINTS
# ========================================================

def api_root():
    """Serves interactive API dashboard for browser visits, or JSON for programmatic calls."""
    if request.headers.get("Accept", "").startswith("application/json") or request.args.get("format") == "json":
        return jsonify({
            "service": "LeaseGuard Backend REST API",
            "status": "online",
            "version": "1.0.0",
            "endpoints": {
                "health": "/api/health",
                "login": "/api/auth/login",
                "agreements": "/api/agreements",
                "disputes": "/api/disputes"
            },
            "frontend_url": "http://localhost:5174",
            "timestamp": datetime.utcnow().isoformat()
        })
    
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>LeaseGuard Backend API Server</title>
        <style>
            :root {
                --primary: #0284c7;
                --primary-hover: #0369a1;
                --bg: #0f172a;
                --card-bg: #1e293b;
                --text: #f8fafc;
                --text-muted: #94a3b8;
                --success: #10b981;
                --border: #334155;
            }
            * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
            body {
                background: var(--bg);
                color: var(--text);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 24px;
            }
            .container {
                max-width: 680px;
                width: 100%;
                background: var(--card-bg);
                border: 1px solid var(--border);
                border-radius: 16px;
                padding: 36px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.4);
            }
            .header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                margin-bottom: 24px;
                border-bottom: 1px solid var(--border);
                padding-bottom: 20px;
            }
            .logo-group {
                display: flex;
                align-items: center;
                gap: 14px;
            }
            .logo-icon {
                width: 44px;
                height: 44px;
                background: #0284c7;
                border-radius: 10px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 22px;
                font-weight: 800;
                color: #fff;
            }
            .title { font-size: 22px; font-weight: 700; color: #fff; }
            .subtitle { font-size: 13px; color: var(--text-muted); margin-top: 2px; }
            .badge {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                background: rgba(16, 185, 129, 0.15);
                color: #34d399;
                border: 1px solid rgba(16, 185, 129, 0.3);
                padding: 6px 12px;
                border-radius: 9999px;
                font-size: 12px;
                font-weight: 600;
            }
            .pulse {
                width: 8px;
                height: 8px;
                background: #10b981;
                border-radius: 50%;
                box-shadow: 0 0 10px #10b981;
            }
            .banner {
                background: rgba(2, 132, 199, 0.12);
                border: 1px solid rgba(2, 132, 199, 0.3);
                border-radius: 12px;
                padding: 16px;
                margin-bottom: 24px;
            }
            .banner h3 { font-size: 15px; color: #38bdf8; margin-bottom: 6px; }
            .banner p { font-size: 13px; color: #cbd5e1; line-height: 1.5; }
            .cta-btn {
                display: inline-flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
                background: var(--primary);
                color: #fff;
                text-decoration: none;
                font-size: 14px;
                font-weight: 600;
                padding: 12px 24px;
                border-radius: 8px;
                margin-top: 14px;
                transition: background 0.2s;
            }
            .cta-btn:hover { background: var(--primary-hover); }
            .grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 12px;
                margin-bottom: 24px;
            }
            .stat-box {
                background: #0f172a;
                border: 1px solid var(--border);
                border-radius: 10px;
                padding: 14px;
            }
            .stat-label { font-size: 11px; text-transform: uppercase; color: var(--text-muted); font-weight: 600; }
            .stat-val { font-size: 14px; font-weight: 600; color: #f1f5f9; margin-top: 4px; }
            .endpoints-title {
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                color: var(--text-muted);
                margin-bottom: 12px;
                font-weight: 700;
            }
            .endpoint-list { list-style: none; display: flex; flex-direction: column; gap: 8px; }
            .endpoint-item {
                display: flex;
                align-items: center;
                justify-content: space-between;
                background: #0f172a;
                border: 1px solid var(--border);
                border-radius: 8px;
                padding: 10px 14px;
            }
            .method {
                font-size: 11px;
                font-weight: 700;
                padding: 3px 6px;
                border-radius: 4px;
                background: #0369a1;
                color: #fff;
                margin-right: 8px;
            }
            .ep-path { font-family: monospace; font-size: 13px; color: #e2e8f0; text-decoration: none; }
            .ep-path:hover { color: #38bdf8; text-decoration: underline; }
            .ep-desc { font-size: 12px; color: var(--text-muted); }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="logo-group">
                    <div class="logo-icon">L</div>
                    <div>
                        <div class="title">LeaseGuard REST API</div>
                        <div class="subtitle">Online Dispute Resolution & Tenancy Escrow Backend</div>
                    </div>
                </div>
                <div class="badge">
                    <span class="pulse"></span>
                    Port 5000 Online
                </div>
            </div>

            <div class="banner">
                <h3>Looking for the Web Application?</h3>
                <p>You have navigated to the backend REST API server. The full interactive React user interface (Dashboard, Tenancy Agreements, Dispute Arbitration Studio, Evidence Vault) is running on port <strong>5174</strong>.</p>
                <a href="http://localhost:5174" class="cta-btn" target="_blank">
                    Open LeaseGuard Web App (http://localhost:5174) &rarr;
                </a>
            </div>

            <div class="grid">
                <div class="stat-box">
                    <div class="stat-label">Backend Engine</div>
                    <div class="stat-val">Flask / Python 3.11</div>
                </div>
                <div class="stat-box">
                    <div class="stat-label">ML & Decision Pipeline</div>
                    <div class="stat-val">TF-IDF + Softmax + Cosine Sim</div>
                </div>
                <div class="stat-box">
                    <div class="stat-label">Evidence Verification</div>
                    <div class="stat-val">SHA-256 Tamper-Proof Cryptography</div>
                </div>
                <div class="stat-box">
                    <div class="stat-label">Authentication Model</div>
                    <div class="stat-val">Stateless HMAC-SHA256 JWT (RBAC)</div>
                </div>
            </div>

            <div class="endpoints-title">Active REST API Endpoints</div>
            <ul class="endpoint-list">
                <li class="endpoint-item">
                    <div>
                        <span class="method">GET</span>
                        <a href="/api/health" class="ep-path">/api/health</a>
                    </div>
                    <span class="ep-desc">Service health probe & uptime</span>
                </li>
                <li class="endpoint-item">
                    <div>
                        <span class="method">GET</span>
                        <a href="/api/agreements" class="ep-path">/api/agreements</a>
                    </div>
                    <span class="ep-desc">Protected tenancy agreements list</span>
                </li>
                <li class="endpoint-item">
                    <div>
                        <span class="method">GET</span>
                        <a href="/api/disputes" class="ep-path">/api/disputes</a>
                    </div>
                    <span class="ep-desc">Arbitration & dispute cases</span>
                </li>
            </ul>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)

@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "service": "LeaseGuard Cloud Platform",
        "database": "PostgreSQL" if (db.DATABASE_URL or (db.DB_PASSWORD and db.DB_PASSWORD != "your_postgres_password_here")) else "In-Memory",
        "timestamp": datetime.utcnow().isoformat()
    })

@app.post("/api/auth/login")
@app.post("/api/login")
def login():
    """Authenticate credentials and return role-bearing JWT (Slide 20)."""
    data = request.get_json() or {}
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"message": "Email and password are required"}), 400

    user = db.find_user_by_email(email)
    if not user:
        return jsonify({"message": "No account found with this email"}), 401

    if not db.verify_password(password, user["password_hash"]):
        return jsonify({"message": "Invalid password"}), 401

    token = generate_token(user)
    db.log_audit(user["user_id"], "USER_LOGIN", "USER", user["user_id"], f"Successful login for {user['email']} ({user['role']})")

    return jsonify({
        "token": token,
        "user": {
            "id": user["user_id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"],
            "phone": user.get("phone", "")
        },
        "message": f"Welcome back, {user['name']}"
    })

@app.post("/api/auth/register")
def register():
    """Register new account with role and return JWT."""
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")
    role = data.get("role", "Tenant")

    if not name or not email or not password:
        return jsonify({"message": "Name, email, and password are required"}), 400

    if role not in ["Tenant", "Landlord", "Mediator", "Admin"]:
        role = "Tenant"

    existing = db.find_user_by_email(email)
    if existing:
        return jsonify({"message": "An account with this email already exists"}), 409

    new_user = db.create_user(name, email, password, role)
    token = generate_token(new_user)

    return jsonify({
        "token": token,
        "user": {
            "id": new_user.get("user_id"),
            "name": new_user.get("name"),
            "email": new_user.get("email"),
            "role": new_user.get("role")
        },
        "message": "Account created successfully"
    }), 201

@app.get("/api/auth/me")
@require_auth()
def get_current_user():
    """Validates JWT and returns current authenticated user profile."""
    return jsonify({
        "user": g.current_user
    })

# ========================================================
# 2. AGREEMENT MANAGEMENT ENDPOINTS (FR2, FR3)
# ========================================================

@app.get("/api/agreements")
def get_agreements_api():
    """Lists agreements with clause breakdown filtered by user ownership."""
    user_id = request.args.get("userId") or request.args.get("user_id")
    role = request.args.get("role")
    agrs = db.get_agreements(int(user_id) if user_id else None, role)
    return jsonify(agrs)

@app.get("/api/agreements/<int:agreement_id>")
def get_agreement_by_id_api(agreement_id):
    agr = db.get_agreement_by_id(agreement_id)
    if not agr:
        return jsonify({"message": "Agreement not found"}), 404
    return jsonify(agr)

def _authorize_roles(allowed_roles, deny_message, fallback_user_id=None):
    """Checks Bearer JWT first, then explicit user_id, requiring one of allowed_roles."""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        payload = decode_token(auth_header.split(" ", 1)[1])
        if not payload:
            return None, (jsonify({"message": "Invalid or expired token"}), 401)
        if payload.get("role") not in allowed_roles:
            return None, (jsonify({"message": deny_message}), 403)
        return payload, None

    if fallback_user_id is not None and str(fallback_user_id).strip() != "":
        try:
            caller = db.find_user_by_id(int(fallback_user_id))
        except (TypeError, ValueError):
            caller = None
        if not caller or caller.get("role") not in allowed_roles:
            return None, (jsonify({"message": deny_message}), 403)
        return caller, None

    return None, (jsonify({"message": "Authentication required"}), 401)


@app.post("/api/agreements")
def create_agreement_api():
    """Landlord creates new agreement with clauses (FR2)."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Landlord"],
        "Access Denied: Only Landlords can draft and issue tenancy agreements.",
        data.get("landlord_id"),
    )
    if auth_err:
        return auth_err

    landlord_id = int(caller.get("user_id") or data.get("landlord_id"))
    property_address = data.get("property_address", "").strip()
    tenant_email = data.get("tenant_email", "").strip()
    monthly_rent = float(data.get("monthly_rent", 0.0))
    deposit = float(data.get("deposit", 0.0))
    start_date = data.get("start_date", datetime.utcnow().strftime("%Y-%m-%d"))
    end_date = data.get("end_date", (datetime.utcnow() + timedelta(days=365)).strftime("%Y-%m-%d"))
    clauses = data.get("clauses", [])

    if not property_address:
        return jsonify({"message": "Property address is required"}), 400

    new_agr = db.create_agreement(
        landlord_id=landlord_id,
        property_address=property_address,
        tenant_email=tenant_email,
        monthly_rent=monthly_rent,
        deposit=deposit,
        start_date=start_date,
        end_date=end_date,
        clauses=clauses
    )
    return jsonify(new_agr), 201

@app.put("/api/agreements/<int:agreement_id>/accept")
def accept_agreement_api(agreement_id):
    """Tenant accepts lease agreement."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Tenant"],
        "Access Denied: Only Tenants can accept and sign lease agreements.",
        data.get("tenant_id"),
    )
    if auth_err:
        return auth_err

    tenant_id = int(caller.get("user_id") or data.get("tenant_id"))
    agr = db.accept_agreement(agreement_id, tenant_id)
    if not agr:
        return jsonify({"message": "Agreement not found"}), 404
    return jsonify(agr)

@app.post("/api/agreements/<int:agreement_id>/deduction-claim")
def claim_deduction_api(agreement_id):
    """Landlord files move-out deposit deduction claim (FR3)."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Landlord"],
        "Access Denied: Only Landlords can submit deposit deduction claims.",
        data.get("landlord_id"),
    )
    if auth_err:
        return auth_err

    amount = float(data.get("amount", 0.0))
    reason = data.get("reason", "").strip()
    landlord_id = int(caller.get("user_id") or data.get("landlord_id"))

    if amount <= 0:
        return jsonify({"message": "Deduction amount must be greater than 0"}), 400
    if not reason:
        return jsonify({"message": "Reason for deduction is required"}), 400

    agr = db.create_deduction_claim(agreement_id, amount, reason, landlord_id)
    return jsonify(agr)

@app.post("/api/agreements/<int:agreement_id>/dispute-deduction")
def dispute_deduction_api(agreement_id):
    """Tenant contests deduction claim, escalating to mediation (FR4)."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Tenant"],
        "Access Denied: Only Tenants can contest a deduction claim.",
        data.get("tenant_id"),
    )
    if auth_err:
        return auth_err

    tenant_id = int(caller.get("user_id") or data.get("tenant_id"))
    disp = db.dispute_deduction_claim(agreement_id, tenant_id)
    if not disp:
        return jsonify({"message": "Agreement not found"}), 404
    return jsonify(disp)

@app.post("/api/agreements/<int:agreement_id>/accept-deduction")
def accept_deduction_api(agreement_id):
    """Tenant accepts deduction claim."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Tenant"],
        "Access Denied: Only Tenants can accept a deduction claim.",
        data.get("tenant_id"),
    )
    if auth_err:
        return auth_err

    tenant_id = int(caller.get("user_id") or data.get("tenant_id"))
    agr = db.accept_deduction_claim(agreement_id, tenant_id)
    return jsonify(agr)

# ========================================================
# 3. DISPUTE LIFECYCLE ENDPOINTS (FR4, FR8, FR10, Slide 15)
# ========================================================

@app.get("/api/disputes")
def get_disputes_api():
    """Returns dispute cases filtered by user role and ownership."""
    user_id = request.args.get("userId") or request.args.get("user_id")
    role = request.args.get("role")
    disputes = db.get_disputes(int(user_id) if user_id else None, role)
    return jsonify(disputes)

@app.get("/api/disputes/<int:dispute_id>")
def get_single_dispute_api(dispute_id):
    disp = db.get_dispute_by_id(dispute_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404
    return jsonify(disp)

@app.post("/api/disputes")
def create_dispute_api():
    """Opens a new dispute case (Slide 15: starts as OPEN)."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Tenant", "Landlord"],
        "Access Denied: Only Tenants or Landlords can raise a tenancy dispute.",
        data.get("raised_by"),
    )
    if auth_err:
        return auth_err

    raised_by = int(caller.get("user_id") or data.get("raised_by"))
    agreement_id = int(data.get("agreement_id", 1))
    val_err, cleaned = ml_support.validate_dispute_input(
        title=data.get("title", ""),
        category=data.get("category", "General"),
        description=data.get("description", ""),
        amount_raw=data.get("amount", 0.0),
        is_non_monetary=bool(data.get("is_non_monetary", False)),
        zero_amount_reason=data.get("zero_amount_reason", ""),
    )
    if val_err:
        return jsonify({"message": val_err}), 400

    new_disp = db.create_dispute(
        raised_by_id=raised_by,
        agreement_id=agreement_id,
        title=cleaned["title"],
        category=cleaned["category"],
        description=cleaned["description"],
        amount=cleaned["amount"],
        is_non_monetary=cleaned["is_non_monetary"],
        zero_amount_reason=cleaned["zero_amount_reason"],
    )
    return jsonify(new_disp), 201

@app.put("/api/disputes/<int:dispute_id>/status")
def update_status_api(dispute_id):
    """Transitions dispute status: OPEN -> EVIDENCE COLLECTION -> UNDER REVIEW -> RESOLVED."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Mediator", "Admin"],
        "Access Denied: Only Mediators or Admins can transition dispute workflow status.",
        data.get("actor_id"),
    )
    if auth_err:
        return auth_err

    new_status = data.get("status")
    actor_id = int(caller.get("user_id") or data.get("actor_id"))
    if not new_status:
        return jsonify({"message": "New status is required"}), 400

    disp = db.update_dispute_status(dispute_id, new_status, actor_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404
    return jsonify(disp)

@app.put("/api/disputes/<int:dispute_id>/assign-mediator")
def assign_mediator_api(dispute_id):
    """Admin assigns mediator to case (FR8, Slide 22 Step 5)."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_roles(
        ["Admin"],
        "Access Denied: Only System Admins can assign mediators to disputes.",
        data.get("admin_id"),
    )
    if auth_err:
        return auth_err

    mediator_id = int(data.get("mediator_id", 3))
    admin_id = int(caller.get("user_id") or data.get("admin_id"))

    disp = db.assign_mediator(dispute_id, mediator_id, admin_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404
    return jsonify(disp)

@app.put("/api/disputes/<int:dispute_id>/resolve")
def resolve_dispute_api(dispute_id):
    """Mediator records binding resolution and closes dispute (FR10, Slide 22 Step 7)."""
    data = request.get_json() or {}
    outcome = data.get("outcome", "").strip()
    mediator_id = data.get("mediator_id")

    if not outcome:
        return jsonify({"message": "Resolution outcome is required"}), 400

    caller, auth_err = _authorize_roles(
        ["Mediator"],
        "Access Denied: Only certified Mediators have authority to issue binding dispute resolutions.",
        mediator_id,
    )
    if auth_err:
        return auth_err

    actor_id = int(caller.get("user_id") or mediator_id)
    disp = db.resolve_dispute(dispute_id, outcome, actor_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404
    return jsonify(disp)

# ========================================================
# 4. EVIDENCE VAULT ENDPOINTS (FR5, FR6, SHA-256)
# ========================================================

@app.get("/api/disputes/<int:dispute_id>/evidence")
def get_case_evidence_api(dispute_id):
    return jsonify(db.get_evidence(dispute_id))

@app.get("/api/evidence")
def get_all_evidence_api():
    """Returns evidence items filtered by user role and ownership."""
    user_id = request.args.get("userId") or request.args.get("user_id")
    role = request.args.get("role")
    dispute_id = request.args.get("dispute_id") or request.args.get("disputeId")
    return jsonify(db.get_evidence(
        int(dispute_id) if dispute_id else None,
        int(user_id) if user_id else None,
        role
    ))

@app.post("/api/disputes/<int:dispute_id>/evidence")
@app.post("/api/evidence")
def upload_evidence_api(dispute_id=None):
    """Uploads file with SHA-256 integrity calculation and category assignment (FR5)."""
    file = request.files.get("file")
    case_id_param = request.form.get("case_id")
    
    if dispute_id is not None:
        try:
            target_dispute_id = int(dispute_id)
        except Exception:
            target_dispute_id = 1
    elif case_id_param:
        clean_id = str(case_id_param).replace("DSP-", "").replace("dsp-", "").strip()
        try:
            target_dispute_id = int(clean_id)
        except Exception:
            target_dispute_id = 1
    else:
        target_dispute_id = 1

    ev_type = request.form.get("type", "").strip()
    note = request.form.get("note", "").strip()
    uploaded_by_raw = request.form.get("uploaded_by")

    # RBAC: Only Tenant and Landlord parties can submit evidence (Mediators & Admins are neutral)
    caller, auth_err = _authorize_roles(
        ["Tenant", "Landlord"],
        "Access Denied: Only Tenant and Landlord parties can upload dispute evidence.",
        uploaded_by_raw,
    )
    if auth_err:
        return auth_err
    uploaded_by = int(caller.get("user_id") or uploaded_by_raw)

    if not file:
        return jsonify({"message": "File is required"}), 400

    file_bytes = file.read()
    safe_name = secure_filename(file.filename) or "uploaded_evidence.pdf"

    # Automatically categorize image files as 'Visual' if not explicitly defined
    lower_name = safe_name.lower()
    if not ev_type or ev_type == "Agreement":
        if any(lower_name.endswith(ext) for ext in [".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".svg"]):
            ev_type = "Visual"
        else:
            ev_type = ev_type or "Agreement"

    file_path = os.path.join(UPLOAD_DIR, safe_name)
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    ev_record = db.add_evidence(
        dispute_id=target_dispute_id,
        uploaded_by_id=uploaded_by,
        ev_type=ev_type,
        file_name=safe_name,
        file_bytes=file_bytes,
        note=note,
        mime_type=file.mimetype or ""
    )

    # Automatically transition dispute to 'EVIDENCE COLLECTION' if currently OPEN
    disp = db.get_dispute_by_id(target_dispute_id)
    if disp and disp.get("status") == "OPEN":
        db.update_dispute_status(target_dispute_id, "EVIDENCE COLLECTION", uploaded_by)

    return jsonify(ev_record), 201

@app.get("/api/evidence/<path:filename>")
def download_evidence_file(filename):
    safe_name = secure_filename(filename) or filename
    disk_path = os.path.join(UPLOAD_DIR, safe_name)
    if os.path.isfile(disk_path):
        return send_from_directory(UPLOAD_DIR, safe_name)

    file_bytes, mime_type = db.get_evidence_file(safe_name)
    if file_bytes is not None:
        return Response(file_bytes, mimetype=mime_type)

    return jsonify({"message": "Evidence file not found"}), 404

# ========================================================
# 5. CASE MESSAGING & TIMELINE (FR7, FR8)
# ========================================================

def _can_access_dispute_messages(caller, dispute):
    """Verifies whether caller is authorized to view/participate in a dispute thread."""
    if not caller or not dispute:
        return False
    uid = caller.get("user_id")
    role = caller.get("role")
    if role == "Admin":
        return True
    if role == "Mediator":
        return dispute.get("mediator_id") in (None, uid) or dispute.get("status") in ("OPEN", "EVIDENCE COLLECTION", "UNDER REVIEW", "RESOLVED")
    agr = db.get_agreement_by_id(dispute.get("agreement_id"))
    if role == "Tenant":
        return dispute.get("raised_by") == uid or (agr and agr.get("tenant_id") == uid)
    if role == "Landlord":
        return dispute.get("raised_by") == uid or (agr and agr.get("landlord_id") == uid)
    return False


def _can_access_agreement_messages(caller, agreement):
    """Verifies whether caller is a party (Tenant/Landlord) or Admin on an agreement."""
    if not caller or not agreement:
        return False
    uid = caller.get("user_id")
    role = caller.get("role")
    if role == "Admin":
        return True
    if role == "Tenant":
        return agreement.get("tenant_id") == uid
    if role == "Landlord":
        return agreement.get("landlord_id") == uid
    return False


def _resolve_optional_caller(fallback_user_id=None):
    """Resolves caller from Bearer JWT or explicit user_id when provided."""
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        payload = decode_token(auth_header.split(" ", 1)[1])
        if not payload:
            return None, (jsonify({"message": "Invalid or expired token"}), 401)
        return payload, None
    if fallback_user_id is not None and str(fallback_user_id).strip() != "":
        try:
            caller = db.find_user_by_id(int(fallback_user_id))
        except (TypeError, ValueError):
            caller = None
        if not caller:
            return None, (jsonify({"message": "User not found"}), 401)
        return caller, None
    return None, None


@app.get("/api/messages/channels")
def get_message_channels_api():
    """Returns only agreement & dispute message channels belonging to the signed-in user."""
    user_id = request.args.get("userId") or request.args.get("user_id")
    caller, auth_err = _resolve_optional_caller(user_id)
    if auth_err:
        return auth_err
    if not caller:
        return jsonify({"message": "Authentication required"}), 401

    uid = int(caller.get("user_id"))
    role = caller.get("role")
    channels = []

    user_disputes = db.get_disputes(uid, role)
    for d in user_disputes:
        msgs = db.get_messages(d["dispute_id"])
        last_msg = msgs[-1] if msgs else None
        peer = d.get("mediator_name") or "Case Mediator"
        if role == "Mediator":
            peer = d.get("raised_by_name") or "Dispute Parties"
        channels.append({
            "channel_key": f"dispute-{d['dispute_id']}",
            "kind": "dispute",
            "target_id": d["dispute_id"],
            "case": d.get("code") or f"DSP-{d['dispute_id']}",
            "title": d.get("title", ""),
            "peer": peer,
            "preview": last_msg["body"] if last_msg else f"Dispute thread ({d.get('status')})",
            "messages": msgs,
        })

    if role != "Mediator":
        user_agreements = db.get_agreements(uid, role)
        for a in user_agreements:
            msgs = db.get_agreement_messages(a["agreement_id"])
            last_msg = msgs[-1] if msgs else None
            if role == "Tenant":
                peer = a.get("landlord_name") or "Landlord"
            elif role == "Landlord":
                peer = a.get("tenant_name") or "Tenant"
            else:
                peer = f"{a.get('landlord_name', 'Landlord')} ↔ {a.get('tenant_name', 'Tenant')}"
            channels.append({
                "channel_key": f"agreement-{a['agreement_id']}",
                "kind": "agreement",
                "target_id": a["agreement_id"],
                "case": a.get("code") or f"AGR-{a['agreement_id']}",
                "title": a.get("property_address", ""),
                "peer": peer,
                "preview": last_msg["body"] if last_msg else f"Lease channel ({a.get('status')})",
                "messages": msgs,
            })

    return jsonify(channels)


@app.get("/api/agreements/<int:agreement_id>/messages")
def get_agreement_messages_api(agreement_id):
    agr = db.get_agreement_by_id(agreement_id)
    if not agr:
        return jsonify({"message": "Agreement not found"}), 404
    caller, auth_err = _resolve_optional_caller(request.args.get("user_id") or request.args.get("userId"))
    if auth_err:
        return auth_err
    if not caller or not _can_access_agreement_messages(caller, agr):
        return jsonify({"message": "Access Denied: You are not a party to this agreement."}), 403
    return jsonify(db.get_agreement_messages(agreement_id))


@app.post("/api/agreements/<int:agreement_id>/messages")
def send_agreement_message_api(agreement_id):
    agr = db.get_agreement_by_id(agreement_id)
    if not agr:
        return jsonify({"message": "Agreement not found"}), 404
    data = request.get_json() or {}
    caller, auth_err = _resolve_optional_caller(data.get("sender_id"))
    if auth_err:
        return auth_err
    if not caller or caller.get("role") not in ["Tenant", "Landlord"] or not _can_access_agreement_messages(caller, agr):
        return jsonify({"message": "Access Denied: Only the agreement's Tenant or Landlord can send messages here."}), 403
    body = data.get("body", "").strip()
    if not body:
        return jsonify({"message": "Message body cannot be empty"}), 400
    msg = db.send_agreement_message(agreement_id, int(caller["user_id"]), body)
    return jsonify(msg), 201


@app.get("/api/disputes/<int:dispute_id>/messages")
def get_dispute_messages_api(dispute_id):
    disp = db.get_dispute_by_id(dispute_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404
    caller, auth_err = _resolve_optional_caller(request.args.get("user_id") or request.args.get("userId"))
    if auth_err:
        return auth_err
    if caller and not _can_access_dispute_messages(caller, disp):
        return jsonify({"message": "Access Denied: You are not authorized to view this dispute thread."}), 403
    return jsonify(db.get_messages(dispute_id))

@app.post("/api/disputes/<int:dispute_id>/messages")
def send_dispute_message_api(dispute_id):
    disp = db.get_dispute_by_id(dispute_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404
    data = request.get_json() or {}
    caller, auth_err = _resolve_optional_caller(data.get("sender_id"))
    if auth_err:
        return auth_err
    if caller:
        if caller.get("role") == "Admin" or not _can_access_dispute_messages(caller, disp):
            return jsonify({"message": "Access Denied: You cannot post messages to this dispute thread."}), 403
        sender_id = int(caller["user_id"])
    else:
        sender_id = int(data.get("sender_id", 1))
    body = data.get("body", "").strip()

    if not body:
        return jsonify({"message": "Message body cannot be empty"}), 400

    msg = db.send_message(dispute_id, sender_id, body)
    return jsonify(msg), 201

@app.get("/api/disputes/<int:dispute_id>/timeline")
def get_timeline_api(dispute_id):
    """Compiles unified chronological timeline for mediator review (Slide 14 & 22 Step 6)."""
    return jsonify(db.get_case_timeline(dispute_id))

# ========================================================
# 6. ML DECISION SUPPORT (FR9, Slide 16 & 22 Step 6, 7)
# ========================================================

def _authorize_mediator_only(fallback_user_id=None):
    """Checks Bearer JWT first, then explicit user_id, requiring Mediator role exclusively."""
    return _authorize_roles(
        ["Mediator"],
        "Access Denied: ML Decision Support is an assistive tool restricted exclusively to certified Mediators.",
        fallback_user_id,
    )


@app.post("/api/disputes/<int:dispute_id>/analyze")
def analyze_dispute_api(dispute_id):
    """
    Runs ML Pipeline:
    1. TF-IDF + Logistic Regression classification on dispute text
    2. Cosine similarity against agreement clauses
    3. Synthesizes risk factor and actionable recommendation for mediator
    """
    data = request.get_json(silent=True) or {}
    user_id = data.get("user_id") or request.args.get("user_id")
    _, auth_err = _authorize_mediator_only(user_id)
    if auth_err:
        return auth_err

    disp = db.get_dispute_by_id(dispute_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404

    agr = db.get_agreement_by_id(disp["agreement_id"])
    evidence_list = db.get_evidence(dispute_id)

    analysis = ml_support.analyze_dispute(disp, agr, evidence_list)
    best_clause = analysis["matched_clause"]
    best_sim = analysis["clause_matches"][0]["similarity_score"] if analysis["clause_matches"] else 0.0
    clause_ref = best_clause["title"] if best_clause else "No Matching Clause"

    saved_result = db.record_ml_analysis(
        dispute_id=dispute_id,
        clause_id=best_clause["clause_id"] if best_clause else None,
        label=analysis["category"],
        score=best_sim if best_sim > 0 else (analysis["confidence"] / 100.0),
        matched_clause_title=clause_ref,
        recommendation=analysis["recommendation"],
        risk_level=analysis["risk_level"],
        confidence=analysis["confidence"],
        extra_meta={
            "confidence_band": analysis["confidence_band"],
            "is_reliable": analysis["is_reliable"],
            "status_label": analysis["status_label"],
            "risk_factors": analysis["risk_factors"],
            "clause_verified": analysis["clause_verified"],
            "evidence_count": analysis["evidence_count"],
            "missing_evidence": analysis["missing_evidence"],
        },
    )

    db.log_audit(
        disp.get("mediator_id", 3),
        "RUN_ML_ANALYSIS",
        "DISPUTE",
        dispute_id,
        f"ML pipeline evaluated {disp.get('code')}: {analysis['category']} ({analysis['confidence']}% confidence, reliable={analysis['is_reliable']})",
    )

    return jsonify({
        "result_id": saved_result["result_id"],
        **analysis,
    })

@app.get("/api/disputes/<int:dispute_id>/ml-results")
def get_ml_results_api(dispute_id):
    return jsonify(db.get_ml_results(dispute_id))

@app.put("/api/disputes/<int:dispute_id>/review-ml")
def review_ml_api(dispute_id):
    """Human-in-the-loop: Mediator accepts or rejects ML suggestion (Slide 16 & 22 Step 7)."""
    data = request.get_json() or {}
    result_id = int(data.get("result_id", 1))
    status = data.get("status", "Accepted")  # Accepted or Rejected
    mediator_id = data.get("mediator_id")
    notes = data.get("notes", "")

    caller, auth_err = _authorize_mediator_only(mediator_id)
    if auth_err:
        return auth_err

    existing = db.get_ml_result_by_id(result_id)
    if not existing:
        return jsonify({"message": "ML result not found"}), 404

    if status == "Accepted" and (not existing.get("is_reliable", True) or float(existing.get("confidence", 0.0)) < ml_support.CONFIDENCE_MIN_THRESHOLD):
        return jsonify({
            "message": "Cannot accept an unreliable or low-confidence AI suggestion. Request additional evidence or conduct a manual review."
        }), 400

    actor_id = int(caller.get("user_id") or mediator_id or 3)
    reviewed = db.review_ml_result(result_id, status, actor_id, notes)
    return jsonify(reviewed)


@app.post("/api/disputes/<int:dispute_id>/request-evidence")
def request_additional_evidence_api(dispute_id):
    """Mediator requests additional supporting evidence or clarification from parties."""
    data = request.get_json() or {}
    caller, auth_err = _authorize_mediator_only(data.get("mediator_id"))
    if auth_err:
        return auth_err

    disp = db.get_dispute_by_id(dispute_id)
    if not disp:
        return jsonify({"message": "Dispute not found"}), 404

    details = (data.get("details") or "").strip()
    if not details:
        details = "Mediator requested additional supporting evidence and clarification before completing review."

    actor_id = int(caller.get("user_id") or 3)
    msg = db.send_message(dispute_id, actor_id, f"[Mediator Evidence Request] {details}")
    if disp.get("status") != "RESOLVED":
        db.update_dispute_status(dispute_id, "EVIDENCE COLLECTION", actor_id)
    db.log_audit(actor_id, "REQUEST_EVIDENCE", "DISPUTE", dispute_id, f"Mediator requested additional evidence for {disp.get('code')}")
    return jsonify({"message": "Evidence request sent to parties", "case_message": msg}), 201

# ========================================================
# 7. ADMIN & AUDIT TRAIL ENDPOINTS (FR12, Slide 14 & 19)
# ========================================================

@app.get("/api/admin/users")
def get_admin_users_api():
    _, auth_err = _authorize_roles(
        ["Admin"],
        "Access Denied: Admin privileges required.",
        request.args.get("user_id"),
    )
    if auth_err:
        return auth_err
    return jsonify(db.get_all_users())

@app.get("/api/admin/audit-logs")
def get_audit_logs_api():
    """Returns tamper-evident system audit log stream (Slide 19)."""
    _, auth_err = _authorize_roles(
        ["Admin"],
        "Access Denied: Admin privileges required.",
        request.args.get("user_id"),
    )
    if auth_err:
        return auth_err
    return jsonify(db.get_audit_logs(limit=100))

@app.get("/api/admin/stats")
def get_platform_stats_api():
    """Overview metrics for admin dashboard."""
    _, auth_err = _authorize_roles(
        ["Admin"],
        "Access Denied: Admin privileges required.",
        request.args.get("user_id"),
    )
    if auth_err:
        return auth_err
    users = db.get_all_users()
    agrs = db.get_agreements()
    disps = db.get_disputes()
    evs = db.get_evidence()

    return jsonify({
        "total_users": len(users),
        "total_agreements": len(agrs),
        "total_disputes": len(disps),
        "open_disputes": len([d for d in disps if d.get("status") != "RESOLVED"]),
        "resolved_disputes": len([d for d in disps if d.get("status") == "RESOLVED"]),
        "total_evidence": len(evs),
        "system_status": "Healthy (PostgreSQL + ML Service Active)"
    })

@app.get("/", defaults={"path": ""})
@app.get("/<path:path>")
def serve_spa_or_root(path):
    """Serves the built React frontend when present, or the API status page in backend-only dev."""
    if path.startswith("api/"):
        return jsonify({"message": "API endpoint not found"}), 404
    if os.path.isdir(FRONTEND_DIST):
        target = os.path.join(FRONTEND_DIST, path)
        if path and os.path.isfile(target):
            return send_from_directory(FRONTEND_DIST, path)
        index_file = os.path.join(FRONTEND_DIST, "index.html")
        if os.path.isfile(index_file):
            return send_from_directory(FRONTEND_DIST, "index.html")
    return api_root()


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    host = "0.0.0.0" if os.getenv("PORT") else "127.0.0.1"
    app.run(host=host, port=port, debug=debug)
