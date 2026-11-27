import asyncio
from playwright.async_api import async_playwright
import json

USERS = {
    "Mediator": {"user_id": 3, "name": "Case Mediator", "email": "mediator@leaseguard.demo", "role": "Mediator"}
}

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1400, "height": 850})
        await page.goto("http://localhost:5174")
        
        mediator_user = json.dumps(USERS["Mediator"])
        await page.evaluate(f"""() => {{
            localStorage.setItem('leaseguard_logged_in', 'true');
            localStorage.setItem('leaseguard_role', 'Mediator');
            localStorage.setItem('leaseguard_user', '{mediator_user}');
        }}""")
        await page.goto("http://localhost:5174")
        await page.wait_for_timeout(1500)
        
        # Click on the first dispute record card
        record_card = page.locator(".record-card").first
        if await record_card.count() > 0:
            print("Found dispute record-card! Clicking it...")
            await record_card.click()
            await page.wait_for_timeout(1000)
            
            # Click Evidence & Photos tab
            ev_tab = page.locator(".studio-tab:has-text('Evidence & Photos')")
            if await ev_tab.count() > 0:
                print("Clicking Evidence & Photos tab...")
                await ev_tab.click()
                await page.wait_for_timeout(800)
                
                # Click View Evidence Photo
                view_btn = page.locator("button:has-text('View Evidence Photo')").first
                if await view_btn.count() > 0:
                    print("Clicking View Evidence Photo button...")
                    await view_btn.click()
                    await page.wait_for_timeout(1200)
                    await page.screenshot(path=r"C:\Users\Akif Khan\OneDrive\Desktop\LeaseGuard_50pct_Development\test_photo_opened_success.png")
                    print("SUCCESS! Captured test_photo_opened_success.png!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
