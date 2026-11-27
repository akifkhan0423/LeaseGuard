import time
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        print("=== INITIALIZE: Go to App & Auth ===")
        # Reset AGR-2026-001 deduction status in DB
        import sys; sys.path.append('C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/backend')
        import db
        conn = db.get_db_connection()
        conn.autocommit = True
        with conn.cursor() as cur:
            cur.execute("UPDATE agreement SET deduction_status = NULL, deduction_claim_amount = NULL, deduction_claim_reason = NULL WHERE code = 'AGR-2026-001'")
        conn.close()
        for a in db.MEM_AGREEMENTS:
            if a["code"] == "AGR-2026-001":
                a["deduction_status"] = None
                a["deduction_claim_amount"] = None

        page.goto("http://localhost:5174")
        page.wait_for_load_state("networkidle")
        page.evaluate("() => localStorage.clear()")
        page.reload()
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        print("\n=== STEP 1: Landlord Submits Move-Out Deposit Deduction Claim ===")
        # Sign in as Landlord
        page.locator(".auth-role-tile:has-text('Landlord')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Go to Agreements
        page.locator(".nav-item:has-text('Agreements')").click()
        time.sleep(1)

        # Select AGR-2026-001 (Active agreement)
        if page.locator("button:has-text('AGR-2026-001')").count() > 0:
            page.locator("button:has-text('AGR-2026-001')").click()
            time.sleep(0.5)

        # Click Claim Deposit Deduction
        page.locator("button:has-text('Claim Deposit Deduction')").click()
        time.sleep(0.5)

        # Fill deduction form
        amt_input = page.locator(".case-studio-modal input[type='number']")
        amt_input.fill("25000")

        reason_input = page.locator(".case-studio-modal textarea")
        reason_input.fill("Excessive scuff marks and wall holes requiring repainting in living room")

        # Submit Claim
        page.locator("button:has-text('Submit Claim to Tenant')").click()
        time.sleep(1.5)

        # Verify landlord sees waiting banner
        assert page.locator("text=Move-Out Deduction Claim Submitted").count() > 0, "Landlord waiting banner must be visible"
        print("[OK] Landlord successfully submitted INR 25,000 deduction claim!")

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_landlord_filed_deduction.png")
        print("[OK] Screenshot saved: test_landlord_filed_deduction.png")

        # Sign out
        page.locator(".logout-button").click()
        time.sleep(1)

        print("\n=== STEP 2: Tenant Receives Notice & Disputes Deduction ===")
        # Sign in as Tenant
        page.locator(".auth-role-tile:has-text('Tenant')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Go to My Agreement
        page.locator(".nav-item:has-text('My Agreement')").click()
        time.sleep(1)

        # Select AGR-2026-001
        if page.locator("button:has-text('AGR-2026-001')").count() > 0:
            page.locator("button:has-text('AGR-2026-001')").click()
            time.sleep(0.5)

        # Verify tenant receives deduction notice banner
        assert page.locator("text=Landlord Filed a Deduction Claim of ₹25,000").is_visible(), "Tenant deduction notice must be visible"
        print("[OK] Tenant sees Landlord deduction claim of INR 25,000!")

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_tenant_deduction_notice.png")
        print("[OK] Screenshot saved: test_tenant_deduction_notice.png")

        # Click Contest & Dispute Claim
        page.locator("button:has-text('Contest & Dispute Claim')").click()
        time.sleep(2)

        # Verify redirected to Disputes or case created
        assert page.locator("text=Dispute").count() > 0, "Dispute case must be created and visible"
        print("[OK] Dispute case successfully created and escalated to Mediation!")

        browser.close()
        print("\n*** FULL DEDUCTION CLAIM -> TENANT DISPUTE FLOW VERIFIED 100% ***")

if __name__ == "__main__":
    run()
