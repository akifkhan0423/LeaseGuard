import os
import hashlib
import mimetypes
from datetime import datetime
import bcrypt
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load .env variables
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "leaseguard_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

def hash_password(password: str) -> str:
    """Hashes a plain password using bcrypt."""
    salt = bcrypt.gensalt(rounds=10)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return plain_password == hashed_password

def calculate_sha256(file_bytes: bytes) -> str:
    """Computes SHA-256 integrity checksum for evidence files (Slide 13 & 19)."""
    return hashlib.sha256(file_bytes).hexdigest()

# ========================================================
# INITIAL SEED DATA SPECIFICATION (Slides 10, 15, 17, 18, 19, 22)
# ========================================================

RAW_USERS = [
    {
        "user_id": 1,
        "name": "Test Tenant",
        "email": "tenant@leaseguard.demo",
        "password": "demo123",
        "role": "Tenant",
        "phone": "+91 98765 43210",
        "created_at": "2026-01-01 10:00:00"
    },
    {
        "user_id": 2,
        "name": "Test Landlord",
        "email": "landlord@leaseguard.demo",
        "password": "demo123",
        "role": "Landlord",
        "phone": "+91 98450 11223",
        "created_at": "2026-01-01 10:00:00"
    },
    {
        "user_id": 3,
        "name": "Case Mediator",
        "email": "mediator@leaseguard.demo",
        "password": "demo123",
        "role": "Mediator",
        "phone": "+91 94480 99887",
        "created_at": "2026-01-01 10:00:00"
    },
    {
        "user_id": 4,
        "name": "System Admin",
        "email": "admin@leaseguard.demo",
        "password": "demo123",
        "role": "Admin",
        "phone": "+91 98860 00112",
        "created_at": "2026-01-01 10:00:00"
    },
]

RAW_AGREEMENTS = [
    {
        "agreement_id": 1,
        "code": "AGR-2026-001",
        "landlord_id": 2,
        "landlord_name": "Test Landlord",
        "tenant_id": 1,
        "tenant_name": "Test Tenant",
        "property_address": "Green Valley Apartment, Unit 204, Koramangala, Bengaluru",
        "start_date": "2026-01-01",
        "end_date": "2026-12-31",
        "monthly_rent": 22000.00,
        "deposit": 66000.00,
        "status": "Active",  # Draft, Active, Disputed, Closed
        "document_key": "Rental_Agreement_AGR-2026-001.pdf",
        "created_at": "2026-01-01 11:30:00"
    }
]

RAW_CLAUSES = [
    {
        "clause_id": 1,
        "agreement_id": 1,
        "clause_no": 1,
        "title": "Rent Payment Terms",
        "clause_text": "Monthly rent of ₹22,000 must be paid on or before the 5th of each calendar month. Late payments attract a penalty of ₹500 per week.",
        "category": "Rent Payment"
    },
    {
        "clause_id": 2,
        "agreement_id": 1,
        "clause_no": 2,
        "title": "Security Deposit & Refund",
        "clause_text": "A refundable interest-free security deposit of ₹66,000 is held in escrow. Deductions are strictly limited to verified, itemized damage repairs and unpaid utilities, payable within 15 days of key handover.",
        "category": "Security Deposit"
    },
    {
        "clause_id": 3,
        "agreement_id": 1,
        "clause_no": 3,
        "title": "Maintenance & Structural Repairs",
        "clause_text": "Routine maintenance exceeding ₹1,000 and all major structural, plumbing, and electrical repairs are the sole responsibility of the landlord unless caused by tenant negligence.",
        "category": "Maintenance"
    },
    {
        "clause_id": 4,
        "agreement_id": 1,
        "clause_no": 4,
        "title": "Notice Period & Termination",
        "clause_text": "Either party may terminate the tenancy by providing 30 days written notice or one month rent in lieu of notice.",
        "category": "Termination"
    }
]

RAW_DISPUTES = [
    {
        "dispute_id": 1,
        "code": "DSP-001",
        "agreement_id": 1,
        "raised_by": 1,
        "raised_by_name": "Test Tenant",
        "respondent_id": 2,
        "respondent_name": "Test Landlord",
        "mediator_id": 3,
        "mediator_name": "Case Mediator",
        "title": "Unjustified security deposit deduction for normal wall wear",
        "category": "Security Deposit",
        "description": "Upon move-out handover, the landlord deducted ₹15,000 from the deposit citing painting charges, without providing any painting tax invoice, condition photo comparison, or notice before withholding.",
        "amount": 15000.00,
        "status": "UNDER REVIEW",  # OPEN -> EVIDENCE COLLECTION -> UNDER REVIEW -> RESOLVED
        "priority": "Medium",
        "outcome": "",
        "created_at": "2026-09-05 14:20:00",
        "resolved_at": None
    },
    {
        "dispute_id": 2,
        "code": "DSP-002",
        "agreement_id": 1,
        "raised_by": 1,
        "raised_by_name": "Test Tenant",
        "respondent_id": 2,
        "respondent_name": "Test Landlord",
        "mediator_id": 3,
        "mediator_name": "Case Mediator",
        "title": "Bathroom plumbing leakage repair cost reimbursement",
        "category": "Maintenance",
        "description": "Master bathroom pipe joint leakage caused seepage. Landlord did not dispatch a plumber after 2 weeks of notice, so tenant arranged emergency repair costing ₹4,500.",
        "amount": 4500.00,
        "status": "RESOLVED",
        "priority": "Low",
        "outcome": "Mediated Settlement: Landlord agreed to reimburse ₹4,500 by crediting the subsequent month rent. Both parties accepted terms.",
        "created_at": "2026-08-10 09:30:00",
        "resolved_at": "2026-08-25 17:00:00"
    }
]

RAW_EVIDENCE = [
    {
        "evidence_id": 1,
        "code": "EV-001",
        "dispute_id": 1,
        "uploaded_by": 1,
        "uploader_name": "Test Tenant",
        "type": "Agreement",
        "file_name": "Signed_Lease_Agreement.pdf",
        "file_key": "Signed_Lease_Agreement.pdf",
        "sha256": "8f4e2b0244719710e4a0801ff4d2822a1f52ee804719b67d45f8f6d90a8372f1",
        "note": "Clause 2 explicitly requires itemized tax invoices for any deductions.",
        "status": "Verified",
        "uploaded_at": "2026-09-05 15:00:00"
    },
    {
        "evidence_id": 2,
        "code": "EV-002",
        "dispute_id": 1,
        "uploaded_by": 1,
        "uploader_name": "Test Tenant",
        "type": "Financial",
        "file_name": "Deposit_Bank_Statement.pdf",
        "file_key": "Deposit_Bank_Statement.pdf",
        "sha256": "4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a",
        "note": "Bank statement showing initial ₹66,000 NEFT transfer on Jan 1st.",
        "status": "Verified",
        "uploaded_at": "2026-09-05 15:30:00"
    },
    {
        "evidence_id": 3,
        "code": "EV-003",
        "dispute_id": 1,
        "uploaded_by": 2,
        "uploader_name": "Test Landlord",
        "type": "Visual",
        "file_name": "Living_Room_Wall_Damage.jpg",
        "file_key": "Living_Room_Wall_Damage.jpg",
        "sha256": "ef2d127de37b942baad06145e54b0c619a1f22327b2ebbcfbec78f5564afe39d",
        "note": "Scuff marks and picture hook holes left on the north living room wall.",
        "status": "Verified",
        "uploaded_at": "2026-09-07 11:15:00"
    },
    {
        "evidence_id": 4,
        "code": "EV-004",
        "dispute_id": 1,
        "uploaded_by": 1,
        "uploader_name": "Test Tenant",
        "type": "Temporal",
        "file_name": "Move_Out_Handover_Receipt.pdf",
        "file_key": "Move_Out_Handover_Receipt.pdf",
        "sha256": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
        "note": "Signed handover slip dated 31 August with no damage annotations.",
        "status": "Verified",
        "uploaded_at": "2026-09-08 09:20:00"
    },
    {
        "evidence_id": 5,
        "code": "EV-005",
        "dispute_id": 1,
        "uploaded_by": 1,
        "uploader_name": "Test Tenant",
        "type": "Communication",
        "file_name": "WhatsApp_Chat_Notice.pdf",
        "file_key": "WhatsApp_Chat_Notice.pdf",
        "sha256": "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae",
        "note": "WhatsApp chat export documenting 30-day move-out notice provided on July 28.",
        "status": "Pending",
        "uploaded_at": "2026-09-09 16:45:00"
    }
]

