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

        print("=== TEST 1: Tenant Login & Case Studio ===")
        # Click Tenant role tile
        page.locator(".auth-role-tile:has-text('Tenant')").click()
        time.sleep(0.5)
        # Click Quick Sign In
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Check top walkthrough bar is completely gone
        assert page.locator(".demo-walkthrough-bar").count() == 0, "Walkthrough bar MUST be completely removed from main app"
        print("[OK] Top walkthrough bar is completely removed!")

        # Navigate to Disputes page
        page.locator(".nav-item:has-text('Disputes')").click()
        time.sleep(1)

        # Open DSP-006
        page.locator("text=DSP-006").first.click()
        time.sleep(1)

        # Verify tabs inside CaseStudioModal for Tenant
        modal = page.locator(".case-studio-modal")
        assert modal.is_visible(), "Modal should be open"
        
        # Verify ML tab does NOT exist for Tenant
        ml_tabs = modal.locator("button:has-text('ML Decision Support')").count()
        print("Tenant ML tabs count:", ml_tabs)
        assert ml_tabs == 0, "Tenant must NOT have access to ML Decision Support"
        
        # Verify Arbitrate tab does NOT exist for Tenant when status is UNDER REVIEW
        resolve_tabs = modal.locator("button:has-text('Arbitrate & Resolve')").count()
        print("Tenant Arbitrate & Resolve tabs count:", resolve_tabs)
        assert resolve_tabs == 0, "Tenant must NOT have access to Arbitrate & Resolve"

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_tenant_dsp006.png")
        print("[OK] Tenant view verified and screenshot saved!")

        # Close modal
        page.locator(".auth-modal-close").click()
        time.sleep(0.5)

        # Sign out via sidebar logout button
        page.locator(".logout-button").click()
        time.sleep(1)

        print("\n=== TEST 2: Landlord Login & Case Studio ===")
        # Click Landlord role tile
        page.locator(".auth-role-tile:has-text('Landlord')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Check top walkthrough bar is gone
        assert page.locator(".demo-walkthrough-bar").count() == 0, "Walkthrough bar MUST be completely removed"

        # Navigate to Disputes
        page.locator(".nav-item:has-text('Disputes')").click()
        time.sleep(1)

        # Open DSP-006
        page.locator("text=DSP-006").first.click()
        time.sleep(1)

        # Verify Landlord cannot see ML or Arbitrate tabs
        modal = page.locator(".case-studio-modal")
        ml_tabs_landlord = modal.locator("button:has-text('ML Decision Support')").count()
        resolve_tabs_landlord = modal.locator("button:has-text('Arbitrate & Resolve')").count()
        print("Landlord ML tabs count:", ml_tabs_landlord)
        print("Landlord Arbitrate tabs count:", resolve_tabs_landlord)
        assert ml_tabs_landlord == 0, "Landlord must NOT see ML Decision Support"
        assert resolve_tabs_landlord == 0, "Landlord must NOT see Arbitrate & Resolve"

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_landlord_dsp006.png")
        print("[OK] Landlord view verified and screenshot saved!")

        # Close modal
        page.locator(".auth-modal-close").click()
        time.sleep(0.5)

        # Sign out via sidebar logout button
        page.locator(".logout-button").click()
        time.sleep(1)

        print("\n=== TEST 3: Mediator Login & Case Studio ===")
        # Click Mediator role tile
        page.locator(".auth-role-tile:has-text('Mediator')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Navigate to Case Review (Disputes for Mediator)
        page.locator(".nav-item:has-text('Case Review')").click()
        time.sleep(1)

        # Open DSP-006
        page.locator("text=DSP-006").first.click()
        time.sleep(1)

        # Verify Mediator CAN see ML and Arbitrate tabs!
        modal = page.locator(".case-studio-modal")
        ml_tabs_med = modal.locator("button:has-text('ML Decision Support')").count()
        resolve_tabs_med = modal.locator("button:has-text('Arbitrate & Resolve')").count()
        print("Mediator ML tabs count:", ml_tabs_med)
        print("Mediator Arbitrate tabs count:", resolve_tabs_med)
        assert ml_tabs_med == 1, "Mediator MUST see ML Decision Support"
        assert resolve_tabs_med == 1, "Mediator MUST see Arbitrate & Resolve"

        # Click ML Decision Support
        modal.locator("button:has-text('ML Decision Support')").click()
        time.sleep(0.5)
        # Click Run AI Case Analysis
        modal.locator("button:has-text('Run AI Case Analysis')").click()
        time.sleep(1.5)
        assert modal.locator("text=Predicted Issue Category").is_visible(), "AI result must be visible"
        print("[OK] Mediator successfully ran AI Case Analysis!")

        # Click Arbitrate & Resolve tab
        modal.locator("button:has-text('Arbitrate & Resolve')").click()
        time.sleep(0.5)
        assert modal.locator("text=Record Binding Mediation Settlement").is_visible(), "Settlement form must be visible"
        print("[OK] Mediator settlement form is visible and active!")

        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/test_mediator_dsp006.png")
        print("[OK] Mediator view verified and screenshot saved!")

        browser.close()
        print("\n*** ALL TESTS PASSED WITH 100% SUCCESS! ***")

if __name__ == "__main__":
    run()
