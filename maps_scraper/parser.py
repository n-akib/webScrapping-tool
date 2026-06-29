import logging
from typing import List, Dict, Any
from playwright.async_api import Page

logger = logging.getLogger(__name__)

# CSS Selectors dictionary to centralize styling and markup anchors
SELECTORS = {
    "name": [
        "h1",
        'h1[class*="fontHeadlineLarge"]',
        'div[class*="fontHeadlineLarge"]',
    ],
    "rating": [
        'div[jsaction*="pane.rating"] span[aria-hidden="true"]',
        'span[aria-label*="star"]',
        'div[class*="F7nice"] span',
        'span[role="img"][aria-label*="star"]',
    ],
    "address": [
        'button[data-item-id="address"]',
        'button[data-tooltip="Copy address"]',
        '[data-item-id="address"] div div',
        'div[class*="rogA2c"] div',
    ],
    "phone": [
        'button[data-item-id*="phone:tel"]',
        'button[data-tooltip="Copy phone number"]',
        '[data-item-id*="phone"] div div',
    ],
    "website": [
        'a[data-item-id="authority"]',
        'a[href*="http"][data-item-id*="authority"]',
        'a[aria-label*="Website"]',
    ]
}

async def get_text(page: Page, selectors: List[str]) -> str:
    """Try multiple selectors, returning the first text content matching."""
    for selector in selectors:
        try:
            el = page.locator(selector).first
            if await el.count() > 0:
                text = await el.text_content()
                if text:
                    return text.strip()
        except Exception as e:
            logger.debug(f"Selector '{selector}' failed to extract text: {e}")
    return ""

async def get_attr(page: Page, selectors: List[str], attr: str) -> str:
    """Try multiple selectors, returning the value of specified attribute from the first match."""
    for selector in selectors:
        try:
            el = page.locator(selector).first
            if await el.count() > 0:
                val = await el.get_attribute(attr)
                if val:
                    return val.strip()
        except Exception as e:
            logger.debug(f"Selector '{selector}' failed to extract attribute '{attr}': {e}")
    return ""

async def parse_listing(page: Page) -> Dict[str, Any]:
    """Parse listing detail page into structured data."""
    name = await get_text(page, SELECTORS["name"])
    rating = await get_text(page, SELECTORS["rating"])
    address = await get_text(page, SELECTORS["address"])
    phone = await get_text(page, SELECTORS["phone"])
    website = await get_attr(page, SELECTORS["website"], "href")

    return {
        "Name": name,
        "Rating": rating,
        "Address": address,
        "Phone": phone,
        "Website": website
    }
