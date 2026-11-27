import time
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        print("=== INITIALIZE: Clear localStorage and go to Auth ===")
        page.goto("http://localhost:5174")
        page.wait_for_load_state("networkidle")
        page.evaluate("() => localStorage.clear()")
        page.reload()
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        print("\n=== ACT 1: Landlord Drafts New Tenancy Agreement ===")
        # Sign in as Landlord
        page.locator(".auth-role-tile:has-text('Landlord')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Go to Agreements page
        page.locator(".nav-item:has-text('Agreements')").click()
        time.sleep(1)

        # Click Draft New Agreement
        page.locator("button:has-text('+ Draft New Agreement')").click()
        time.sleep(0.5)

        # Fill property address, rent, deposit
        prop_input = page.locator("input[placeholder*='Skyline Residency']")
        prop_input.fill("Prestige Falcon Tower, Flat 804, Whitefield, Bengaluru")
        
        rent_input = page.locator("input[type='number']").nth(0)
        rent_input.fill("28000")

        dep_input = page.locator("input[type='number']").nth(1)
        dep_input.fill("84000")

        # Click Save & Issue Agreement
        page.locator("button:has-text('Save & Issue Agreement')").click()
        time.sleep(1.5)

        # Verify agreement appears with status Pending Tenant Review
        assert page.locator("text=Pending Tenant Review").count() > 0, "Agreement must have status Pending Tenant Review"
        print("[OK] Landlord successfully drafted agreement! Status: Pending Tenant Review")

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_landlord_drafted_agreement.png")
        print("[OK] Screenshot saved: test_landlord_drafted_agreement.png")

        # Landlord signs out
        page.locator(".logout-button").click()
        time.sleep(1)

        print("\n=== ACT 2: Tenant Reviews & Digitally Signs Agreement ===")
        # Sign in as Tenant
        page.locator(".auth-role-tile:has-text('Tenant')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Go to My Rental Agreement
        page.locator(".nav-item:has-text('My Agreement')").click()
        time.sleep(1)

        # Check action banner is visible
        assert page.locator("text=Review & Sign Tenancy Agreement").count() > 0, "Action banner for Tenant review must be visible"
        print("[OK] Action banner is visible for Tenant review!")

        # Click Review & Sign Lease button
        page.locator("button:has-text('Review & Sign Lease')").first.click()
        time.sleep(0.5)

        # Verify modal opens showing rent and deposit
        assert page.locator(".case-studio-modal h3:has-text('Review & Sign Tenancy Agreement')").is_visible(), "Signature modal must be visible"
        assert page.locator(".case-studio-modal b:has-text('₹28,000')").first.is_visible(), "Monthly rent of ₹28,000 must be shown"
        assert page.locator(".case-studio-modal b:has-text('₹84,000')").first.is_visible(), "Deposit of ₹84,000 must be shown"
        print("[OK] Modal shows agreed Rent INR 28,000 and Deposit INR 84,000!")

        # Check the consent checkbox
        page.locator("input[type='checkbox']").check()
        time.sleep(0.3)

        # Click Confirm Digital Signature & Activate
        page.locator("button:has-text('Confirm Digital Signature & Activate')").click()
        time.sleep(1.5)

        # Verify status transitions to Active
        assert page.locator(".status.green:has-text('Active')").count() > 0, "Status must transition to Active after signing"
        print("[OK] Agreement successfully transitioned to Active! Escrow locked.")

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_tenant_signed_agreement.png")
        print("[OK] Screenshot saved: test_tenant_signed_agreement.png")

        browser.close()
        print("\n*** AGREEMENT CREATION & SIGNING LIFECYCLE VERIFIED 100% ***")

if __name__ == "__main__":
    run()
