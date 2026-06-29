import asyncio
import logging
from typing import List, Dict, Any
from urllib.parse import quote
from playwright.async_api import async_playwright
from .config import ScraperConfig
from .parser import parse_listing

logger = logging.getLogger(__name__)

class GoogleMapsScraper:
    def __init__(self, config: ScraperConfig):
        self.config = config

    async def run(self) -> List[Dict[str, Any]]:
        """Run the scraper using configurations and returns structured listing data."""
        leads = []
        async with async_playwright() as p:
            logger.info(f"Launching Chromium browser (headless={self.config.headless})...")
            browser = await p.chromium.launch(headless=self.config.headless)
            page = await browser.new_page()

            search_url = f"https://www.google.com/maps/search/{quote(self.config.search_query)}"
            logger.info(f"Navigating to: {search_url}")
            await page.goto(search_url)
            await page.wait_for_timeout(self.config.timeout)

            # Scroll feed to load items
            logger.info("Scrolling results panel to load listings...")
            for step in range(6):
                try:
                    feed = page.locator('div[role="feed"]')
                    await feed.evaluate("el => el.scrollBy(0, 1500)")
                except Exception as e:
                    logger.debug(f"Could not scroll feed via container, falling back to window: {e}")
                    await page.evaluate("window.scrollBy(0, 1500)")
                await page.wait_for_timeout(2000)

            listings = await page.locator('a[href*="/maps/place/"]').all()
            listings = listings[:self.config.max_results]
            logger.info(f"Found {len(listings)} listings. Beginning detail extraction...")

            for i, listing in enumerate(listings):
                try:
                    # Click on listing to open detail view
                    await listing.click()
                    await page.wait_for_timeout(3000)

                    # Extract data using details parser
                    lead_data = await parse_listing(page)
                    
                    if not lead_data.get("Name"):
                        logger.warning(f"[{i+1}/{len(listings)}] Could not resolve name, skipping listing.")
                        continue

                    leads.append(lead_data)
                    logger.info(f"[{i+1}/{len(listings)}] Successfully scraped: {lead_data['Name']}")

                except Exception as e:
                    logger.error(f"[{i+1}/{len(listings)}] Failed to process listing: {e}", exc_info=True)

            logger.info("Closing browser session.")
            await browser.close()

        return leads
