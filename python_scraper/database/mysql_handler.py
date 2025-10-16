import pymysql
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from config.settings import ScrapingConfig
from utils.logger import scraping_logger

class MySQLHandler:
    """Handler for MySQL database operations"""

    def __init__(self):
        self.connection = None
        self.config = ScrapingConfig()

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = pymysql.connect(
                host=self.config.DB_HOST,
                port=self.config.DB_PORT,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                database=self.config.DB_NAME,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            scraping_logger.info("MySQL connection established")
            return True

        except Exception as e:
            scraping_logger.log_error("", str(e), "Failed to connect to MySQL")
            return False

    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            scraping_logger.info("MySQL connection closed")

    def create_tables(self):
        """Create necessary tables if they don't exist"""
        try:
            with self.connection.cursor() as cursor:
                # Create scraping_tasks table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS scraping_tasks (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        task_id VARCHAR(255) UNIQUE NOT NULL,
                        url TEXT NOT NULL,
                        method VARCHAR(50) NOT NULL,
                        selectors JSON,
                        status ENUM('pending', 'running', 'completed', 'failed') DEFAULT 'pending',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        started_at TIMESTAMP NULL,
                        completed_at TIMESTAMP NULL,
                        total_items INT DEFAULT 0,
                        success_rate DECIMAL(5,2) DEFAULT 0.00,
                        error_count INT DEFAULT 0,
                        processing_time DECIMAL(10,2) DEFAULT 0.00
                    )
                """)

                # Create scraping_results table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS scraping_results (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        task_id VARCHAR(255) NOT NULL,
                        url TEXT NOT NULL,
                        data JSON,
                        scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        method VARCHAR(50) NOT NULL,
                        INDEX idx_task_id (task_id),
                        INDEX idx_url (url(255)),
                        INDEX idx_scraped_at (scraped_at)
                    )
                """)

                # Create scraping_errors table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS scraping_errors (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        task_id VARCHAR(255) NOT NULL,
                        url TEXT,
                        error_message TEXT,
                        method VARCHAR(50),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_task_id (task_id),
                        INDEX idx_created_at (created_at)
                    )
                """)

                # Create scraping_logs table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS scraping_logs (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        task_id VARCHAR(255) NOT NULL,
                        log_level VARCHAR(20) NOT NULL,
                        message TEXT,
                        context JSON,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_task_id (task_id),
                        INDEX idx_log_level (log_level),
                        INDEX idx_created_at (created_at)
                    )
                """)

            self.connection.commit()
            scraping_logger.info("Database tables created successfully")
            return True

        except Exception as e:
            scraping_logger.log_error("", str(e), "Failed to create database tables")
            return False

    def save_task(self, task_id: str, url: str, method: str, selectors: Dict[str, str]) -> bool:
        """Save scraping task to database"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO scraping_tasks (task_id, url, method, selectors)
                    VALUES (%s, %s, %s, %s)
                """, (task_id, url, method, json.dumps(selectors)))

            self.connection.commit()
            return True

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to save task {task_id}")
            return False

    def update_task_status(self, task_id: str, status: str, **kwargs) -> bool:
        """Update task status and related fields"""
        try:
            update_fields = []
            values = []

            if 'status' in kwargs:
                update_fields.append("status = %s")
                values.append(kwargs['status'])

            if 'started_at' in kwargs:
                update_fields.append("started_at = %s")
                values.append(kwargs['started_at'])

            if 'completed_at' in kwargs:
                update_fields.append("completed_at = %s")
                values.append(kwargs['completed_at'])

            if 'total_items' in kwargs:
                update_fields.append("total_items = %s")
                values.append(kwargs['total_items'])

            if 'success_rate' in kwargs:
                update_fields.append("success_rate = %s")
                values.append(kwargs['success_rate'])

            if 'error_count' in kwargs:
                update_fields.append("error_count = %s")
                values.append(kwargs['error_count'])

            if 'processing_time' in kwargs:
                update_fields.append("processing_time = %s")
                values.append(kwargs['processing_time'])

            if update_fields:
                values.append(task_id)
                query = f"UPDATE scraping_tasks SET {', '.join(update_fields)} WHERE task_id = %s"

                with self.connection.cursor() as cursor:
                    cursor.execute(query, values)

                self.connection.commit()
                return True

            return False

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to update task {task_id}")
            return False

    def save_results(self, task_id: str, results: List[Dict[str, Any]]) -> bool:
        """Save scraping results to database"""
        try:
            with self.connection.cursor() as cursor:
                for result in results:
                    cursor.execute("""
                        INSERT INTO scraping_results (task_id, url, data, method)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        task_id,
                        result.get('url', ''),
                        json.dumps(result),
                        result.get('method', 'unknown')
                    ))

            self.connection.commit()
            scraping_logger.info(f"Saved {len(results)} results for task {task_id}")
            return True

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to save results for task {task_id}")
            return False

    def save_errors(self, task_id: str, errors: List[Dict[str, Any]]) -> bool:
        """Save scraping errors to database"""
        try:
            with self.connection.cursor() as cursor:
                for error in errors:
                    cursor.execute("""
                        INSERT INTO scraping_errors (task_id, url, error_message, method)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        task_id,
                        error.get('url', ''),
                        error.get('error', ''),
                        error.get('method', 'unknown')
                    ))

            self.connection.commit()
            scraping_logger.info(f"Saved {len(errors)} errors for task {task_id}")
            return True

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to save errors for task {task_id}")
            return False

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task information"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM scraping_tasks WHERE task_id = %s
                """, (task_id,))

                return cursor.fetchone()

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to get task {task_id}")
            return None

    def get_task_results(self, task_id: str) -> List[Dict[str, Any]]:
        """Get results for a specific task"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM scraping_results WHERE task_id = %s
                    ORDER BY scraped_at DESC
                """, (task_id,))

                return cursor.fetchall()

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to get results for task {task_id}")
            return []

    def get_task_errors(self, task_id: str) -> List[Dict[str, Any]]:
        """Get errors for a specific task"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM scraping_errors WHERE task_id = %s
                    ORDER BY created_at DESC
                """, (task_id,))

                return cursor.fetchall()

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to get errors for task {task_id}")
            return []

    def get_recent_tasks(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent scraping tasks"""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM scraping_tasks
                    ORDER BY created_at DESC
                    LIMIT %s
                """, (limit,))

                return cursor.fetchall()

        except Exception as e:
            scraping_logger.log_error("", str(e), "Failed to get recent tasks")
            return []

    def delete_task(self, task_id: str) -> bool:
        """Delete task and all related data"""
        try:
            with self.connection.cursor() as cursor:
                # Delete related data first
                cursor.execute("DELETE FROM scraping_results WHERE task_id = %s", (task_id,))
                cursor.execute("DELETE FROM scraping_errors WHERE task_id = %s", (task_id,))
                cursor.execute("DELETE FROM scraping_logs WHERE task_id = %s", (task_id,))

                # Delete task
                cursor.execute("DELETE FROM scraping_tasks WHERE task_id = %s", (task_id,))

            self.connection.commit()
            scraping_logger.info(f"Deleted task {task_id} and all related data")
            return True

        except Exception as e:
            scraping_logger.log_error("", str(e), f"Failed to delete task {task_id}")
            return False

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
