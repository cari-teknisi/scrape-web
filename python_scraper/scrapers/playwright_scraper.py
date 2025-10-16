import time
import asyncio
from typing import Dict, List, Any
from playwright.async_api import async_playwright, Browser, Page
from scrapers.base_scraper import BaseScraper
from config.settings import ScrapingConfig

class PlaywrightScraper(BaseScraper):
    """Scraper using Playwright for modern web applications"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.playwright = None
        self.browser = None
        self.page = None

    async def setup_browser(self, headless: bool = None):
        """Setup Playwright browser"""
        if headless is None:
            headless = ScrapingConfig.PLAYWRIGHT_HEADLESS

        self.playwright = await async_playwright().start()

        # Launch browser
        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor'
            ]
        )

        # Create new page
        self.page = await self.browser.new_page()

        # Set user agent
        user_agent = self.session_manager.anti_bot.get_random_user_agent()
        await self.page.set_extra_http_headers({
            'User-Agent': user_agent
        })

        # Set viewport
        await self.page.set_viewport_size({"width": 1920, "height": 1080})

        # Set timeout
        self.page.set_default_timeout(ScrapingConfig.PLAYWRIGHT_TIMEOUT)

    async def scrape(self, url: str, selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Scrape content using Playwright"""
        self.log_task_start(url, "playwright", kwargs)

        try:
            # Setup browser if not already done
            if not self.browser:
                await self.setup_browser()

            # Navigate to URL
            await self.page.goto(url, wait_until='networkidle')

            # Wait for page to load
            await asyncio.sleep(2)

            # Extract data using selectors
            extracted_data = await self.extract_data_playwright(selectors)

            # Add metadata
            extracted_data['url'] = url
            extracted_data['scraped_at'] = time.time()
            extracted_data['method'] = 'playwright'

            self.results.append(extracted_data)
            self.logger.log_success(url, 1, time.time() - self.start_time)

        except Exception as e:
            self.logger.log_error(url, str(e))
            self.errors.append({
                'url': url,
                'error': str(e),
                'method': 'playwright'
            })

        finally:
            self.log_task_complete()

        return self.results

    async def extract_data_playwright(self, selectors: Dict[str, str]) -> Dict[str, Any]:
        """Extract data using Playwright selectors"""
        extracted_data = {}

        for field_name, selector in selectors.items():
            try:
                # Try to find element
                element = await self.page.wait_for_selector(selector, timeout=10000)

                if element:
                    # Extract text
                    text = await element.text_content()
                    extracted_data[field_name] = text.strip() if text else None
                    self.logger.log_data_extraction(selector, 1)
                else:
                    extracted_data[field_name] = None

            except Exception as e:
                self.logger.log_error("", str(e), f"Failed to extract {field_name} with selector {selector}")
                extracted_data[field_name] = None

        return extracted_data

    async def wait_for_element(self, selector: str, timeout: int = 10000):
        """Wait for specific element to be present"""
        try:
            element = await self.page.wait_for_selector(selector, timeout=timeout)
            return element
        except Exception as e:
            self.logger.log_error("", f"Timeout waiting for element: {selector}")
            return None

    async def scroll_page(self, scroll_pause_time: float = 1.0):
        """Scroll to bottom of page to load dynamic content"""
        await self.page.evaluate("""
            window.scrollTo(0, document.body.scrollHeight);
        """)
        await asyncio.sleep(scroll_pause_time)

    async def take_screenshot(self, filename: str = None):
        """Take screenshot of current page"""
        if not filename:
            filename = f"screenshot_{self.task_id}.png"

        import os
        os.makedirs(self.config.OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(self.config.OUTPUT_DIR, filename)

        await self.page.screenshot(path=filepath)
        self.logger.info(f"Screenshot saved to {filepath}")
        return filepath

    async def get_page_content(self):
        """Get page HTML content"""
        return await self.page.content()

    async def execute_script(self, script: str):
        """Execute JavaScript on the page"""
        return await self.page.evaluate(script)

    async def wait_for_load_state(self, state: str = 'networkidle'):
        """Wait for specific load state"""
        await self.page.wait_for_load_state(state)

    async def cleanup(self):
        """Cleanup Playwright resources"""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        super().cleanup()

# Synchronous wrapper for easier integration
class PlaywrightScraperSync(PlaywrightScraper):
    """Synchronous wrapper for PlaywrightScraper"""

    def scrape(self, url: str, selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Synchronous scrape method"""
        return asyncio.run(super().scrape(url, selectors, **kwargs))

    def setup_browser(self, headless: bool = None):
        """Synchronous browser setup"""
        return asyncio.run(super().setup_browser(headless))

    def cleanup(self):
        """Synchronous cleanup"""
        asyncio.run(super().cleanup())
