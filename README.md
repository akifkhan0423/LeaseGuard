# LeaseGuard — Cloud-Based Rental Agreement Lifecycle & Dispute Mediation Platform

**Live Application:** https://leaseguard-platform.onrender.com  
**GitHub Repository:** https://github.com/akifkhan0423/LeaseGuard

LeaseGuard is a full-stack, mobile-responsive platform for rental agreement lifecycle management, cryptographic SHA-256 evidence verification, and human-led Online Dispute Resolution (ODR) with ML Decision Support.

---

## Core Features
- **Role-Based Portals & Strict RBAC**: Dedicated workflows for **Tenant**, **Landlord**, **Mediator**, and **Admin**, enforced via signed JWTs and backend role checks.
- **Agreement Lifecycle & Escrow Claims**: Landlords draft leases with structured clauses and file move-out deposit deduction claims; Tenants review, digitally accept agreements, and accept or contest deductions.
- **4-Stage Dispute Resolution Workflow**: Tracks disputes across `OPEN` → `EVIDENCE COLLECTION` → `UNDER REVIEW` → `RESOLVED` with unified chronological timelines and binding settlement records.
- **Tamper-Evident Evidence Vault**: Categorizes uploads (`Agreement`, `Financial`, `Visual`, `Temporal`, `Communication`), computes SHA-256 checksums, and persists evidence binaries in PostgreSQL (`BYTEA`) for cloud durability.
- **Ownership-Scoped Secure Messaging**: Isolated lease and dispute communication channels strictly scoped to each user's agreements and cases.
- **ML Decision Support (Mediator-Only)**: `TF-IDF` + `LogisticRegression` classification and clause cosine similarity with confidence thresholds (`Insufficient Confidence – Manual Review Required`), multi-factor risk assessment (`Undetermined`, `Low`, `Medium`, `High`), evidence-aware recommendations, and human-in-the-loop review gating.
- **Admin Governance Console**: Audit log stream, registered user roster, platform stats, and mediator assignment.
- **Desktop & Mobile Responsive UI**: Adaptive drawer navigation, touch-friendly controls, scrollable tables, and responsive modals across desktop, Android, and iOS viewports.

---

## Technology Stack
- **Frontend**: React 19, Vite, CSS3 (Responsive Grid/Flexbox)
- **Backend**: Python 3.11, Flask 3, Gunicorn, Flask-CORS
- **Authentication & Security**: PyJWT (`HS256`), `bcrypt` password hashing, SHA-256 file integrity
- **Database**: PostgreSQL (`users`, `agreement`, `clause`, `dispute`, `evidence`, `message`, `agreement_message`, `ml_result`, `audit_log`) with in-memory demo fallback
- **ML / NLP Pipeline**: `scikit-learn` (`TfidfVectorizer`, `LogisticRegression`, `cosine_similarity`)

---

## Project Structure
```text
├── backend/
│   ├── app.py                  # Flask REST API, RBAC, SPA static serving
│   ├── db.py                   # PostgreSQL repository, DDL, SHA-256 & BYTEA storage
│   ├── ml_support.py           # Validation, ML classification, clause matching, risk engine
│   ├── evaluate_models.py      # 5-fold stratified CV benchmark
│   ├── test_ml_and_validation.py
│   ├── test_suite.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── App.jsx             # Role portals, Case Studio, Admin, Evidence, Messaging
│       ├── AuthPage.jsx        # Sign In / Sign Up portal
│       ├── App.css
│       ├── Auth.css
│       └── FullApp.css
├── LeaseGuard_Tenancy_Dispute_Dataset.csv
├── render.yaml                 # Render full-stack Blueprint (Flask + React + PostgreSQL)
├── Procfile
└── README.md
```

---

## Local Setup & Development

### 1. Configure Environment
Copy `backend/.env.example` to `backend/.env` and set your PostgreSQL password or `DATABASE_URL`:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=leaseguard_db
DB_USER=postgres
DB_PASSWORD=your_actual_postgres_password
JWT_SECRET=replace_with_a_strong_random_secret
```
*(If PostgreSQL is not configured locally, LeaseGuard automatically falls back to an in-memory demo store.)*

### 2. Run Backend
```powershell
cd backend
python -m pip install -r requirements.txt
python app.py
```
Backend runs at `http://127.0.0.1:5000`.

### 3. Run Frontend
```powershell
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

---

## Production Deployment (Render + Neon PostgreSQL)
This repository includes a `render.yaml` Blueprint for continuous production deployment:
1. A non-expiring **Neon PostgreSQL** database (`leaseguard-db`, free plan) connected via the `DATABASE_URL` environment variable in Render.
2. A **Render Web Service** (`leaseguard-platform`, free plan) that builds `frontend/dist`, serves the React SPA and Flask REST API from a single origin via `gunicorn`, and auto-redeploys on every push to GitHub.

---

## Demo Accounts (Pre-Seeded)
- **Tenant**: `tenant@leaseguard.demo` / `demo123`
- **Landlord**: `landlord@leaseguard.demo` / `demo123`
- **Mediator**: `mediator@leaseguard.demo` / `demo123`
- **Admin**: `admin@leaseguard.demo` / `demo123`

---

## Running Tests
```powershell
python backend/test_ml_and_validation.py
```
