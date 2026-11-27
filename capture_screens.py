import asyncio
from playwright.async_api import async_playwright
import os
import json

DIR = r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development"

USERS = {
    "Tenant": {"user_id": 1, "name": "Test Tenant", "email": "tenant@leaseguard.demo", "role": "Tenant"},
    "Mediator": {"user_id": 3, "name": "Case Mediator", "email": "mediator@leaseguard.demo", "role": "Mediator"},
    "Admin": {"user_id": 4, "name": "System Admin", "email": "admin@leaseguard.demo", "role": "Admin"}
}

async def capture_all():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1440, "height": 900})

        # 1. Auth Page
        print("Capturing 1: screen_auth.png...")
        await page.goto("http://localhost:5173")
        await page.evaluate("localStorage.clear(); sessionStorage.clear();")
        await page.goto("http://localhost:5173")
        await page.wait_for_timeout(1000)
        await page.screenshot(path=os.path.join(DIR, "screen_auth.png"))

        # 2. Tenant View
        print("Capturing 2: screen_tenant.png...")
        tenant_user = json.dumps(USERS["Tenant"])
        await page.evaluate(f"""() => {{
            localStorage.setItem('leaseguard_logged_in', 'true');
            localStorage.setItem('leaseguard_role', 'Tenant');
            localStorage.setItem('leaseguard_user', '{tenant_user}');
        }}""")
        await page.goto("http://localhost:5173")
        await page.wait_for_timeout(1500)
        await page.screenshot(path=os.path.join(DIR, "screen_tenant.png"))

        # 3. AI Analysis & Evidence
        print("Capturing 3: screen_evidence_ai.png...")
        ai_btns = page.locator("button:has-text('Run AI Analysis')")
        if await ai_btns.count() > 0:
            await ai_btns.first.click()
            await page.wait_for_timeout(1000)
        await page.screenshot(path=os.path.join(DIR, "screen_evidence_ai.png"))

        # 4. Mediator View
        print("Capturing 4: screen_mediator.png...")
        mediator_user = json.dumps(USERS["Mediator"])
        await page.evaluate(f"""() => {{
            localStorage.setItem('leaseguard_logged_in', 'true');
            localStorage.setItem('leaseguard_role', 'Mediator');
            localStorage.setItem('leaseguard_user', '{mediator_user}');
        }}""")
        await page.goto("http://localhost:5173")
        await page.wait_for_timeout(1500)
        open_btns = page.locator("button:has-text('Open Case Studio')")
        if await open_btns.count() > 0:
            await open_btns.first.click()
            await page.wait_for_timeout(800)
        await page.screenshot(path=os.path.join(DIR, "screen_mediator.png"))

        # 5. Admin View
        print("Capturing 5: screen_admin.png...")
        admin_user = json.dumps(USERS["Admin"])
        await page.evaluate(f"""() => {{
            localStorage.setItem('leaseguard_logged_in', 'true');
            localStorage.setItem('leaseguard_role', 'Admin');
            localStorage.setItem('leaseguard_user', '{admin_user}');
        }}""")
        await page.goto("http://localhost:5173")
        await page.wait_for_timeout(1500)
        await page.screenshot(path=os.path.join(DIR, "screen_admin.png"))

        print("Done! All 5 screenshots captured!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(capture_all())
