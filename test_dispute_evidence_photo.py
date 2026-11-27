import time, re
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print("[TEST] Navigating to http://localhost:5174...")
        page.goto("http://localhost:5174", wait_until="networkidle")
        page.wait_for_timeout(1000)

        # Log in as Mediator if login modal is present
        med_btn = page.get_by_role("button", name="Mediator")
        if med_btn.count() > 0:
            print("[TEST] Clicking Mediator role button...")
            med_btn.click()
            page.wait_for_timeout(500)
            print("[TEST] Clicking Quick Sign In...")
            page.get_by_role("button", name="Quick Sign In").click()
            page.wait_for_timeout(2000)

        # Click Case Review / Disputes in sidebar
        print("[TEST] Clicking Case Review / Disputes nav-item...")
        page.locator(".nav-item").filter(has_text=re.compile(r"Case Review|Disputes")).first.click()
        page.wait_for_timeout(1500)

        # Click DSP-009 to open Case Studio
        print("[TEST] Opening Case Studio for DSP-009...")
        dsp9_elem = page.locator("text=DSP-009").first
        assert dsp9_elem.count() > 0, "DSP-009 not found on page!"
        dsp9_elem.click()
        page.wait_for_selector(".case-studio-modal", timeout=5000)
        page.wait_for_timeout(1000)
        print("[TEST] Case Studio modal opened successfully!")

        # Click on Evidence & Photos tab
        evidence_tab = page.locator(".studio-tab").filter(has_text="Evidence & Photos")
        print("[TEST] Clicking Evidence & Photos tab...")
        evidence_tab.click()
        page.wait_for_timeout(1000)

        # Verify uploaded file is shown
        uploaded_evidence = page.locator("b").filter(has_text="how-to-get-scuff-marks-off-white-walls-hallway.webp")
        print(f"[TEST] Uploaded photo found in DSP-009: {uploaded_evidence.count() > 0}")
        assert uploaded_evidence.count() > 0, "Tenant's uploaded photo not displayed for DSP-009!"

        # Verify old DSP-001 dummy file Living_Room_Wall_Damage.jpg is NOT present!
        old_dummy = page.locator("b").filter(has_text="Living_Room_Wall_Damage.jpg")
        print(f"[TEST] Old DSP-001 dummy file count: {old_dummy.count()} (should be 0)")
        assert old_dummy.count() == 0, "Old dummy DSP-001 evidence was incorrectly displayed!"

        # Click View Evidence Photo
        print("[TEST] Clicking View Evidence Photo...")
        page.locator("button").filter(has_text="View Evidence Photo").first.click()
        page.wait_for_timeout(1000)

        # Check Lightbox opened
        lightbox = page.locator(".evidence-preview-modal")
        assert lightbox.count() > 0, "Evidence lightbox preview modal did not open!"
        img = lightbox.locator("img")
        assert img.count() > 0, "Image element not found in Lightbox!"
        src = img.get_attribute("src")
        print(f"[TEST] Lightbox image src: {src}")
        assert "how-to-get-scuff-marks-off-white-walls-hallway.webp" in src, "Lightbox src doesn't match uploaded file!"

        # Save screenshot of verified Lightbox
        screenshot_path = "C:\\Users\\Akif Khan\\OneDrive\\Desktop\\LeaseGuard_50pct_Development\\evidence_preview_verified.png"
        page.screenshot(path=screenshot_path)
        print(f"[TEST] Screenshot saved to {screenshot_path}")

        # Close Lightbox
        lightbox.locator("button").filter(has_text="✕").click()
        page.wait_for_timeout(500)

        # Test Inline Upload button inside modal
        upload_btn = page.locator("button").filter(has_text="Upload Photo / Evidence")
        assert upload_btn.count() > 0, "Inline upload button missing in Case Studio!"
        upload_btn.click()
        page.wait_for_timeout(500)
        assert page.locator("text=Attach Supporting Evidence").count() > 0, "Inline upload form did not expand!"
        print("[TEST] Inline upload form expanded successfully!")

        print("[TEST] ALL ASSERTIONS PASSED SUCCESSFULLY! [OK]")
        browser.close()

if __name__ == "__main__":
    run()