RAW_MESSAGES = [
    {
        "message_id": 1,
        "dispute_id": 1,
        "sender_id": 1,
        "sender_name": "Test Tenant",
        "sender_role": "Tenant",
        "body": "I have vacated the apartment in clean condition as per move-in standards. Please refund the ₹15,000 deduction or share the contractor receipt.",
        "sent_at": "2026-09-05 16:00:00"
    },
    {
        "message_id": 2,
        "dispute_id": 1,
        "sender_id": 2,
        "sender_name": "Test Landlord",
        "sender_role": "Landlord",
        "body": "The living room wall had nail holes and repainting the entire section was necessary before welcoming the next tenant. I uploaded the photo.",
        "sent_at": "2026-09-07 11:20:00"
    },
    {
        "message_id": 3,
        "dispute_id": 1,
        "sender_id": 3,
        "sender_name": "Case Mediator",
        "sender_role": "Mediator",
        "body": "I am reviewing this dispute under Clause 2 of AGR-2026-001. Under Indian Tenancy standards, normal wear and tear cannot be unilaterally withheld. Landlord: Please provide the painter's itemized GST invoice.",
        "sent_at": "2026-09-09 10:15:00"
    }
]

RAW_ML_RESULTS = [
    {
        "result_id": 1,
        "dispute_id": 1,
        "clause_id": 2,
        "label": "Security Deposit",
        "score": 0.942,
        "confidence": 94.2,
        "matched_clause_title": "Security Deposit & Refund",
        "recommendation": "Clause 2 governs this dispute. Suggest refunding ₹12,000 to tenant and allowing max ₹3,000 for verified patch repair with bill.",
        "risk_level": "Medium",
        "review_status": "Pending",  # Pending, Accepted, Rejected
        "reviewed_by": None,
        "review_notes": ""
    }
]

RAW_AUDIT_LOGS = [
    {
        "log_id": 1,
        "user_id": 2,
        "user_name": "Test Landlord",
        "action": "CREATE_AGREEMENT",
        "entity_type": "AGREEMENT",
        "entity_id": 1,
        "details": "Registered new tenancy agreement AGR-2026-001 for Green Valley Apartment",
        "timestamp": "2026-01-01 11:30:00"
    },
    {
        "log_id": 2,
        "user_id": 1,
        "user_name": "Test Tenant",
        "action": "ACCEPT_AGREEMENT",
        "entity_type": "AGREEMENT",
        "entity_id": 1,
        "details": "Tenant accepted lease agreement AGR-2026-001 digital terms",
        "timestamp": "2026-01-01 14:00:00"
    },
    {
        "log_id": 3,
        "user_id": 1,
        "user_name": "Test Tenant",
        "action": "RAISE_DISPUTE",
        "entity_type": "DISPUTE",
        "entity_id": 1,
        "details": "Opened dispute DSP-001 (Security deposit deduction ₹15,000)",
        "timestamp": "2026-09-05 14:20:00"
    },
    {
        "log_id": 4,
        "user_id": 4,
        "user_name": "System Admin",
        "action": "ASSIGN_MEDIATOR",
        "entity_type": "DISPUTE",
        "entity_id": 1,
        "details": "Assigned Case Mediator to DSP-001",
        "timestamp": "2026-09-06 09:00:00"
    },
    {
        "log_id": 5,
        "user_id": 1,
        "user_name": "Test Tenant",
        "action": "UPLOAD_EVIDENCE",
        "entity_type": "EVIDENCE",
        "entity_id": 1,
        "details": "Uploaded Signed_Lease_Agreement.pdf (SHA-256 verified)",
        "timestamp": "2026-09-05 15:00:00"
    }
]

# ========================================================
# IN-MEMORY DUAL ENGINE (Mirrors PostgreSQL state)
# ========================================================

MEM_USERS = []
MEM_AGREEMENTS = []
MEM_CLAUSES = []
MEM_DISPUTES = []
MEM_EVIDENCE = []
MEM_MESSAGES = []
MEM_AGR_MESSAGES = []
MEM_ML_RESULTS = []
MEM_AUDIT_LOGS = []

def reset_and_seed_in_memory():
    """Initializes in-memory database with pre-hashed passwords."""
    global MEM_USERS, MEM_AGREEMENTS, MEM_CLAUSES, MEM_DISPUTES
    global MEM_EVIDENCE, MEM_MESSAGES, MEM_ML_RESULTS, MEM_AUDIT_LOGS

    MEM_USERS = []
    for u in RAW_USERS:
        item = dict(u)
        item["password_hash"] = hash_password(u["password"])
        MEM_USERS.append(item)

    MEM_AGREEMENTS = [dict(a) for a in RAW_AGREEMENTS]
    MEM_CLAUSES = [dict(c) for c in RAW_CLAUSES]
    MEM_DISPUTES = [dict(d) for d in RAW_DISPUTES]
    MEM_EVIDENCE = [dict(e) for e in RAW_EVIDENCE]
    MEM_MESSAGES = [dict(m) for m in RAW_MESSAGES]
    MEM_AGR_MESSAGES = []
    MEM_ML_RESULTS = [dict(r) for r in RAW_ML_RESULTS]
    MEM_AUDIT_LOGS = [dict(l) for l in RAW_AUDIT_LOGS]

reset_and_seed_in_memory()

# ========================================================
# POSTGRESQL INITIALIZATION & SCHEMA DDL
# ========================================================

def get_db_connection():
    """Returns a psycopg2 database connection."""
    if DATABASE_URL:
        return psycopg2.connect(
            DATABASE_URL,
            cursor_factory=RealDictCursor,
            connect_timeout=15
        )
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
        connect_timeout=3
    )

