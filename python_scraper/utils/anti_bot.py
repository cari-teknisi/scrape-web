import random
import time
import requests
from fake_useragent import UserAgent
from config.settings import ScrapingConfig
from utils.logger import scraping_logger

class AntiBotMeasures:
    def __init__(self):
        self.user_agent = UserAgent()
        self.proxy_index = 0
        self.last_request_time = 0

    def get_random_user_agent(self):
        """Get a random user agent"""
        try:
            # Try to get from fake-useragent first
            ua = self.user_agent.random
        except:
            # Fallback to predefined list
            ua = random.choice(ScrapingConfig.USER_AGENTS)

        scraping_logger.log_anti_bot_measure("user_agent", f"Using: {ua}")
        return ua

    def get_next_proxy(self):
        """Get next proxy from the proxy list"""
        if not ScrapingConfig.PROXY_LIST:
            return None

        proxy = ScrapingConfig.PROXY_LIST[self.proxy_index]
        self.proxy_index = (self.proxy_index + 1) % len(ScrapingConfig.PROXY_LIST)

        scraping_logger.log_anti_bot_measure("proxy", f"Using: {proxy}")
        return proxy

    def random_delay(self, min_delay=None, max_delay=None):
        """Add random delay between requests"""
        min_delay = min_delay or ScrapingConfig.RANDOM_DELAY_MIN
        max_delay = max_delay or ScrapingConfig.RANDOM_DELAY_MAX

        delay = random.uniform(min_delay, max_delay)
        scraping_logger.log_anti_bot_measure("delay", f"Waiting {delay:.2f}s")
        time.sleep(delay)

    def rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        # Ensure minimum delay between requests
        min_delay = 60.0 / ScrapingConfig.REQUESTS_PER_MINUTE
        if time_since_last < min_delay:
            sleep_time = min_delay - time_since_last
            scraping_logger.log_anti_bot_measure("rate_limit", f"Rate limiting: {sleep_time:.2f}s")
            time.sleep(sleep_time)

        self.last_request_time = time.time()

    def get_headers(self, custom_headers=None):
        """Get headers with anti-bot measures"""
        headers = {
            'User-Agent': self.get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }

        if custom_headers:
            headers.update(custom_headers)

        return headers

    def get_proxy_dict(self):
        """Get proxy configuration for requests"""
        proxy = self.get_next_proxy()
        if not proxy:
            return {}

        return {
            'http': proxy,
            'https': proxy
        }

    def add_request_delay(self):
        """Add delay and rate limiting before making a request"""
        self.rate_limit()
        self.random_delay()

class SessionManager:
    """Manages HTTP sessions with anti-bot measures"""

    def __init__(self):
        self.anti_bot = AntiBotMeasures()
        self.session = requests.Session()
        self.setup_session()

    def setup_session(self):
        """Setup session with default headers and settings"""
        self.session.headers.update(self.anti_bot.get_headers())
        self.session.proxies.update(self.anti_bot.get_proxy_dict())

        # Set default timeout
        self.session.timeout = ScrapingConfig.DEFAULT_TIMEOUT

    def rotate_session(self):
        """Rotate session settings (user agent, proxy, etc.)"""
        self.session.headers['User-Agent'] = self.anti_bot.get_random_user_agent()
        self.session.proxies.update(self.anti_bot.get_proxy_dict())
        scraping_logger.log_anti_bot_measure("session_rotation", "Session settings rotated")

    def get(self, url, **kwargs):
        """Make GET request with anti-bot measures"""
        self.anti_bot.add_request_delay()

        # Ensure headers are set
        if 'headers' not in kwargs:
            kwargs['headers'] = {}
        kwargs['headers'].update(self.anti_bot.get_headers())

        # Add proxy if available
        proxy_dict = self.anti_bot.get_proxy_dict()
        if proxy_dict:
            kwargs['proxies'] = proxy_dict

        return self.session.get(url, **kwargs)

    def post(self, url, **kwargs):
        """Make POST request with anti-bot measures"""
        self.anti_bot.add_request_delay()

        # Ensure headers are set
        if 'headers' not in kwargs:
            kwargs['headers'] = {}
        kwargs['headers'].update(self.anti_bot.get_headers())

        # Add proxy if available
        proxy_dict = self.anti_bot.get_proxy_dict()
        if proxy_dict:
            kwargs['proxies'] = proxy_dict

        return self.session.post(url, **kwargs)
