import asyncio
from playwright.async_api import async_playwright
from openpyxl import Workbook
from urllib.parse import quote

# ✏️ EDIT THESE
SEARCH_QUERY = "web design agency Dhaka"
MAX_RESULTS = 20

async def get_text(page, selectors):
    """Try multiple selectors, return first match"""
    for selector in selectors:
        try:
            el = page.locator(selector).first
            if await el.count() > 0:
                return (await el.text_content() or "").strip()
        except:
            pass
    return ""

async def get_attr(page, selectors, attr):
    """Try multiple selectors for an attribute"""
    for selector in selectors:
        try:
            el = page.locator(selector).first
            if await el.count() > 0:
                val = await el.get_attribute(attr)
                if val:
                    return val.strip()
        except:
            pass
    return ""

async def scrape_maps():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        print("Opening Google Maps...")
        await page.goto(f"https://www.google.com/maps/search/{quote(SEARCH_QUERY)}")
        await page.wait_for_timeout(4000)

        # Scroll to load results
        print("Loading results...")
        for _ in range(6):
            try:
                feed = page.locator('div[role="feed"]')
                await feed.evaluate("el => el.scrollBy(0, 1500)")
            except:
                await page.evaluate("window.scrollBy(0, 1500)")
            await page.wait_for_timeout(2000)

        # Get all listing links
        listings = await page.locator('a[href*="/maps/place/"]').all()
        listings = listings[:MAX_RESULTS]
        print(f"Found {len(listings)} listings. Scraping...\n")

        leads = []

        for i, listing in enumerate(listings):
            try:
                await listing.click()
                await page.wait_for_timeout(3000)

                # --- NAME ---
                name = await get_text(page, [
                    "h1",
                    'h1[class*="fontHeadlineLarge"]',
                    'div[class*="fontHeadlineLarge"]',
                ])

                # --- RATING ---
                rating = await get_text(page, [
                    'div[jsaction*="pane.rating"] span[aria-hidden="true"]',
                    'span[aria-label*="star"]',
                    'div[class*="F7nice"] span',
                    'span[role="img"][aria-label*="star"]',
                ])

                # --- ADDRESS ---
                address = await get_text(page, [
                    'button[data-item-id="address"]',
                    'button[data-tooltip="Copy address"]',
                    '[data-item-id="address"] div div',
                    'div[class*="rogA2c"] div',
                ])

                # --- PHONE ---
                phone = await get_text(page, [
                    'button[data-item-id*="phone:tel"]',
                    'button[data-tooltip="Copy phone number"]',
                    '[data-item-id*="phone"] div div',
                ])

                # --- WEBSITE ---
                website = await get_attr(page, [
                    'a[data-item-id="authority"]',
                    'a[href*="http"][data-item-id*="authority"]',
                    'a[aria-label*="Website"]',
                ], "href")

                # --- DEBUG: print raw values ---
                print(f"  name='{name}' rating='{rating}' phone='{phone}'")

                if not name:
                    print(f"  [{i+1}] Could not get name, skipping")
                    continue

                lead = {
                    "Name":    name,
                    "Rating":  rating,
                    "Address": address,
                    "Phone":   phone,
                    "Website": website,
                }
                leads.append(lead)
                print(f" [{i+1}/{len(listings)}] {name}")

            except Exception as e:
                print(f"  Skipped listing {i+1} — Error: {e}")

        await browser.close()

        # Save to Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Leads"
        ws.append(["Name", "Rating", "Address", "Phone", "Website"])
        for lead in leads:
            ws.append([lead["Name"], lead["Rating"], lead["Address"], lead["Phone"], lead["Website"]])
        wb.save("leads.xlsx")

        print(f"\n🎉 Done! {len(leads)} leads saved to leads.xlsx")

asyncio.run(scrape_maps())