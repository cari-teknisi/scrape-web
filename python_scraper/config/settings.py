import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class ScrapingConfig:
    """Configuration settings for the scraping application"""

    # Database settings
    DATABASE = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'database': os.getenv('DB_DATABASE', 'laravel'),
        'user': os.getenv('DB_USERNAME', 'laravel'),
        'password': os.getenv('DB_PASSWORD', 'laravel'),
        'charset': 'utf8mb4'
    }

    # Redis settings
    REDIS = {
        'host': os.getenv('REDIS_HOST', 'localhost'),
        'port': int(os.getenv('REDIS_PORT', 6379)),
        'password': os.getenv('REDIS_PASSWORD', None),
        'db': 0
    }

    # Scraping settings
    SCRAPING = {
        'timeout': int(os.getenv('SCRAPING_TIMEOUT', 30)),
        'max_retries': int(os.getenv('SCRAPING_MAX_RETRIES', 3)),
        'delay_between_requests': float(os.getenv('SCRAPING_DELAY', 2)),
        'max_items_per_request': int(os.getenv('SCRAPING_MAX_ITEMS', 100)),
        'headless': os.getenv('SCRAPING_HEADLESS', 'true').lower() == 'true'
    }

    # User agent settings
    USER_AGENT = {
        'rotation_enabled': os.getenv('SCRAPING_ANTI_BOT', 'true').lower() == 'true',
        'fallback_user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    # Proxy settings
    PROXY = {
        'enabled': os.getenv('SCRAPING_USE_PROXIES', 'false').lower() == 'true',
        'list': os.getenv('SCRAPING_PROXY_LIST', '').split(',') if os.getenv('SCRAPING_PROXY_LIST') else [],
        'rotation_interval': int(os.getenv('SCRAPING_PROXY_ROTATION_INTERVAL', 10))
    }

    # Output settings
    OUTPUT = {
        'formats': ['json', 'csv', 'excel'],
        'default_format': 'json',
        'storage_path': os.getenv('SCRAPING_STORAGE_PATH', './outputs'),
        'log_path': os.getenv('SCRAPING_LOG_PATH', './logs')
    }

    # Logging settings
    LOGGING = {
        'level': os.getenv('SCRAPING_LOG_LEVEL', 'INFO'),
        'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        'file_rotation': '1 day',
        'file_retention': '30 days',
        'console_output': True,
        'file_output': True
    }

    # Selenium settings
    SELENIUM = {
        'webdriver_path': os.getenv('SELENIUM_WEBDRIVER_PATH', None),
        'headless': os.getenv('SELENIUM_HEADLESS', 'true').lower() == 'true',
        'window_size': os.getenv('SELENIUM_WINDOW_SIZE', '1920,1080'),
        'implicit_wait': int(os.getenv('SELENIUM_IMPLICIT_WAIT', 10)),
        'page_load_timeout': int(os.getenv('SELENIUM_PAGE_LOAD_TIMEOUT', 30))
    }

    # Playwright settings
    PLAYWRIGHT = {
        'headless': os.getenv('PLAYWRIGHT_HEADLESS', 'true').lower() == 'true',
        'browser': os.getenv('PLAYWRIGHT_BROWSER', 'chromium'),
        'viewport': os.getenv('PLAYWRIGHT_VIEWPORT', '1920,1080'),
        'timeout': int(os.getenv('PLAYWRIGHT_TIMEOUT', 30000))
    }

    # Rate limiting settings
    RATE_LIMITING = {
        'enabled': True,
        'requests_per_minute': int(os.getenv('SCRAPING_RATE_LIMIT_PER_MINUTE', 30)),
        'requests_per_hour': int(os.getenv('SCRAPING_RATE_LIMIT_PER_HOUR', 500)),
        'delay_between_requests': float(os.getenv('SCRAPING_DELAY_BETWEEN_REQUESTS', 2))
    }

    # Social media platform settings
    PLATFORMS = {
        'twitter': {
            'base_url': 'https://twitter.com',
            'rate_limit': 300,  # requests per 15 minutes
            'timeout': 60,
            'require_auth': True
        },
        'instagram': {
            'base_url': 'https://www.instagram.com',
            'rate_limit': 200,  # requests per hour
            'timeout': 60,
            'require_auth': False
        },
        'facebook': {
            'base_url': 'https://www.facebook.com',
            'rate_limit': 200,  # requests per hour
            'timeout': 60,
            'require_auth': True
        },
        'linkedin': {
            'base_url': 'https://www.linkedin.com',
            'rate_limit': 100,  # requests per day
            'timeout': 60,
            'require_auth': True
        },
        'tiktok': {
            'base_url': 'https://www.tiktok.com',
            'rate_limit': 1000,  # requests per hour
            'timeout': 60,
            'require_auth': False
        },
        'youtube': {
            'base_url': 'https://www.youtube.com',
            'rate_limit': 10000,  # requests per day
            'timeout': 60,
            'require_auth': False
        }
    }