def init_db():
    """Initializes PostgreSQL tables matching Slides 17, 18, 19 if credentials are valid."""
    if not DATABASE_URL and (not DB_PASSWORD or DB_PASSWORD == "your_postgres_password_here"):
        print("[LeaseGuard DB] PostgreSQL password/DATABASE_URL not provided. Running active in-memory storage engine.")
        return False

    try:
        if not DATABASE_URL:
            # Check / create local database
            conn_init = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                dbname="postgres",
                user=DB_USER,
                password=DB_PASSWORD,
                connect_timeout=3
            )
            conn_init.autocommit = True
            with conn_init.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
                if not cur.fetchone():
                    cur.execute(f'CREATE DATABASE "{DB_NAME}"')
                    print(f"[LeaseGuard DB] Created PostgreSQL database: {DB_NAME}")
            conn_init.close()

        # Connect to leaseguard_db and run DDL
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            # 1. Users
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    role VARCHAR(50) NOT NULL CHECK (role IN ('Tenant', 'Landlord', 'Mediator', 'Admin', 'Administrator')),
                    phone VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 2. Agreement
            cur.execute("""
                CREATE TABLE IF NOT EXISTS agreement (
                    agreement_id SERIAL PRIMARY KEY,
                    code VARCHAR(50) UNIQUE NOT NULL,
                    landlord_id INT REFERENCES users(user_id),
                    tenant_id INT REFERENCES users(user_id),
                    property_address TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE NOT NULL,
                    monthly_rent DECIMAL(12, 2) NOT NULL,
                    deposit DECIMAL(12, 2) NOT NULL,
                    status VARCHAR(50) DEFAULT 'Draft',
                    document_key VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 3. Clause
            cur.execute("""
                CREATE TABLE IF NOT EXISTS clause (
                    clause_id SERIAL PRIMARY KEY,
                    agreement_id INT REFERENCES agreement(agreement_id) ON DELETE CASCADE,
                    clause_no INT NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    clause_text TEXT NOT NULL,
                    category VARCHAR(100) NOT NULL
                );
            """)

            # 4. Dispute
            cur.execute("""
                CREATE TABLE IF NOT EXISTS dispute (
                    dispute_id SERIAL PRIMARY KEY,
                    code VARCHAR(50) UNIQUE NOT NULL,
                    agreement_id INT REFERENCES agreement(agreement_id),
                    raised_by INT REFERENCES users(user_id),
                    mediator_id INT REFERENCES users(user_id),
                    title VARCHAR(255) NOT NULL,
                    category VARCHAR(100) NOT NULL,
                    description TEXT NOT NULL,
                    amount DECIMAL(12, 2) DEFAULT 0.0,
                    status VARCHAR(50) DEFAULT 'OPEN',
                    priority VARCHAR(50) DEFAULT 'Medium',
                    outcome TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved_at TIMESTAMP
                );
            """)

            # 5. Evidence
            cur.execute("""
                CREATE TABLE IF NOT EXISTS evidence (
                    evidence_id SERIAL PRIMARY KEY,
                    code VARCHAR(50) UNIQUE NOT NULL,
                    dispute_id INT REFERENCES dispute(dispute_id) ON DELETE CASCADE,
                    uploaded_by INT REFERENCES users(user_id),
                    type VARCHAR(50) NOT NULL,
                    file_name VARCHAR(255) NOT NULL,
                    file_key VARCHAR(255) NOT NULL,
                    sha256 CHAR(64) NOT NULL,
                    note TEXT,
                    status VARCHAR(50) DEFAULT 'Pending',
                    file_data BYTEA,
                    mime_type VARCHAR(120),
                    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                ALTER TABLE evidence
                ADD COLUMN IF NOT EXISTS file_data BYTEA,
                ADD COLUMN IF NOT EXISTS mime_type VARCHAR(120);
            """)

            # 6. Message
            cur.execute("""
                CREATE TABLE IF NOT EXISTS message (
                    message_id SERIAL PRIMARY KEY,
                    dispute_id INT REFERENCES dispute(dispute_id) ON DELETE CASCADE,
                    sender_id INT REFERENCES users(user_id),
                    body TEXT NOT NULL,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 6b. Agreement Message (FR7 - Direct Lease Communication)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS agreement_message (
                    message_id SERIAL PRIMARY KEY,
                    agreement_id INT REFERENCES agreement(agreement_id) ON DELETE CASCADE,
                    sender_id INT REFERENCES users(user_id),
                    body TEXT NOT NULL,
                    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 7. ML Result
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ml_result (
                    result_id SERIAL PRIMARY KEY,
                    dispute_id INT REFERENCES dispute(dispute_id) ON DELETE CASCADE,
                    clause_id INT REFERENCES clause(clause_id),
                    label VARCHAR(100) NOT NULL,
                    score FLOAT NOT NULL,
                    confidence FLOAT NOT NULL,
                    matched_clause_title VARCHAR(255),
                    recommendation TEXT,
                    risk_level VARCHAR(50),
                    review_status VARCHAR(50) DEFAULT 'Pending',
                    reviewed_by INT REFERENCES users(user_id),
                    review_notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # 8. Audit Log
            cur.execute("""
                CREATE TABLE IF NOT EXISTS audit_log (
                    log_id SERIAL PRIMARY KEY,
                    user_id INT REFERENCES users(user_id),
                    action VARCHAR(100) NOT NULL,
                    entity_type VARCHAR(100) NOT NULL,
                    entity_id INT,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Seed if empty
            cur.execute("SELECT COUNT(*) as count FROM users")
            if cur.fetchone()["count"] == 0:
                for u in RAW_USERS:
                    cur.execute("""
                        INSERT INTO users (user_id, name, email, password_hash, role, phone)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (u["user_id"], u["name"], u["email"], hash_password(u["password"]), u["role"], u["phone"]))

                for a in RAW_AGREEMENTS:
                    cur.execute("""
                        INSERT INTO agreement (agreement_id, code, landlord_id, tenant_id, property_address, start_date, end_date, monthly_rent, deposit, status, document_key)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (a["agreement_id"], a["code"], a["landlord_id"], a["tenant_id"], a["property_address"], a["start_date"], a["end_date"], a["monthly_rent"], a["deposit"], a["status"], a["document_key"]))

                for c in RAW_CLAUSES:
                    cur.execute("""
                        INSERT INTO clause (clause_id, agreement_id, clause_no, title, clause_text, category)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (c["clause_id"], c["agreement_id"], c["clause_no"], c["title"], c["clause_text"], c["category"]))

                for d in RAW_DISPUTES:
                    cur.execute("""
                        INSERT INTO dispute (dispute_id, code, agreement_id, raised_by, mediator_id, title, category, description, amount, status, priority, outcome)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (d["dispute_id"], d["code"], d["agreement_id"], d["raised_by"], d["mediator_id"], d["title"], d["category"], d["description"], d["amount"], d["status"], d["priority"], d["outcome"]))

                for e in RAW_EVIDENCE:
                    cur.execute("""
                        INSERT INTO evidence (evidence_id, code, dispute_id, uploaded_by, type, file_name, file_key, sha256, note, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (e["evidence_id"], e["code"], e["dispute_id"], e["uploaded_by"], e["type"], e["file_name"], e["file_key"], e["sha256"], e["note"], e["status"]))

                for m in RAW_MESSAGES:
                    cur.execute("""
                        INSERT INTO message (message_id, dispute_id, sender_id, body)
                        VALUES (%s, %s, %s, %s)
                    """, (m["message_id"], m["dispute_id"], m["sender_id"], m["body"]))

                for r in RAW_ML_RESULTS:
                    cur.execute("""
                        INSERT INTO ml_result (result_id, dispute_id, clause_id, label, score, confidence, matched_clause_title, recommendation, risk_level, review_status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (r["result_id"], r["dispute_id"], r["clause_id"], r["label"], r["score"], r["confidence"], r["matched_clause_title"], r["recommendation"], r["risk_level"], r["review_status"]))

                for l in RAW_AUDIT_LOGS:
                    cur.execute("""
                        INSERT INTO audit_log (log_id, user_id, action, entity_type, entity_id, details)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (l["log_id"], l["user_id"], l["action"], l["entity_type"], l["entity_id"], l["details"]))

                print("[LeaseGuard DB] Seeded all 8 tables in PostgreSQL successfully.")

            # Ensure all SERIAL sequences match current MAX(id) values
            seq_tables = [
                ("users", "user_id"),
                ("agreement", "agreement_id"),
                ("clause", "clause_id"),
                ("dispute", "dispute_id"),
                ("evidence", "evidence_id"),
                ("message", "message_id"),
                ("agreement_message", "message_id"),
                ("ml_result", "result_id"),
                ("audit_log", "log_id"),
            ]
            for tbl, col in seq_tables:
                cur.execute(
                    f"SELECT setval(pg_get_serial_sequence('{tbl}', '{col}'), "
                    f"COALESCE((SELECT MAX({col}) FROM {tbl}), 1), "
                    f"(SELECT COUNT(*) > 0 FROM {tbl}))"
                )

        conn.close()
        return True
    except Exception as e:
        print(f"[LeaseGuard DB] PostgreSQL initialization error: {e}")
        return False

# ========================================================
# HIGH-LEVEL DATA REPOSITORY API (Slide 20)
# ========================================================

# --- Users ---

def find_user_by_email(email: str):
    """Finds user by email."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(%s)", (email,))
            user = cur.fetchone()
            conn.close()
            if user:
                return dict(user)
    except Exception:
        pass

    for u in MEM_USERS:
        if u["email"].lower() == email.lower():
            return u
    return None

def find_user_by_id(user_id: int):
    """Finds user by ID."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM users WHERE user_id = %s", (user_id,))
            user = cur.fetchone()
            conn.close()
            if user:
                return dict(user)
    except Exception:
        pass

    for u in MEM_USERS:
        if u["user_id"] == user_id:
            return u
    return None

def get_all_users():
    """Returns list of all users for admin."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, name, email, role, phone, created_at FROM users ORDER BY user_id ASC")
            rows = cur.fetchall()
            conn.close()
            return [dict(r) for r in rows]
    except Exception:
        pass

    return [{
        "user_id": u["user_id"],
        "name": u["name"],
        "email": u["email"],
        "role": u["role"],
        "phone": u.get("phone", ""),
        "created_at": u.get("created_at", "")
    } for u in MEM_USERS]

def create_user(name: str, email: str, plain_password: str, role: str):
    """Registers a new user."""
    hashed = hash_password(plain_password)
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO users (name, email, password_hash, role)
                VALUES (%s, %s, %s, %s)
                RETURNING user_id, name, email, role, created_at
            """, (name, email, hashed, role))
            new_user = cur.fetchone()
            conn.close()
            log_audit(new_user["user_id"], "USER_REGISTER", "USER", new_user["user_id"], f"Registered {role}: {email}")
            return dict(new_user)
    except Exception:
        pass

    new_id = len(MEM_USERS) + 1
    record = {
        "user_id": new_id,
        "name": name,
        "email": email,
        "password_hash": hashed,
        "role": role,
        "created_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    }
    MEM_USERS.append(record)
    log_audit(new_id, "USER_REGISTER", "USER", new_id, f"Registered {role}: {email}")
    return {"user_id": new_id, "name": name, "email": email, "role": role}

# --- Agreements & Clauses (FR2, FR3) ---

def get_agreements(user_id=None, role=None):
    """Returns list of agreements with embedded clauses filtered by user ownership."""
    agreements = []
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            if role == "Tenant" and user_id:
                cur.execute("""
                    SELECT a.*, u1.name as landlord_name, u2.name as tenant_name 
                    FROM agreement a 
                    LEFT JOIN users u1 ON a.landlord_id = u1.user_id 
                    LEFT JOIN users u2 ON a.tenant_id = u2.user_id 
                    WHERE a.tenant_id = %s 
                    ORDER BY a.agreement_id DESC
                """, (user_id,))
            elif role == "Landlord" and user_id:
                cur.execute("""
                    SELECT a.*, u1.name as landlord_name, u2.name as tenant_name 
                    FROM agreement a 
                    LEFT JOIN users u1 ON a.landlord_id = u1.user_id 
                    LEFT JOIN users u2 ON a.tenant_id = u2.user_id 
                    WHERE a.landlord_id = %s 
                    ORDER BY a.agreement_id DESC
                """, (user_id,))
            elif role == "Mediator" and user_id:
                cur.execute("""
                    SELECT DISTINCT a.*, u1.name as landlord_name, u2.name as tenant_name 
                    FROM agreement a 
                    LEFT JOIN users u1 ON a.landlord_id = u1.user_id 
                    LEFT JOIN users u2 ON a.tenant_id = u2.user_id 
                    JOIN dispute d ON a.agreement_id = d.agreement_id 
                    WHERE d.mediator_id = %s OR d.mediator_id IS NULL OR d.status IN ('OPEN', 'EVIDENCE COLLECTION', 'UNDER REVIEW')
                    ORDER BY a.agreement_id DESC
                """, (user_id,))
            else:
                cur.execute("""
                    SELECT a.*, u1.name as landlord_name, u2.name as tenant_name 
                    FROM agreement a 
                    LEFT JOIN users u1 ON a.landlord_id = u1.user_id 
                    LEFT JOIN users u2 ON a.tenant_id = u2.user_id 
                    ORDER BY a.agreement_id DESC
                """)
            agreements = [dict(r) for r in cur.fetchall()]

            for a in agreements:
                cur.execute("SELECT * FROM clause WHERE agreement_id = %s ORDER BY clause_no ASC", (a["agreement_id"],))
                a["clauses"] = [dict(c) for c in cur.fetchall()]
        conn.close()
        return agreements
    except Exception:
        pass

    results = []
    for a in MEM_AGREEMENTS:
        if role == "Tenant" and user_id and a.get("tenant_id") != user_id:
            continue
        if role == "Landlord" and user_id and a.get("landlord_id") != user_id:
            continue
        if role == "Mediator" and user_id:
            mediator_dispute_agrs = {d.get("agreement_id") for d in MEM_DISPUTES if d.get("mediator_id") == user_id or d.get("mediator_id") == 3}
            if a.get("agreement_id") not in mediator_dispute_agrs:
                continue
        item = dict(a)
        item["clauses"] = [dict(c) for c in MEM_CLAUSES if c["agreement_id"] == a["agreement_id"]]
        results.append(item)
    return results

def get_agreement_by_id(agreement_id: int):
    """Finds single agreement with clauses."""
    for a in get_agreements():
        if a["agreement_id"] == agreement_id:
            return a
    return None

def create_agreement(landlord_id: int, property_address: str, tenant_email: str,
                     monthly_rent: float, deposit: float, start_date: str, end_date: str, clauses: list):
    """Creates a new rental agreement with clauses (FR2)."""
    tenant_email = (tenant_email or "").strip()
    tenant = find_user_by_email(tenant_email) if tenant_email else None
    if not tenant and tenant_email:
        derived_name = tenant_email.split("@")[0].replace(".", " ").title()
        tenant = create_user(derived_name, tenant_email, "demo123", "Tenant")
    tenant_id = tenant["user_id"] if tenant else 1
    tenant_name = tenant["name"] if tenant else "Test Tenant"
    landlord = find_user_by_id(landlord_id)
    landlord_name = landlord["name"] if landlord else "Test Landlord"

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(agreement_id), 0) + 1 AS next_id FROM agreement")
            next_num = cur.fetchone()["next_id"]
            code = f"AGR-2026-{next_num:03d}"
            cur.execute("SELECT 1 FROM agreement WHERE code = %s", (code,))
            while cur.fetchone():
                next_num += 1
                code = f"AGR-2026-{next_num:03d}"
                cur.execute("SELECT 1 FROM agreement WHERE code = %s", (code,))

            cur.execute("""
                INSERT INTO agreement (code, landlord_id, tenant_id, property_address, start_date, end_date, monthly_rent, deposit, status, document_key)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Pending Tenant Review', %s)
                RETURNING agreement_id
            """, (code, landlord_id, tenant_id, property_address, start_date, end_date, monthly_rent, deposit, f"Agreement_{code}.pdf"))
            db_agr_id = cur.fetchone()["agreement_id"]

            for idx, c in enumerate(clauses, start=1):
                cur.execute("""
                    INSERT INTO clause (agreement_id, clause_no, title, clause_text, category)
                    VALUES (%s, %s, %s, %s, %s)
                """, (db_agr_id, idx, c.get("title", f"Clause {idx}"), c.get("text", ""), c.get("category", "General")))

            conn.close()
            log_audit(landlord_id, "CREATE_AGREEMENT", "AGREEMENT", db_agr_id, f"Created {code} for {property_address}")
            return get_agreement_by_id(db_agr_id)
    except Exception as e:
        print(f"[LeaseGuard DB] create_agreement DB note: {e}")

    new_id = max([a.get("agreement_id", 0) for a in MEM_AGREEMENTS], default=0) + 1
    code = f"AGR-2026-{new_id:03d}"

    agr = {
        "agreement_id": new_id,
        "code": code,
        "landlord_id": landlord_id,
        "landlord_name": landlord_name,
        "tenant_id": tenant_id,
        "tenant_name": tenant_name,
        "property_address": property_address,
        "start_date": start_date,
        "end_date": end_date,
        "monthly_rent": float(monthly_rent),
        "deposit": float(deposit),
        "status": "Pending Tenant Review",
        "document_key": f"Agreement_{code}.pdf",
        "created_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    }
    MEM_AGREEMENTS.insert(0, agr)

    for idx, c in enumerate(clauses, start=1):
        MEM_CLAUSES.append({
            "clause_id": len(MEM_CLAUSES) + 1,
            "agreement_id": new_id,
            "clause_no": idx,
            "title": c.get("title", f"Clause {idx}"),
            "clause_text": c.get("text", ""),
            "category": c.get("category", "General")
        })

    log_audit(landlord_id, "CREATE_AGREEMENT", "AGREEMENT", new_id, f"Created {code} for {property_address}")
    return get_agreement_by_id(new_id)

def accept_agreement(agreement_id: int, tenant_id: int):
    """Tenant accepts lease terms."""
    db_updated = False
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("UPDATE agreement SET status = 'Active' WHERE agreement_id = %s RETURNING code", (agreement_id,))
            row = cur.fetchone()
            conn.close()
            if row:
                db_updated = True
                log_audit(tenant_id, "ACCEPT_AGREEMENT", "AGREEMENT", agreement_id, f"Tenant accepted {row.get('code')}")
    except Exception:
        pass

    for a in MEM_AGREEMENTS:
        if a["agreement_id"] == agreement_id:
            a["status"] = "Active"
            if not db_updated:
                log_audit(tenant_id, "ACCEPT_AGREEMENT", "AGREEMENT", agreement_id, f"Tenant accepted {a.get('code')}")
            return a

    if db_updated:
        return get_agreement_by_id(agreement_id)
    return None

def create_deduction_claim(agreement_id: int, amount: float, reason: str, landlord_id: int = 2):
    """Landlord submits move-out deposit deduction claim against escrow (FR3)."""
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("""
                ALTER TABLE agreement 
                ADD COLUMN IF NOT EXISTS deduction_claim_amount DECIMAL(12,2),
                ADD COLUMN IF NOT EXISTS deduction_claim_reason TEXT,
                ADD COLUMN IF NOT EXISTS deduction_status VARCHAR(50);
            """)
            cur.execute("""
                UPDATE agreement 
                SET deduction_claim_amount = %s, deduction_claim_reason = %s, deduction_status = 'Pending Tenant Review'
                WHERE agreement_id = %s
            """, (amount, reason, agreement_id))
            conn.close()
    except Exception as e:
        print(f"[LeaseGuard DB] deduction claim note: {e}")

    for a in MEM_AGREEMENTS:
        if a["agreement_id"] == agreement_id:
            a["deduction_claim_amount"] = float(amount)
            a["deduction_claim_reason"] = reason
            a["deduction_status"] = "Pending Tenant Review"
            log_audit(landlord_id, "CLAIM_DEDUCTION", "AGREEMENT", agreement_id, f"Landlord filed deposit deduction claim of ₹{amount}: {reason}")
            return a
    return get_agreement_by_id(agreement_id)

def dispute_deduction_claim(agreement_id: int, tenant_id: int = 1):
    """Tenant contests landlord deduction claim, creating an official dispute case for mediation."""
    agr = get_agreement_by_id(agreement_id)
    amount = float(agr.get("deduction_claim_amount") or 25000.0) if agr else 25000.0
    reason = agr.get("deduction_claim_reason") if agr and agr.get("deduction_claim_reason") else "Wall paint damage and scuff marks"

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("UPDATE agreement SET deduction_status = 'Disputed' WHERE agreement_id = %s", (agreement_id,))
            conn.close()
    except Exception:
        pass

    for a in MEM_AGREEMENTS:
        if a["agreement_id"] == agreement_id:
            a["deduction_status"] = "Disputed"

    title = f"Dispute over ₹{int(amount):,} deposit deduction for {reason}"
    description = f"Tenant contests landlord move-out deduction claim of ₹{int(amount):,} for '{reason}'. Tenant maintains that damages constitute normal wear-and-tear under Clause 2 and landlord lacks itemized tax receipts."
    disp = create_dispute(tenant_id, agreement_id, title, "Security Deposit", description, amount)
    assign_mediator(disp["dispute_id"], 3, 4)
    log_audit(tenant_id, "CONTEST_DEDUCTION", "DISPUTE", disp["dispute_id"], f"Tenant contested ₹{amount} deduction for {reason}")
    return disp

def accept_deduction_claim(agreement_id: int, tenant_id: int = 1):
    """Tenant accepts landlord deduction claim, releasing escrow accordingly."""
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("UPDATE agreement SET deduction_status = 'Settled' WHERE agreement_id = %s", (agreement_id,))
            conn.close()
    except Exception:
        pass

    for a in MEM_AGREEMENTS:
        if a["agreement_id"] == agreement_id:
            a["deduction_status"] = "Settled"
            log_audit(tenant_id, "ACCEPT_DEDUCTION", "AGREEMENT", agreement_id, "Tenant accepted deposit deduction terms")
            return a
    return get_agreement_by_id(agreement_id)

# --- Disputes (FR4, FR10, Slide 15) ---

def get_disputes(user_id=None, role=None):
    """Returns list of disputes matching role filters and user ownership."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            query = """
                SELECT d.*, 
                       u1.name as raised_by_name,
                       u2.name as mediator_name,
                       a.code as agreement_code,
                       a.property_address,
                       a.landlord_id,
                       a.tenant_id
                FROM dispute d
                LEFT JOIN users u1 ON d.raised_by = u1.user_id
                LEFT JOIN users u2 ON d.mediator_id = u2.user_id
                LEFT JOIN agreement a ON d.agreement_id = a.agreement_id
            """
            conditions = []
            params = []
            if user_id and role == "Tenant":
                conditions.append("(d.raised_by = %s OR a.tenant_id = %s)")
                params.extend([user_id, user_id])
            elif user_id and role == "Landlord":
                conditions.append("(a.landlord_id = %s OR d.raised_by = %s)")
                params.extend([user_id, user_id])
            elif user_id and role == "Mediator":
                conditions.append("(d.mediator_id = %s OR d.mediator_id IS NULL OR d.status IN ('OPEN', 'EVIDENCE COLLECTION', 'UNDER REVIEW', 'RESOLVED'))")
                params.append(user_id)
            # Admin sees all disputes

            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            query += " ORDER BY d.dispute_id DESC"
            cur.execute(query, tuple(params) if params else None)
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            return rows
    except Exception:
        pass

    results = []
    for d in MEM_DISPUTES:
        agr = next((a for a in MEM_AGREEMENTS if a.get("agreement_id") == d.get("agreement_id")), None)
        tenant_id = agr.get("tenant_id") if agr else None
        landlord_id = agr.get("landlord_id") if agr else None

        if user_id and role == "Tenant":
            if d.get("raised_by") != user_id and tenant_id != user_id:
                continue
        elif user_id and role == "Landlord":
            if landlord_id != user_id and d.get("raised_by") != user_id:
                continue
        elif user_id and role == "Mediator":
            if d.get("mediator_id") and d.get("mediator_id") != user_id and d.get("mediator_id") != 3:
                continue

        item = dict(d)
        item["evidence_count"] = len([e for e in MEM_EVIDENCE if e["dispute_id"] == d["dispute_id"]])
        results.append(item)
    return results

def get_dispute_by_id(dispute_id):
    """Finds single dispute by ID or Code."""
    try:
        did = int(str(dispute_id).replace("DSP-", ""))
    except Exception:
        did = None
    for d in get_disputes():
        if d.get("dispute_id") == did or str(d.get("code")).lower() == str(dispute_id).lower():
            return d
    return None

def create_dispute(raised_by_id: int, agreement_id: int, title: str, category: str, description: str, amount: float,
                   is_non_monetary: bool = False, zero_amount_reason: str = ""):
    """Creates a new dispute (FR4, Slide 15: starts as OPEN)."""
    user = find_user_by_id(raised_by_id)
    user_name = user["name"] if user else "Test Tenant"
    stored_description = description
    if float(amount or 0.0) == 0.0:
        if is_non_monetary and "[Non-Monetary Dispute]" not in stored_description:
            stored_description = f"{stored_description} [Non-Monetary Dispute]".strip()
        elif zero_amount_reason and zero_amount_reason not in stored_description:
            stored_description = f"{stored_description} [₹0 Claim Reason: {zero_amount_reason}]".strip()

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(dispute_id), 0) + 1 as next_id FROM dispute")
            next_id = cur.fetchone()["next_id"]
            code = f"DSP-{next_id:03d}"
            cur.execute("""
                INSERT INTO dispute (code, agreement_id, raised_by, mediator_id, title, category, description, amount, status, priority)
                VALUES (%s, %s, %s, 3, %s, %s, %s, %s, 'OPEN', 'Medium')
                RETURNING dispute_id, code, agreement_id, raised_by, mediator_id, title, category, description, amount, status, priority, created_at
            """, (code, agreement_id, raised_by_id, title, category, stored_description, amount))
            row = dict(cur.fetchone())
            conn.close()
            row["raised_by_name"] = user_name
            row["mediator_name"] = "Case Mediator"
            row["is_non_monetary"] = bool(is_non_monetary)
            row["zero_amount_reason"] = zero_amount_reason
            MEM_DISPUTES.insert(0, row)
            log_audit(raised_by_id, "RAISE_DISPUTE", "DISPUTE", row["dispute_id"], f"Opened dispute {code}: {title}")
            return row
    except Exception as e:
        print(f"[LeaseGuard DB] create_dispute DB note: {e}")

    new_id = len(MEM_DISPUTES) + 1
    code = f"DSP-{new_id:03d}"
    disp = {
        "dispute_id": new_id,
        "code": code,
        "agreement_id": agreement_id,
        "raised_by": raised_by_id,
        "raised_by_name": user_name,
        "mediator_id": 3,
        "mediator_name": "Case Mediator",
        "title": title,
        "category": category,
        "description": stored_description,
        "amount": float(amount or 0.0),
        "is_non_monetary": bool(is_non_monetary),
        "zero_amount_reason": zero_amount_reason,
        "status": "OPEN",
        "priority": "Medium",
        "outcome": "",
        "created_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "resolved_at": None
    }
    MEM_DISPUTES.insert(0, disp)
    log_audit(raised_by_id, "RAISE_DISPUTE", "DISPUTE", new_id, f"Opened dispute {code}: {title}")
    return disp

def update_dispute_status(dispute_id: int, new_status: str, actor_id: int = 1):
    """Transitions dispute status through Slide 15 lifecycle."""
    db_updated = False
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("UPDATE dispute SET status = %s WHERE dispute_id = %s RETURNING dispute_id", (new_status, dispute_id))
            row = cur.fetchone()
            conn.close()
            if row:
                db_updated = True
                log_audit(actor_id, "UPDATE_DISPUTE_STATUS", "DISPUTE", dispute_id, f"Changed status to {new_status}")
    except Exception:
        pass

    for d in MEM_DISPUTES:
        if d["dispute_id"] == dispute_id:
            d["status"] = new_status
            if not db_updated:
                log_audit(actor_id, "UPDATE_DISPUTE_STATUS", "DISPUTE", dispute_id, f"Changed status to {new_status}")
            return d

    if db_updated:
        return get_dispute_by_id(dispute_id)
    return None

def assign_mediator(dispute_id: int, mediator_id: int, admin_id: int = 4):
    """Assigns mediator to case (FR8, Slide 22 Step 5)."""
    mediator = find_user_by_id(mediator_id)
    mediator_name = mediator["name"] if mediator else "Case Mediator"
    db_updated = False

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE dispute SET mediator_id = %s, status = 'UNDER REVIEW' WHERE dispute_id = %s RETURNING code",
                (mediator_id, dispute_id),
            )
            row = cur.fetchone()
            conn.close()
            if row:
                db_updated = True
                log_audit(admin_id, "ASSIGN_MEDIATOR", "DISPUTE", dispute_id, f"Assigned {mediator_name} to case {row.get('code')}")
    except Exception:
        pass

    for d in MEM_DISPUTES:
        if d["dispute_id"] == dispute_id:
            d["mediator_id"] = mediator_id
            d["mediator_name"] = mediator_name
            d["status"] = "UNDER REVIEW"
            if not db_updated:
                log_audit(admin_id, "ASSIGN_MEDIATOR", "DISPUTE", dispute_id, f"Assigned {mediator_name} to case {d.get('code')}")
            return d

    if db_updated:
        return get_dispute_by_id(dispute_id)
    return None

def resolve_dispute(dispute_id: int, outcome: str, mediator_id: int = 3):
    """Records final mediator resolution and closes case (FR10, Slide 15 & 22 Step 7)."""
    resolved_time = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    db_updated = False
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE dispute 
                SET status = 'RESOLVED', outcome = %s, resolved_at = %s 
                WHERE dispute_id = %s
                RETURNING code
            """, (outcome, resolved_time, dispute_id))
            row = cur.fetchone()
            conn.close()
            if row:
                db_updated = True
                log_audit(mediator_id, "RESOLVE_DISPUTE", "DISPUTE", dispute_id, f"Resolved case {row.get('code')}: {outcome[:60]}...")
    except Exception:
        pass

    for d in MEM_DISPUTES:
        if d["dispute_id"] == dispute_id:
            d["status"] = "RESOLVED"
            d["outcome"] = outcome
            d["resolved_at"] = resolved_time
            if not db_updated:
                log_audit(mediator_id, "RESOLVE_DISPUTE", "DISPUTE", dispute_id, f"Resolved case {d.get('code')}: {outcome[:60]}...")
            return d

    if db_updated:
        return get_dispute_by_id(dispute_id)
    return None

# --- Evidence (FR5, FR6, Slide 13 Integrity SHA-256) ---

def get_evidence(dispute_id: int = None, user_id: int = None, role: str = None):
    """Returns list of evidence items filtered by dispute or user ownership."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cols = "e.evidence_id, e.code, e.dispute_id, e.uploaded_by, e.type, e.file_name, e.file_key, e.sha256, e.note, e.status, e.mime_type, e.uploaded_at, u.name as uploader_name"
            if dispute_id:
                cur.execute(f"""
                    SELECT {cols}
                    FROM evidence e
                    LEFT JOIN users u ON e.uploaded_by = u.user_id
                    WHERE e.dispute_id = %s 
                    ORDER BY e.evidence_id DESC
                """, (dispute_id,))
            elif user_id and role == "Tenant":
                cur.execute(f"""
                    SELECT DISTINCT {cols}
                    FROM evidence e
                    LEFT JOIN users u ON e.uploaded_by = u.user_id
                    LEFT JOIN dispute d ON e.dispute_id = d.dispute_id
                    LEFT JOIN agreement a ON d.agreement_id = a.agreement_id
                    WHERE e.uploaded_by = %s OR d.raised_by = %s OR a.tenant_id = %s
                    ORDER BY e.evidence_id DESC
                """, (user_id, user_id, user_id))
            elif user_id and role == "Landlord":
                cur.execute(f"""
                    SELECT DISTINCT {cols}
                    FROM evidence e
                    LEFT JOIN users u ON e.uploaded_by = u.user_id
                    LEFT JOIN dispute d ON e.dispute_id = d.dispute_id
                    LEFT JOIN agreement a ON d.agreement_id = a.agreement_id
                    WHERE e.uploaded_by = %s OR a.landlord_id = %s
                    ORDER BY e.evidence_id DESC
                """, (user_id, user_id))
            else:
                cur.execute(f"""
                    SELECT {cols}
                    FROM evidence e
                    LEFT JOIN users u ON e.uploaded_by = u.user_id
                    ORDER BY e.evidence_id DESC
                """)
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            return rows
    except Exception:
        pass

    if dispute_id:
        return [dict(e) for e in MEM_EVIDENCE if e["dispute_id"] == dispute_id]

    results = []
    for e in MEM_EVIDENCE:
        d = next((disp for disp in MEM_DISPUTES if disp.get("dispute_id") == e.get("dispute_id")), None)
        agr = next((a for a in MEM_AGREEMENTS if a.get("agreement_id") == d.get("agreement_id")), None) if d else None
        tenant_id = agr.get("tenant_id") if agr else None
        landlord_id = agr.get("landlord_id") if agr else None

        if user_id and role == "Tenant":
            if e.get("uploaded_by") != user_id and (not d or d.get("raised_by") != user_id) and tenant_id != user_id:
                continue
        elif user_id and role == "Landlord":
            if e.get("uploaded_by") != user_id and landlord_id != user_id:
                continue
        # Admin or Mediator sees all
        results.append(dict(e))
    return results

def add_evidence(dispute_id: int, uploaded_by_id: int, ev_type: str, file_name: str, file_bytes: bytes, note: str = "", mime_type: str = ""):
    """Stores evidence with SHA-256 checksum, metadata, and persistent binary content (FR5)."""
    sha256 = calculate_sha256(file_bytes)
    user = find_user_by_id(uploaded_by_id)
    user_name = user["name"] if user else "Participant"
    resolved_mime = mime_type or mimetypes.guess_type(file_name)[0] or "application/octet-stream"

    db_id = None
    code = None
    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(evidence_id), 0) + 1 as next_id FROM evidence")
            next_num = cur.fetchone()["next_id"]
            code = f"EV-{next_num:03d}"
            cur.execute("""
                INSERT INTO evidence (code, dispute_id, uploaded_by, type, file_name, file_key, sha256, note, status, file_data, mime_type)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'Verified', %s, %s)
                RETURNING evidence_id, code
            """, (code, dispute_id, uploaded_by_id, ev_type, file_name, file_name, sha256, note, psycopg2.Binary(file_bytes), resolved_mime))
            row = cur.fetchone()
            if row:
                db_id = row["evidence_id"]
                code = row["code"]
            conn.close()
            log_audit(uploaded_by_id, "UPLOAD_EVIDENCE", "EVIDENCE", db_id or next_num, f"Uploaded {ev_type} evidence: {file_name} (SHA-256: {sha256[:8]}...)")
    except Exception as e:
        print(f"[LeaseGuard DB] add_evidence DB insert note: {e}")

    new_id = db_id or (len(MEM_EVIDENCE) + 1)
    if not code:
        code = f"EV-{new_id:03d}"

    ev = {
        "evidence_id": new_id,
        "code": code,
        "dispute_id": dispute_id,
        "uploaded_by": uploaded_by_id,
        "uploader_name": user_name,
        "type": ev_type,
        "file_name": file_name,
        "file_key": file_name,
        "sha256": sha256,
        "note": note,
        "mime_type": resolved_mime,
        "status": "Verified",
        "uploaded_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    }
    MEM_EVIDENCE.insert(0, ev)
    return ev


def get_evidence_file(filename: str):
    """Retrieves persisted evidence binary content & mime type from PostgreSQL."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("""
                SELECT file_data, mime_type
                FROM evidence
                WHERE (file_name = %s OR file_key = %s) AND file_data IS NOT NULL
                ORDER BY evidence_id DESC
                LIMIT 1
            """, (filename, filename))
            row = cur.fetchone()
            conn.close()
            if row and row.get("file_data") is not None:
                return bytes(row["file_data"]), row.get("mime_type") or mimetypes.guess_type(filename)[0] or "application/octet-stream"
    except Exception:
        pass
    return None, None

# --- Case Messaging (FR7) ---

def get_messages(dispute_id: int):
    """Retrieves all chat messages for a dispute."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("""
                SELECT m.*, u.name as sender_name, u.role as sender_role 
                FROM message m
                JOIN users u ON m.sender_id = u.user_id
                WHERE m.dispute_id = %s
                ORDER BY m.sent_at ASC
            """, (dispute_id,))
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            return rows
    except Exception:
        pass

    return [dict(m) for m in MEM_MESSAGES if m["dispute_id"] == dispute_id]

def send_message(dispute_id: int, sender_id: int, body: str):
    """Records a new message in case thread."""
    new_id = len(MEM_MESSAGES) + 1
    user = find_user_by_id(sender_id)
    db_saved = False

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO message (dispute_id, sender_id, body)
                VALUES (%s, %s, %s)
                RETURNING message_id, sent_at
            """, (dispute_id, sender_id, body))
            row = cur.fetchone()
            conn.close()
            if row:
                new_id = row["message_id"]
                db_saved = True
            log_audit(sender_id, "SEND_MESSAGE", "DISPUTE", dispute_id, f"Sent message in dispute #{dispute_id}")
    except Exception:
        pass

    msg = {
        "message_id": new_id,
        "dispute_id": dispute_id,
        "sender_id": sender_id,
        "sender_name": user["name"] if user else "User",
        "sender_role": user["role"] if user else "Participant",
        "body": body,
        "sent_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    }
    MEM_MESSAGES.append(msg)
    if not db_saved:
        log_audit(sender_id, "SEND_MESSAGE", "DISPUTE", dispute_id, f"Sent message in dispute #{dispute_id}")
    return msg


def get_agreement_messages(agreement_id: int):
    """Retrieves all chat messages scoped to a rental agreement."""
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("""
                SELECT m.*, u.name as sender_name, u.role as sender_role
                FROM agreement_message m
                JOIN users u ON m.sender_id = u.user_id
                WHERE m.agreement_id = %s
                ORDER BY m.sent_at ASC
            """, (agreement_id,))
            rows = [dict(r) for r in cur.fetchall()]
            conn.close()
            return rows
    except Exception:
        pass

    return [dict(m) for m in MEM_AGR_MESSAGES if m["agreement_id"] == agreement_id]


def send_agreement_message(agreement_id: int, sender_id: int, body: str):
    """Records a new message in an agreement channel."""
    new_id = len(MEM_AGR_MESSAGES) + 1
    user = find_user_by_id(sender_id)
    db_saved = False

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO agreement_message (agreement_id, sender_id, body)
                VALUES (%s, %s, %s)
                RETURNING message_id, sent_at
            """, (agreement_id, sender_id, body))
            row = cur.fetchone()
            conn.close()
            if row:
                new_id = row["message_id"]
                db_saved = True
            log_audit(sender_id, "SEND_AGREEMENT_MESSAGE", "AGREEMENT", agreement_id, f"Sent message in agreement #{agreement_id}")
    except Exception as e:
        print(f"[LeaseGuard DB] send_agreement_message note: {e}")

    msg = {
        "message_id": new_id,
        "agreement_id": agreement_id,
        "sender_id": sender_id,
        "sender_name": user["name"] if user else "User",
        "sender_role": user["role"] if user else "Participant",
        "body": body,
        "sent_at": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    }
    MEM_AGR_MESSAGES.append(msg)
    if not db_saved:
        log_audit(sender_id, "SEND_AGREEMENT_MESSAGE", "AGREEMENT", agreement_id, f"Sent message in agreement #{agreement_id}")
    return msg

# --- Timeline Compilation (FR8, Slide 14 & 20) ---

def get_case_timeline(dispute_id: int):
    """Merges all case milestones: creation, evidence, messages, status changes into single stream."""
    dispute = get_dispute_by_id(dispute_id)
    if not dispute:
        return []

    events = []
    # 1. Creation
    try:
        amt = float(dispute.get("amount") or 0.0)
    except Exception:
        amt = 0.0

    events.append({
        "type": "STATUS_CHANGE",
        "title": "Dispute Case Opened",
        "actor": dispute.get("raised_by_name", "Tenant"),
        "role": "Tenant",
        "timestamp": str(dispute.get("created_at") or ""),
        "detail": f"Case opened with claim of INR {amt:,.0f} under category '{dispute.get('category')}'"
    })

    # 2. Evidence uploads
    for ev in get_evidence(dispute.get("dispute_id", dispute_id)):
        sha = str(ev.get("sha256") or "")
        events.append({
            "type": "EVIDENCE_UPLOAD",
            "title": f"Evidence Uploaded: {ev['file_name']}",
            "actor": ev.get("uploader_name", "Participant"),
            "role": ev.get("type"),
            "timestamp": str(ev.get("uploaded_at") or ""),
            "detail": f"Category: {ev['type']} • SHA-256: {sha[:16]}... • Note: {ev.get('note', '')}"
        })

    # 3. Messages
    for msg in get_messages(dispute.get("dispute_id", dispute_id)):
        events.append({
            "type": "MESSAGE",
            "title": f"Case Message from {msg.get('sender_name')}",
            "actor": msg.get("sender_name"),
            "role": msg.get("sender_role"),
            "timestamp": str(msg.get("sent_at") or ""),
            "detail": msg.get("body")
        })

    # 4. Resolution if resolved
    if dispute.get("status") == "RESOLVED" and dispute.get("resolved_at"):
        events.append({
            "type": "RESOLUTION",
            "title": "Case Resolved by Mediator",
            "actor": dispute.get("mediator_name", "Mediator"),
            "role": "Mediator",
            "timestamp": str(dispute.get("resolved_at") or ""),
            "detail": dispute.get("outcome")
        })

    events.sort(key=lambda x: str(x.get("timestamp") or ""))
    return events

# --- ML Results & Human-in-the-Loop Review (FR9, Slide 16) ---

def get_ml_results(dispute_id: int):
    """Fetches ML predictions and review statuses for dispute."""
    return [dict(r) for r in MEM_ML_RESULTS if r["dispute_id"] == dispute_id]

def get_ml_result_by_id(result_id: int):
    """Fetches a single ML result record by ID."""
    for r in MEM_ML_RESULTS:
        if r["result_id"] == result_id:
            return dict(r)
    return None

def record_ml_analysis(dispute_id: int, clause_id, label: str, score: float, matched_clause_title: str,
                       recommendation: str, risk_level: str = "Medium", confidence: float = None, extra_meta: dict = None):
    """Saves AI pipeline recommendation."""
    new_id = len(MEM_ML_RESULTS) + 1
    conf_val = round(float(confidence), 1) if confidence is not None else round(float(score) * 100, 1)
    res = {
        "result_id": new_id,
        "dispute_id": dispute_id,
        "clause_id": clause_id,
        "label": label,
        "score": float(score),
        "confidence": conf_val,
        "matched_clause_title": matched_clause_title,
        "recommendation": recommendation,
        "risk_level": risk_level,
        "review_status": "Pending",
        "reviewed_by": None,
        "review_notes": ""
    }
    if extra_meta:
        res.update(extra_meta)
    MEM_ML_RESULTS.append(res)
    return res

def review_ml_result(result_id: int, review_status: str, mediator_id: int, review_notes: str = ""):
    """Human-in-the-loop: Mediator accepts or rejects ML decision (Slide 16)."""
    for r in MEM_ML_RESULTS:
        if r["result_id"] == result_id:
            r["review_status"] = review_status
            r["reviewed_by"] = mediator_id
            r["review_notes"] = review_notes
            log_audit(mediator_id, "REVIEW_ML_SUGGESTION", "ML_RESULT", result_id, f"Mediator {review_status} ML suggestion for {r['label']}")
            return r
    return None

# --- Audit Logging (FR12, Slide 13 & 19) ---

def log_audit(user_id: int, action: str, entity_type: str, entity_id: int, details: str = ""):
    """Appends immutable entry to system audit trail."""
    new_id = len(MEM_AUDIT_LOGS) + 1
    user = find_user_by_id(user_id)
    entry = {
        "log_id": new_id,
        "user_id": user_id,
        "user_name": user["name"] if user else f"User #{user_id}",
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "details": details,
        "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    }
    MEM_AUDIT_LOGS.insert(0, entry)

    try:
        conn = get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO audit_log (user_id, action, entity_type, entity_id, details)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, action, entity_type, entity_id, details))
            conn.close()
    except Exception:
        pass

def get_audit_logs(limit: int = 50):
    """Returns recent audit logs."""
    return MEM_AUDIT_LOGS[:limit]
