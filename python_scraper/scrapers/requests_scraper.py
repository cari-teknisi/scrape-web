import time
from typing import Dict, List, Any
from scrapers.base_scraper import BaseScraper
from utils.logger import scraping_logger

class RequestsScraper(BaseScraper):
    """Scraper using requests library for static content"""

    def scrape(self, url: str, selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Scrape static content using requests"""
        self.log_task_start(url, "requests", kwargs)

        try:
            # Make HTTP request
            response = self.make_request(url, **kwargs)
            html_content = response.text

            # Extract data using selectors
            extracted_data = self.extract_data(html_content, selectors)

            # Add metadata
            extracted_data['url'] = url
            extracted_data['scraped_at'] = time.time()
            extracted_data['method'] = 'requests'

            self.results.append(extracted_data)
            self.logger.log_success(url, 1, time.time() - self.start_time)

        except Exception as e:
            self.logger.log_error(url, str(e))
            self.errors.append({
                'url': url,
                'error': str(e),
                'method': 'requests'
            })

        finally:
            self.log_task_complete()

        return self.results

    def scrape_multiple(self, urls: List[str], selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Scrape multiple URLs"""
        self.log_task_start(f"Multiple URLs ({len(urls)})", "requests", kwargs)

        for i, url in enumerate(urls):
            try:
                # Log progress
                progress = (i + 1) / len(urls) * 100
                self.logger.log_progress(i + 1, len(urls), progress)

                # Scrape single URL
                response = self.make_request(url, **kwargs)
                html_content = response.text

                # Extract data
                extracted_data = self.extract_data(html_content, selectors)
                extracted_data['url'] = url
                extracted_data['scraped_at'] = time.time()
                extracted_data['method'] = 'requests'

                self.results.append(extracted_data)

            except Exception as e:
                self.logger.log_error(url, str(e))
                self.errors.append({
                    'url': url,
                    'error': str(e),
                    'method': 'requests'
                })

        self.log_task_complete()
        return self.results
