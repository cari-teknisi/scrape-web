import json
import time
from typing import Dict, List, Any
from scrapy import Spider, Request
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from scrapers.base_scraper import BaseScraper
from utils.logger import scraping_logger

class CustomSpider(Spider):
    """Custom Scrapy spider for web scraping"""

    name = 'custom_spider'

    def __init__(self, urls=None, selectors=None, *args, **kwargs):
        super(CustomSpider, self).__init__(*args, **kwargs)
        self.start_urls = urls or []
        self.selectors = selectors or {}
        self.results = []
        self.errors = []

    def parse(self, response):
        """Parse response and extract data"""
        try:
            extracted_data = {}

            for field_name, selector in self.selectors.items():
                try:
                    elements = response.css(selector)
                    if elements:
                        if len(elements) == 1:
                            # Single element
                            extracted_data[field_name] = elements.get().strip()
                        else:
                            # Multiple elements
                            extracted_data[field_name] = [elem.get().strip() for elem in elements]
                    else:
                        extracted_data[field_name] = None

                except Exception as e:
                    extracted_data[field_name] = None

            # Add metadata
            extracted_data['url'] = response.url
            extracted_data['scraped_at'] = time.time()
            extracted_data['method'] = 'scrapy'

            self.results.append(extracted_data)

        except Exception as e:
            self.errors.append({
                'url': response.url,
                'error': str(e),
                'method': 'scrapy'
            })

class ScrapyScraper(BaseScraper):
    """Scraper using Scrapy framework"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.process = None
        self.spider = None

    def scrape(self, url: str, selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Scrape using Scrapy"""
        self.log_task_start(url, "scrapy", kwargs)

        try:
            # Create spider
            self.spider = CustomSpider(urls=[url], selectors=selectors)

            # Setup Scrapy settings
            settings = get_project_settings()
            settings.update({
                'USER_AGENT': self.session_manager.anti_bot.get_random_user_agent(),
                'ROBOTSTXT_OBEY': False,
                'DOWNLOAD_DELAY': 1,
                'CONCURRENT_REQUESTS': 1,
                'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
                'AUTOTHROTTLE_ENABLED': True,
                'AUTOTHROTTLE_START_DELAY': 1,
                'AUTOTHROTTLE_MAX_DELAY': 60,
                'AUTOTHROTTLE_TARGET_CONCURRENCY': 1.0,
                'AUTOTHROTTLE_DEBUG': False,
                'COOKIES_ENABLED': False,
                'TELNETCONSOLE_ENABLED': False,
                'LOG_LEVEL': 'ERROR'
            })

            # Create crawler process
            self.process = CrawlerProcess(settings)
            self.process.crawl(self.spider)
            self.process.start()

            # Get results from spider
            self.results = self.spider.results
            self.errors = self.spider.errors

            self.logger.log_success(url, len(self.results), time.time() - self.start_time)

        except Exception as e:
            self.logger.log_error(url, str(e))
            self.errors.append({
                'url': url,
                'error': str(e),
                'method': 'scrapy'
            })

        finally:
            self.log_task_complete()

        return self.results

    def scrape_multiple(self, urls: List[str], selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Scrape multiple URLs using Scrapy"""
        self.log_task_start(f"Multiple URLs ({len(urls)})", "scrapy", kwargs)

        try:
            # Create spider with multiple URLs
            self.spider = CustomSpider(urls=urls, selectors=selectors)

            # Setup Scrapy settings
            settings = get_project_settings()
            settings.update({
                'USER_AGENT': self.session_manager.anti_bot.get_random_user_agent(),
                'ROBOTSTXT_OBEY': False,
                'DOWNLOAD_DELAY': 1,
                'CONCURRENT_REQUESTS': 1,
                'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
                'AUTOTHROTTLE_ENABLED': True,
                'AUTOTHROTTLE_START_DELAY': 1,
                'AUTOTHROTTLE_MAX_DELAY': 60,
                'AUTOTHROTTLE_TARGET_CONCURRENCY': 1.0,
                'AUTOTHROTTLE_DEBUG': False,
                'COOKIES_ENABLED': False,
                'TELNETCONSOLE_ENABLED': False,
                'LOG_LEVEL': 'ERROR'
            })

            # Create crawler process
            self.process = CrawlerProcess(settings)
            self.process.crawl(self.spider)
            self.process.start()

            # Get results from spider
            self.results = self.spider.results
            self.errors = self.spider.errors

            self.logger.log_success(f"Multiple URLs", len(self.results), time.time() - self.start_time)

        except Exception as e:
            self.logger.log_error("Multiple URLs", str(e))
            self.errors.append({
                'urls': urls,
                'error': str(e),
                'method': 'scrapy'
            })

        finally:
            self.log_task_complete()

        return self.results

    def cleanup(self):
        """Cleanup Scrapy process"""
        if self.process:
            self.process.stop()
        super().cleanup()
