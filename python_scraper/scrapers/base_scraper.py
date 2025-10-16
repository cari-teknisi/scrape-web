import time
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from retrying import retry
from config.settings import ScrapingConfig
from utils.logger import scraping_logger
from utils.anti_bot import SessionManager

class BaseScraper(ABC):
    """Base class for all scrapers"""

    def __init__(self, task_id: str = None):
        self.task_id = task_id or f"task_{int(time.time())}"
        self.logger = scraping_logger
        self.session_manager = SessionManager()
        self.config = ScrapingConfig()
        self.results = []
        self.errors = []
        self.start_time = None
        self.end_time = None

    @abstractmethod
    def scrape(self, url: str, selectors: Dict[str, str], **kwargs) -> List[Dict[str, Any]]:
        """Main scraping method to be implemented by subclasses"""
        pass

    def log_task_start(self, url: str, method: str, config: Dict[str, Any]):
        """Log the start of a scraping task"""
        self.start_time = time.time()
        self.logger.log_task_start(url, method, config)

    def log_task_complete(self):
        """Log task completion with statistics"""
        self.end_time = time.time()
        total_time = self.end_time - self.start_time
        total_items = len(self.results)
        success_rate = ((total_items - len(self.errors)) / max(total_items, 1)) * 100

        self.logger.log_task_complete(total_items, total_time, success_rate)

    @retry(stop_max_attempt_number=3, wait_fixed=2000)
    def make_request(self, url: str, method: str = 'GET', **kwargs):
        """Make HTTP request with retry logic"""
        start_time = time.time()

        try:
            if method.upper() == 'GET':
                response = self.session_manager.get(url, **kwargs)
            elif method.upper() == 'POST':
                response = self.session_manager.post(url, **kwargs)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response_time = time.time() - start_time
            self.logger.log_request(url, method, response.status_code, response_time)

            response.raise_for_status()
            return response

        except Exception as e:
            self.logger.log_error(url, str(e), f"HTTP {method} request failed")
            raise

    def extract_data(self, html: str, selectors: Dict[str, str]) -> Dict[str, Any]:
        """Extract data using CSS selectors"""
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, 'lxml')
        extracted_data = {}

        for field_name, selector in selectors.items():
            try:
                elements = soup.select(selector)
                if elements:
                    if len(elements) == 1:
                        # Single element
                        extracted_data[field_name] = elements[0].get_text(strip=True)
                    else:
                        # Multiple elements
                        extracted_data[field_name] = [elem.get_text(strip=True) for elem in elements]
                else:
                    extracted_data[field_name] = None

                self.logger.log_data_extraction(selector, len(elements))

            except Exception as e:
                self.logger.log_error("", str(e), f"Failed to extract {field_name} with selector {selector}")
                extracted_data[field_name] = None

        return extracted_data

    def save_results(self, filename: str = None, format: str = 'json'):
        """Save results to file"""
        import os

        if not filename:
            filename = f"scraping_results_{self.task_id}"

        os.makedirs(self.config.OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(self.config.OUTPUT_DIR, f"{filename}.{format}")

        try:
            if format.lower() == 'json':
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(self.results, f, indent=2, ensure_ascii=False)

            elif format.lower() == 'csv':
                import pandas as pd
                df = pd.DataFrame(self.results)
                df.to_csv(filepath, index=False, encoding='utf-8')

            elif format.lower() == 'excel':
                import pandas as pd
                df = pd.DataFrame(self.results)
                df.to_excel(filepath, index=False, engine='openpyxl')

            else:
                raise ValueError(f"Unsupported format: {format}")

            self.logger.info(f"Results saved to {filepath}")
            return filepath

        except Exception as e:
            self.logger.log_error("", str(e), f"Failed to save results to {filepath}")
            raise

    def get_statistics(self) -> Dict[str, Any]:
        """Get scraping statistics"""
        total_time = (self.end_time or time.time()) - (self.start_time or time.time())

        return {
            'task_id': self.task_id,
            'total_items': len(self.results),
            'total_errors': len(self.errors),
            'success_rate': ((len(self.results) - len(self.errors)) / max(len(self.results), 1)) * 100,
            'total_time': total_time,
            'items_per_second': len(self.results) / max(total_time, 1),
            'start_time': self.start_time,
            'end_time': self.end_time
        }

    def cleanup(self):
        """Cleanup resources"""
        if hasattr(self.session_manager, 'session'):
            self.session_manager.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()
