import os
import json
from datetime import datetime
from loguru import logger
from config.settings import ScrapingConfig

class ScrapingLogger:
    def __init__(self, task_id=None):
        self.task_id = task_id or f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.setup_logger()

    def setup_logger(self):
        """Setup loguru logger with custom configuration"""
        # Remove default handler
        logger.remove()

        # Create logs directory if it doesn't exist
        os.makedirs(ScrapingConfig.LOG_DIR, exist_ok=True)

        # Add console handler
        logger.add(
            lambda msg: print(msg, end=""),
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO"
        )

        # Add file handler for all logs
        logger.add(
            f"{ScrapingConfig.LOG_DIR}/scraping.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="DEBUG",
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )

        # Add file handler for errors only
        logger.add(
            f"{ScrapingConfig.LOG_DIR}/errors.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="ERROR",
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )

        # Add task-specific log file
        logger.add(
            f"{ScrapingConfig.LOG_DIR}/task_{self.task_id}.log",
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
            level="DEBUG",
            filter=lambda record: record["extra"].get("task_id") == self.task_id
        )

    def log_task_start(self, url, method, config):
        """Log the start of a scraping task"""
        logger.bind(task_id=self.task_id).info(
            f"Starting scraping task {self.task_id} for URL: {url} using method: {method}"
        )
        logger.bind(task_id=self.task_id).debug(f"Task configuration: {json.dumps(config, indent=2)}")

    def log_request(self, url, method, status_code, response_time):
        """Log HTTP request details"""
        logger.bind(task_id=self.task_id).info(
            f"Request: {method} {url} - Status: {status_code} - Time: {response_time:.2f}s"
        )

    def log_retry(self, url, attempt, max_attempts, error):
        """Log retry attempts"""
        logger.bind(task_id=self.task_id).warning(
            f"Retry attempt {attempt}/{max_attempts} for {url} - Error: {str(error)}"
        )

    def log_success(self, url, data_count, processing_time):
        """Log successful scraping"""
        logger.bind(task_id=self.task_id).success(
            f"Successfully scraped {url} - Extracted {data_count} items in {processing_time:.2f}s"
        )

    def log_error(self, url, error, context=None):
        """Log scraping errors"""
        error_msg = f"Error scraping {url}: {str(error)}"
        if context:
            error_msg += f" - Context: {context}"
        logger.bind(task_id=self.task_id).error(error_msg)

    def log_progress(self, current, total, percentage):
        """Log scraping progress"""
        logger.bind(task_id=self.task_id).info(
            f"Progress: {current}/{total} ({percentage:.1f}%)"
        )

    def log_data_extraction(self, selector, count):
        """Log data extraction details"""
        logger.bind(task_id=self.task_id).debug(
            f"Extracted {count} items using selector: {selector}"
        )

    def log_anti_bot_measure(self, measure_type, details):
        """Log anti-bot measures"""
        logger.bind(task_id=self.task_id).debug(
            f"Anti-bot measure: {measure_type} - {details}"
        )

    def log_task_complete(self, total_items, total_time, success_rate):
        """Log task completion"""
        logger.bind(task_id=self.task_id).success(
            f"Task {self.task_id} completed - Items: {total_items}, Time: {total_time:.2f}s, Success Rate: {success_rate:.1f}%"
        )

    def get_task_summary(self):
        """Get a summary of the current task"""
        return {
            "task_id": self.task_id,
            "start_time": datetime.now().isoformat(),
            "log_file": f"{ScrapingConfig.LOG_DIR}/task_{self.task_id}.log"
        }

# Global logger instance
scraping_logger = ScrapingLogger()
