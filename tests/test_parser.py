import unittest
from unittest.mock import AsyncMock, MagicMock
import asyncio
from maps_scraper.parser import get_text, get_attr, parse_listing

class TestParser(unittest.TestCase):
    def test_get_text_found(self):
        # Mocking page and locator
        mock_page = MagicMock()
        mock_locator = MagicMock()
        mock_page.locator.return_value = mock_locator
        
        mock_locator.first = mock_locator
        mock_locator.count = AsyncMock(return_value=1)
        mock_locator.text_content = AsyncMock(return_value="  Test Content  ")
        
        loop = asyncio.get_event_loop()
        res = loop.run_until_complete(get_text(mock_page, ["div.some-class"]))
        
        self.assertEqual(res, "Test Content")
        mock_page.locator.assert_called_with("div.some-class")

    def test_get_text_not_found(self):
        mock_page = MagicMock()
        mock_locator = MagicMock()
        mock_page.locator.return_value = mock_locator
        
        mock_locator.first = mock_locator
        mock_locator.count = AsyncMock(return_value=0)
        
        loop = asyncio.get_event_loop()
        res = loop.run_until_complete(get_text(mock_page, ["div.class1", "div.class2"]))
        
        self.assertEqual(res, "")

if __name__ == "__main__":
    unittest.main()
