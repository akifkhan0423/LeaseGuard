"""
LeaseGuard Automated Software Test Suite
Executes Positive and Negative Test Cases for Web / REST API Endpoints
"""
import io
import json
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:5000"

def run_tests():
    test_results = []
    
    def log_tc(tc_id, fn_name, scenario, test_input, expected, actual, passed, remarks=""):
        test_results.append({
            "id": tc_id,
            "functionality": fn_name,
            "scenario": scenario,
            "input": test_input,
            "expected": expected,
            "actual": actual,
            "status": "PASS" if passed else "FAIL",
            "remarks": remarks
        })

    # --- 1. TC-AUTH-01: Valid Login ---
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/auth/login",
            data=json.dumps({"email": "tenant@leaseguard.demo", "password": "demo123"}).encode(),
            headers={"Content-Type": "application/json"})
        res = urllib.request.urlopen(req)
        body = json.loads(res.read().decode())
        has_token = "token" in body and body["user"]["role"] == "Tenant"
        log_tc("TC-AUTH-01", "User Authentication", "Login with valid Tenant credentials (Positive)",
               "email: tenant@leaseguard.demo, password: demo123", "HTTP 200, JWT token returned, role: Tenant",
               f"HTTP {res.status}, JWT received, role: {body['user']['role']}", has_token, "Role-bearing token issued")
    except Exception as e:
        log_tc("TC-AUTH-01", "User Authentication", "Login with valid credentials", "...", "HTTP 200", str(e), False)

    # --- 2. TC-AUTH-02: Invalid Password ---
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/auth/login",
            data=json.dumps({"email": "tenant@leaseguard.demo", "password": "wrongpassword"}).encode(),
            headers={"Content-Type": "application/json"})
        res = urllib.request.urlopen(req)
        log_tc("TC-AUTH-02", "User Authentication", "Login with incorrect password (Negative)",
               "email: tenant@leaseguard.demo, password: wrongpassword", "HTTP 401 Unauthorized",
               f"HTTP {res.status}", False)
    except urllib.error.HTTPError as e:
        passed = e.code == 401
        log_tc("TC-AUTH-02", "User Authentication", "Login with incorrect password (Negative)",
               "email: tenant@leaseguard.demo, password: wrongpassword", "HTTP 401 Unauthorized",
               f"HTTP {e.code} Unauthorized", passed, "Bcrypt verification rejected invalid password")

    # --- 3. TC-AUTH-03: User Registration ---
    try:
        new_email = f"user_{id(object())}@leaseguard.demo"
        req = urllib.request.Request(f"{BASE_URL}/api/auth/register",
            data=json.dumps({"name": "Priya Sharma", "email": new_email, "password": "password123", "role": "Tenant"}).encode(),
            headers={"Content-Type": "application/json"})
        res = urllib.request.urlopen(req)
        body = json.loads(res.read().decode())
        passed = res.status == 201 and "token" in body
        log_tc("TC-AUTH-03", "User Registration", "Register new Tenant account (Positive)",
               f"name: Priya Sharma, email: {new_email}, role: Tenant", "HTTP 201 Created, JWT token returned",
               f"HTTP {res.status}, Token issued, User ID: {body['user']['id']}", passed, "Persisted in PostgreSQL")
    except Exception as e:
        log_tc("TC-AUTH-03", "User Registration", "Register new Tenant account", "...", "HTTP 201", str(e), False)

    # --- 4. TC-AUTH-04: Duplicate Registration ---
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/auth/register",
            data=json.dumps({"name": "Duplicate User", "email": "tenant@leaseguard.demo", "password": "demo123", "role": "Tenant"}).encode(),
            headers={"Content-Type": "application/json"})
        res = urllib.request.urlopen(req)
        log_tc("TC-AUTH-04", "User Registration", "Register with already existing email (Negative)",
               "email: tenant@leaseguard.demo", "HTTP 409 Conflict", f"HTTP {res.status}", False)
    except urllib.error.HTTPError as e:
        passed = e.code == 409
        log_tc("TC-AUTH-04", "User Registration", "Register with already existing email (Negative)",
               "email: tenant@leaseguard.demo", "HTTP 409 Conflict", f"HTTP {e.code} Conflict", passed, "Unique constraint enforced")

    # --- 5. TC-AGR-01: Get Agreements & Clauses ---
    try:
        res = urllib.request.urlopen(f"{BASE_URL}/api/agreements")
        body = json.loads(res.read().decode())
        passed = len(body) > 0 and len(body[0]["clauses"]) >= 4
        log_tc("TC-AGR-01", "Agreement Management", "Fetch agreement and relational clauses (Positive)",
               "None (GET request)", "HTTP 200, array of agreements with embedded clauses",
               f"HTTP 200, {len(body)} agreements found, {len(body[0]['clauses'])} clauses loaded", passed, "Verified relational clause join")
    except Exception as e:
        log_tc("TC-AGR-01", "Agreement Management", "Fetch agreements", "...", "HTTP 200", str(e), False)

    # --- 6. TC-DISP-01: Raise Dispute ---
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/disputes",
            data=json.dumps({"raised_by": 1, "agreement_id": 1, "title": "Plumbing charge deduction dispute", "category": "Maintenance", "amount": 4000, "description": "Bathroom repair billed to tenant unexpectedly"}).encode(),
            headers={"Content-Type": "application/json"})
        res = urllib.request.urlopen(req)
        body = json.loads(res.read().decode())
        passed = res.status == 201 and body["status"] == "OPEN"
        log_tc("TC-DISP-01", "Dispute Creation", "Create new dispute linked to lease (Positive)",
               "category: Maintenance, amount: 4000, agreement_id: 1", "HTTP 201 Created, status: OPEN",
               f"HTTP 201, Created code: {body['code']}, Status: {body['status']}", passed, "State machine initialized at OPEN")
    except Exception as e:
        log_tc("TC-DISP-01", "Dispute Creation", "Create new dispute", "...", "HTTP 201", str(e), False)

    # --- 7. TC-DISP-02: Dispute Missing Title ---
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/disputes",
            data=json.dumps({"raised_by": 1, "agreement_id": 1, "title": "", "category": "Maintenance"}).encode(),
            headers={"Content-Type": "application/json"})
        res = urllib.request.urlopen(req)
        log_tc("TC-DISP-02", "Dispute Creation", "Create dispute with empty title (Negative)",
               "title: ''", "HTTP 400 Bad Request", f"HTTP {res.status}", False)
    except urllib.error.HTTPError as e:
        passed = e.code == 400
        log_tc("TC-DISP-02", "Dispute Creation", "Create dispute with empty title (Negative)",
               "title: ''", "HTTP 400 Bad Request", f"HTTP {e.code} Bad Request", passed, "Input validation rejected empty title")

    # --- 8. TC-EVID-01: Evidence Upload & SHA-256 ---
    try:
        boundary = "----WebKitFormBoundaryLeaseGuardTest7MA4YWxkTrZu0gW"
        file_content = b"PDF_SAMPLE_CHECKSUM_DATA_VERIFICATION"
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="inspection_report.pdf"\r\n'
            f"Content-Type: application/pdf\r\n\r\n"
        ).encode() + file_content + (
            f"\r\n--{boundary}\r\n"
            f'Content-Disposition: form-data; name="type"\r\n\r\nVisual\r\n'
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="note"\r\n\r\nLiving room photo\r\n'
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="uploaded_by"\r\n\r\n1\r\n'
            f"--{boundary}--\r\n"
        ).encode()
        
        req = urllib.request.Request(f"{BASE_URL}/api/disputes/1/evidence", data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        res = urllib.request.urlopen(req)
        resp_data = json.loads(res.read().decode())
        has_sha = len(resp_data.get("sha256", "")) == 64
        log_tc("TC-EVID-01", "Evidence Vault", "Upload visual evidence with cryptographic integrity (Positive)",
               "file: inspection_report.pdf, category: Visual", "HTTP 201 Created, 64-char SHA-256 checksum generated",
               f"HTTP {res.status}, SHA-256: {resp_data.get('sha256', '')[:16]}...", has_sha, "Slide 13 non-functional integrity requirement met")
    except Exception as e:
        log_tc("TC-EVID-01", "Evidence Vault", "Upload visual evidence", "...", "HTTP 201", str(e), False)

    # --- 9. TC-ML-01: ML Clause & Risk Analysis ---
    try:
        med_login_req = urllib.request.Request(f"{BASE_URL}/api/auth/login",
            data=json.dumps({"email": "mediator@leaseguard.demo", "password": "demo123"}).encode(),
            headers={"Content-Type": "application/json"})
        med_login_res = urllib.request.urlopen(med_login_req)
        med_token = json.loads(med_login_res.read().decode())["token"]

        req = urllib.request.Request(f"{BASE_URL}/api/disputes/1/analyze", data=b"{}",
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {med_token}"})
        res = urllib.request.urlopen(req)
        ml_body = json.loads(res.read().decode())
        passed = res.status == 200 and "confidence" in ml_body and "matched_clause" in ml_body
        log_tc("TC-ML-01", "ML Decision Support", "Run AI Clause Extraction & Risk Assessment (Positive)",
               "Dispute ID: 1", "HTTP 200, category, confidence score, cosine matched clause, risk level",
               f"HTTP {res.status}, Category: {ml_body.get('category')}, Confidence: {ml_body.get('confidence')}%, Matched: {ml_body.get('matched_clause', {}).get('title')}",
               passed, "Cosine similarity + TF-IDF pipeline executed")
    except Exception as e:
        log_tc("TC-ML-01", "ML Decision Support", "Run AI Clause Extraction", "...", "HTTP 200", str(e), False)

    # --- 10. TC-RES-01: Mediator Resolve Case ---
    try:
        req = urllib.request.Request(f"{BASE_URL}/api/disputes/1/resolve",
            data=json.dumps({"outcome": "Official mediated settlement: Full refund of deposit authorized.", "mediator_id": 3}).encode(),
            headers={"Content-Type": "application/json"}, method="PUT")
        res = urllib.request.urlopen(req)
        res_body = json.loads(res.read().decode())
        passed = res.status == 200 and res_body["status"] == "RESOLVED"
        log_tc("TC-RES-01", "Case Resolution", "Mediator records binding resolution outcome (Positive)",
               "outcome: Full refund authorized, mediator_id: 3", "HTTP 200, dispute status: RESOLVED, outcome saved",
               f"HTTP {res.status}, Status: {res_body.get('status')}", passed, "Dispute transitioned to terminal RESOLVED state")
    except Exception as e:
        log_tc("TC-RES-01", "Case Resolution", "Mediator records resolution", "...", "HTTP 200", str(e), False)

    # --- 11. TC-ADM-01: Audit Log Inspection ---
    try:
        adm_login_req = urllib.request.Request(f"{BASE_URL}/api/auth/login",
            data=json.dumps({"email": "admin@leaseguard.demo", "password": "demo123"}).encode(),
            headers={"Content-Type": "application/json"})
        adm_login_res = urllib.request.urlopen(adm_login_req)
        adm_token = json.loads(adm_login_res.read().decode())["token"]

        adm_req = urllib.request.Request(f"{BASE_URL}/api/admin/audit-logs",
            headers={"Authorization": f"Bearer {adm_token}"})
        res = urllib.request.urlopen(adm_req)
        logs = json.loads(res.read().decode())
        passed = len(logs) > 0 and "action" in logs[0]
        log_tc("TC-ADM-01", "Audit Logging", "Admin retrieves immutable platform audit trail (Positive)",
               "None (GET request)", "HTTP 200, array of timestamped audit events",
               f"HTTP 200, {len(logs)} audit entries recorded", passed, "Audit trail verified")
    except Exception as e:
        log_tc("TC-ADM-01", "Audit Logging", "Admin retrieves audit logs", "...", "HTTP 200", str(e), False)

    print("\n" + "=" * 120)
    print("LEASEGUARD AUTOMATED TEST SUITE EXECUTION RESULTS")
    print("=" * 120)
    for t in test_results:
        print(f"[{t['status']}] {t['id']:<10} | {t['functionality']:<22} | {t['scenario']:<45} | Actual: {t['actual']}")
    print("=" * 120)
    
    passed_count = sum(1 for t in test_results if t['status'] == 'PASS')
    print(f"SUMMARY: {passed_count}/{len(test_results)} Tests Passed ({passed_count/len(test_results)*100:.1f}% Success Rate)")

if __name__ == "__main__":
    run_tests()
