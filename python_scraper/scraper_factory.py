from typing import Dict, List, Any, Optional
from scrapers.requests_scraper import RequestsScraper
from scrapers.selenium_scraper import SeleniumScraper
from scrapers.playwright_scraper import PlaywrightScraperSync
from scrapers.scrapy_spider import ScrapyScraper
from utils.logger import scraping_logger

class ScraperFactory:
    """Factory class for creating different types of scrapers"""

    SCRAPER_TYPES = {
        'requests': RequestsScraper,
        'selenium': SeleniumScraper,
        'playwright': PlaywrightScraperSync,
        'scrapy': ScrapyScraper
    }

    @classmethod
    def create_scraper(cls, scraper_type: str, task_id: str = None):
        """Create a scraper instance based on type"""
        if scraper_type not in cls.SCRAPER_TYPES:
            raise ValueError(f"Unsupported scraper type: {scraper_type}")

        scraper_class = cls.SCRAPER_TYPES[scraper_type]
        return scraper_class(task_id=task_id)

    @classmethod
    def get_available_scrapers(cls):
        """Get list of available scraper types"""
        return list(cls.SCRAPER_TYPES.keys())

    @classmethod
    def get_scraper_info(cls):
        """Get information about each scraper type"""
        return {
            'requests': {
                'name': 'Requests Scraper',
                'description': 'Fast scraping for static content using requests library',
                'best_for': ['Static websites', 'Simple HTML parsing', 'Fast scraping'],
                'limitations': ['No JavaScript support', 'Limited anti-bot measures']
            },
            'selenium': {
                'name': 'Selenium Scraper',
                'description': 'Browser automation for dynamic content using Selenium WebDriver',
                'best_for': ['JavaScript-heavy sites', 'Dynamic content', 'Complex interactions'],
                'limitations': ['Slower than requests', 'Resource intensive', 'Requires ChromeDriver']
            },
            'playwright': {
                'name': 'Playwright Scraper',
                'description': 'Modern browser automation for complex web applications',
                'best_for': ['Modern web apps', 'SPA applications', 'Complex JavaScript'],
                'limitations': ['Requires browser installation', 'Memory usage']
            },
            'scrapy': {
                'name': 'Scrapy Spider',
                'description': 'High-performance scraping framework for large-scale operations',
                'best_for': ['Large-scale scraping', 'Complex crawling', 'Performance critical'],
                'limitations': ['Learning curve', 'Overkill for simple tasks']
            }
        }

class ScrapingManager:
    """Manager class for handling scraping operations"""

    def __init__(self):
        self.factory = ScraperFactory()
        self.active_scrapers = {}

    def scrape_url(self, url: str, selectors: Dict[str, str],
                   method: str = 'requests', task_id: str = None, **kwargs) -> Dict[str, Any]:
        """Scrape a single URL using specified method"""
        try:
            scraper = self.factory.create_scraper(method, task_id)
            self.active_scrapers[task_id] = scraper

            results = scraper.scrape(url, selectors, **kwargs)
            statistics = scraper.get_statistics()

            return {
                'success': True,
                'results': results,
                'statistics': statistics,
                'errors': scraper.errors
            }

        except Exception as e:
            scraping_logger.log_error(url, str(e), f"Scraping failed with method {method}")
            return {
                'success': False,
                'error': str(e),
                'results': [],
                'statistics': {},
                'errors': [{'url': url, 'error': str(e), 'method': method}]
            }

        finally:
            if task_id in self.active_scrapers:
                self.active_scrapers[task_id].cleanup()
                del self.active_scrapers[task_id]

    def scrape_multiple_urls(self, urls: List[str], selectors: Dict[str, str],
                           method: str = 'requests', task_id: str = None, **kwargs) -> Dict[str, Any]:
        """Scrape multiple URLs using specified method"""
        try:
            scraper = self.factory.create_scraper(method, task_id)
            self.active_scrapers[task_id] = scraper

            if method == 'requests':
                results = scraper.scrape_multiple(urls, selectors, **kwargs)
            elif method == 'scrapy':
                results = scraper.scrape_multiple(urls, selectors, **kwargs)
            else:
                # For Selenium and Playwright, scrape URLs one by one
                results = []
                for url in urls:
                    url_results = scraper.scrape(url, selectors, **kwargs)
                    results.extend(url_results)

            statistics = scraper.get_statistics()

            return {
                'success': True,
                'results': results,
                'statistics': statistics,
                'errors': scraper.errors
            }

        except Exception as e:
            scraping_logger.log_error("Multiple URLs", str(e), f"Scraping failed with method {method}")
            return {
                'success': False,
                'error': str(e),
                'results': [],
                'statistics': {},
                'errors': [{'urls': urls, 'error': str(e), 'method': method}]
            }

        finally:
            if task_id in self.active_scrapers:
                self.active_scrapers[task_id].cleanup()
                del self.active_scrapers[task_id]

    def get_scraper_status(self, task_id: str) -> Dict[str, Any]:
        """Get status of active scraper"""
        if task_id not in self.active_scrapers:
            return {'status': 'not_found'}

        scraper = self.active_scrapers[task_id]
        return {
            'status': 'active',
            'statistics': scraper.get_statistics(),
            'results_count': len(scraper.results),
            'errors_count': len(scraper.errors)
        }

    def stop_scraper(self, task_id: str) -> bool:
        """Stop and cleanup active scraper"""
        if task_id in self.active_scrapers:
            self.active_scrapers[task_id].cleanup()
            del self.active_scrapers[task_id]
            return True
        return False

    def get_available_methods(self) -> List[str]:
        """Get list of available scraping methods"""
        return self.factory.get_available_scrapers()

    def get_method_info(self) -> Dict[str, Any]:
        """Get detailed information about scraping methods"""
        return self.factory.get_scraper_info()
