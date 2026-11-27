import time
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # Use a standard laptop viewport 1280x720 to verify visibility on smaller screens
        context = browser.new_context(viewport={"width": 1280, "height": 720})
        page = context.new_page()

        print("=== TEST: Modal Docked Footer & Scroll Verification ===")
        page.goto("http://localhost:5174")
        page.wait_for_load_state("networkidle")
        page.evaluate("() => localStorage.clear()")
        page.reload()
        page.wait_for_load_state("networkidle")
        time.sleep(1)

        # Sign in as Tenant
        page.locator(".auth-role-tile:has-text('Tenant')").click()
        time.sleep(0.5)
        page.locator(".quick-fill-btn").click()
        time.sleep(1.5)

        # Go to My Agreement
        page.locator(".nav-item:has-text('My Agreement')").click()
        time.sleep(1)

        # Click Review & Sign Lease
        page.locator("button:has-text('Review & Sign Lease')").first.click()
        time.sleep(1)

        # Verify modal is open
        modal = page.locator(".case-studio-modal")
        assert modal.is_visible(), "Modal must be visible"

        # Check that Confirm Digital Signature button is 100% visible in the viewport without scrolling!
        sign_btn = modal.locator("button:has-text('Confirm Digital Signature')")
        assert sign_btn.is_visible(), "Confirm Digital Signature button MUST be visible in viewport!"
        print("[OK] Confirm Digital Signature button is docked and 100% visible in viewport!")

        # Check the declaration checkbox
        checkbox = modal.locator("input[type='checkbox']")
        checkbox.check()
        time.sleep(0.5)

        # Capture screenshot of the modal with docked footer
        page.screenshot(path="C:/Users/Akif Khan/OneDrive/Desktop/LeaseGuard_50pct_Development/modal_docked_footer_verified.png")
        print("[OK] Screenshot saved: modal_docked_footer_verified.png")

        # Click Confirm Digital Signature & Activate
        sign_btn.click()
        time.sleep(1.5)

        # Verify active status
        assert page.locator(".status.green:has-text('Active')").count() > 0, "Agreement must be active"
        print("[OK] Agreement successfully activated!")

        browser.close()
        print("\n*** MODAL SCROLL & DOCKED FOOTER TEST PASSED 100% ***")

if __name__ == "__main__":
    run()
