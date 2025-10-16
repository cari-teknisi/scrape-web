import time
from typing import Dict, List, Any
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from scrapers.base_scraper import BaseScraper
from config.settings import ScrapingConfig

class SeleniumScraper(BaseScraper):
    """Scraper using Selenium for dynamic content"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.driver = None
        self.wait = None

    def setup_driver(self, headless: bool = None, timeout: int = None):
        """Setup Chrome WebDriver"""
        chrome_options = Options()

        # Set headless mode
        if headless is None:
            headless = ScrapingConfig.SELENIUM_HEADLESS
        if headless:
            chrome_options.add_argument('--headless')

        # Add anti-bot measures
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Set user agent
        user_agent = self.session_manager.anti_bot.get_random_user_agent()
        chrome_options.add_argument(f'--user-agent={user_agent}')

        # Set window size
        chrome_options.add_argument('--window-size=1920,1080')

        try:
            # Setup ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)

            # Set timeout
            timeout = timeout or ScrapingConfig.SELENIUM_TIMEOUT
            self.wait = WebDriverWait(self.driver, timeout)

            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

        except Exception as e:
            self.logger.log_error("", str(e), "Failed to setup Chrome WebDriver")
            raise

    def scrape(self, url: str, selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Scrape dynamic content using Selenium"""
        self.log_task_start(url, "selenium", kwargs)

        try:
            # Setup driver if not already done
            if not self.driver:
                self.setup_driver()

            # Navigate to URL
            self.driver.get(url)

            # Wait for page to load
            time.sleep(2)

            # Extract data using selectors
            extracted_data = self.extract_data_selenium(selectors)

            # Add metadata
            extracted_data['url'] = url
            extracted_data['scraped_at'] = time.time()
            extracted_data['method'] = 'selenium'

            self.results.append(extracted_data)
            self.logger.log_success(url, 1, time.time() - self.start_time)

        except Exception as e:
            self.logger.log_error(url, str(e))
            self.errors.append({
                'url': url,
                'error': str(e),
                'method': 'selenium'
            })

        finally:
            self.log_task_complete()

        return self.results

    def extract_data_selenium(self, selectors: Dict[str, str]) -> Dict[str, Any]:
        """Extract data using Selenium selectors"""
        extracted_data = {}

        for field_name, selector in selectors.items():
            try:
                # Try to find element
                element = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )

                # Extract text
                extracted_data[field_name] = element.text.strip()
                self.logger.log_data_extraction(selector, 1)

            except TimeoutException:
                self.logger.log_error("", f"Timeout waiting for selector: {selector}")
                extracted_data[field_name] = None

            except Exception as e:
                self.logger.log_error("", str(e), f"Failed to extract {field_name} with selector {selector}")
                extracted_data[field_name] = None

        return extracted_data

    def wait_for_element(self, selector: str, timeout: int = 10):
        """Wait for specific element to be present"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            return element
        except TimeoutException:
            self.logger.log_error("", f"Timeout waiting for element: {selector}")
            return None

    def scroll_page(self, scroll_pause_time: float = 1.0):
        """Scroll to bottom of page to load dynamic content"""
        last_height = self.driver.execute_script("return document.body.scrollHeight")

        while True:
            # Scroll down to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

            # Wait to load page
            time.sleep(scroll_pause_time)

            # Calculate new scroll height and compare with last scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

    def take_screenshot(self, filename: str = None):
        """Take screenshot of current page"""
        if not filename:
            filename = f"screenshot_{self.task_id}.png"

        import os
        os.makedirs(self.config.OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(self.config.OUTPUT_DIR, filename)

        self.driver.save_screenshot(filepath)
        self.logger.info(f"Screenshot saved to {filepath}")
        return filepath

    def cleanup(self):
        """Cleanup Selenium driver"""
        if self.driver:
            self.driver.quit()
        super().cleanup()
