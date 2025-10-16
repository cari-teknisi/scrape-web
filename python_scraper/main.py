#!/usr/bin/env python3
"""
Main entry point for the Python social media scraping engine
This script can be called from Laravel to perform social media scraping operations
"""

import sys
import json
import argparse
import time
from typing import Dict, Any, List
from datetime import datetime

# Add the current directory to Python path
sys.path.append('.')

from scrapers.social_media_scrapers import SocialMediaScraperFactory
from database.mysql_handler import MySQLHandler
from utils.logger import scraping_logger
from config.settings import ScrapingConfig

def scrape_social_media_profile(platform: str, username: str, task_id: str = None,
                               save_to_db: bool = True, **kwargs) -> Dict[str, Any]:
    """
    Scrape social media user profile

    Args:
        platform: Social media platform (twitter, instagram, facebook, linkedin, tiktok, youtube)
        username: Username or identifier
        task_id: Unique task identifier
        save_to_db: Whether to save results to database
        **kwargs: Additional arguments for the scraper

    Returns:
        Dictionary containing scraping results and metadata
    """
    if not task_id:
        task_id = f"social_{platform}_{int(time.time())}"

    scraping_logger.info(f"Starting social media profile scraping task {task_id} for {platform}: {username}")

    try:
        # Create platform-specific scraper
        scraper = SocialMediaScraperFactory.create_scraper(platform, task_id)

        # Scrape profile based on platform
        if platform == 'twitter':
            results = scraper.scrape_user_profile(username, **kwargs)
        elif platform == 'instagram':
            results = scraper.scrape_user_profile(username, **kwargs)
        elif platform == 'facebook':
            results = scraper.scrape_page_posts(username, **kwargs)
        elif platform == 'linkedin':
            results = scraper.scrape_user_profile(username, **kwargs)
        elif platform == 'tiktok':
            results = scraper.scrape_user_profile(username, **kwargs)
        elif platform == 'youtube':
            results = scraper.scrape_channel_videos(username, **kwargs)
        else:
            raise ValueError(f"Unsupported platform: {platform}")

        # Save to database if requested
        if save_to_db and results:
            with MySQLHandler() as db:
                # Save task
                db.save_task(task_id, f"{platform}:{username}", platform, {"username": username})

                # Update task status
                db.update_task_status(task_id, 'completed',
                                    total_items=len(results),
                                    success_rate=100.0,
                                    error_count=0,
                                    processing_time=time.time() - time.time())

                # Save results
                if results:
                    db.save_results(task_id, results)

        return {
            'success': True,
            'platform': platform,
            'username': username,
            'results': results,
            'statistics': {
                'total_items': len(results),
                'platform': platform,
                'task_id': task_id
            }
        }

    except Exception as e:
        scraping_logger.log_error(f"{platform}:{username}", str(e), f"Social media scraping failed for task {task_id}")
        return {
            'success': False,
            'platform': platform,
            'username': username,
            'error': str(e),
            'results': [],
            'statistics': {}
        }

def scrape_social_media_content(platform: str, content_type: str, target: str,
                               max_items: int = 20, task_id: str = None,
                               save_to_db: bool = True, **kwargs) -> Dict[str, Any]:
    """
    Scrape social media content (posts, tweets, videos, etc.)

    Args:
        platform: Social media platform
        content_type: Type of content (tweets, posts, videos, hashtag)
        target: Target username, hashtag, or identifier
        max_items: Maximum number of items to scrape
        task_id: Unique task identifier
        save_to_db: Whether to save results to database
        **kwargs: Additional arguments for the scraper

    Returns:
        Dictionary containing scraping results and metadata
    """
    if not task_id:
        task_id = f"social_{platform}_{content_type}_{int(time.time())}"

    scraping_logger.info(f"Starting social media content scraping task {task_id} for {platform} {content_type}: {target}")

    try:
        # Create platform-specific scraper
        scraper = SocialMediaScraperFactory.create_scraper(platform, task_id)

        # Scrape content based on platform and content type
        if platform == 'twitter':
            if content_type == 'tweets':
                results = scraper.scrape_user_tweets(target, max_items, **kwargs)
            elif content_type == 'hashtag':
                results = scraper.scrape_hashtag(target, max_items, **kwargs)
            else:
                raise ValueError(f"Unsupported content type for Twitter: {content_type}")

        elif platform == 'instagram':
            if content_type == 'posts':
                results = scraper.scrape_user_posts(target, max_items, **kwargs)
            elif content_type == 'hashtag':
                results = scraper.scrape_hashtag(target, max_items, **kwargs)
            else:
                raise ValueError(f"Unsupported content type for Instagram: {content_type}")

        elif platform == 'facebook':
            if content_type == 'posts':
                results = scraper.scrape_page_posts(target, max_items, **kwargs)
            elif content_type == 'group_posts':
                results = scraper.scrape_group_posts(target, max_items, **kwargs)
            else:
                raise ValueError(f"Unsupported content type for Facebook: {content_type}")

        elif platform == 'linkedin':
            if content_type == 'company_posts':
                results = scraper.scrape_company_posts(target, max_items, **kwargs)
            else:
                raise ValueError(f"Unsupported content type for LinkedIn: {content_type}")

        elif platform == 'tiktok':
            if content_type == 'videos':
                results = scraper.scrape_user_videos(target, max_items, **kwargs)
            elif content_type == 'hashtag':
                results = scraper.scrape_hashtag(target, max_items, **kwargs)
            else:
                raise ValueError(f"Unsupported content type for TikTok: {content_type}")

        elif platform == 'youtube':
            if content_type == 'videos':
                results = scraper.scrape_channel_videos(target, max_items, **kwargs)
            elif content_type == 'search':
                results = scraper.scrape_search_results(target, max_items, **kwargs)
            elif content_type == 'comments':
                results = scraper.scrape_video_comments(target, max_items, **kwargs)
            else:
                raise ValueError(f"Unsupported content type for YouTube: {content_type}")
        else:
            raise ValueError(f"Unsupported platform: {platform}")

        # Save to database if requested
        if save_to_db and results:
            with MySQLHandler() as db:
                # Save task
                db.save_task(task_id, f"{platform}:{content_type}:{target}", platform,
                           {"content_type": content_type, "target": target, "max_items": max_items})

                # Update task status
                db.update_task_status(task_id, 'completed',
                                    total_items=len(results),
                                    success_rate=100.0,
                                    error_count=0,
                                    processing_time=time.time() - time.time())

                # Save results
                if results:
                    db.save_results(task_id, results)

        return {
            'success': True,
            'platform': platform,
            'content_type': content_type,
            'target': target,
            'results': results,
            'statistics': {
                'total_items': len(results),
                'platform': platform,
                'content_type': content_type,
                'task_id': task_id
            }
        }

    except Exception as e:
        scraping_logger.log_error(f"{platform}:{content_type}:{target}", str(e),
                                f"Social media content scraping failed for task {task_id}")
        return {
            'success': False,
            'platform': platform,
            'content_type': content_type,
            'target': target,
            'error': str(e),
            'results': [],
            'statistics': {}
        }

def get_supported_platforms() -> Dict[str, Any]:
    """
    Get information about supported social media platforms

    Returns:
        Dictionary containing platform information
    """
    try:
        return {
            'success': True,
            'platforms': SocialMediaScraperFactory.get_supported_platforms(),
            'platform_info': SocialMediaScraperFactory.get_platform_info()
        }
    except Exception as e:
        scraping_logger.log_error("", str(e), "Failed to get supported platforms")
        return {
            'success': False,
            'error': str(e),
            'platforms': [],
            'platform_info': {}
        }

def get_task_status(task_id: str) -> Dict[str, Any]:
    """
    Get status of a scraping task

    Args:
        task_id: Task identifier

    Returns:
        Dictionary containing task status and information
    """
    try:
        with MySQLHandler() as db:
            task = db.get_task(task_id)
            if not task:
                return {'status': 'not_found', 'message': f'Task {task_id} not found'}

            results = db.get_task_results(task_id)
            errors = db.get_task_errors(task_id)

            return {
                'status': 'found',
                'task': task,
                'results_count': len(results),
                'errors_count': len(errors),
                'recent_results': results[:5],  # Last 5 results
                'recent_errors': errors[:5]     # Last 5 errors
            }

    except Exception as e:
        scraping_logger.log_error("", str(e), f"Failed to get status for task {task_id}")
        return {'status': 'error', 'error': str(e)}

def main():
    """Main function for command-line usage"""
    parser = argparse.ArgumentParser(description='Python Social Media Scraping Engine')
    parser.add_argument('--action', required=True,
                       choices=['scrape_profile', 'scrape_content', 'get_status', 'get_platforms'],
                       help='Action to perform')
    parser.add_argument('--platform',
                       choices=['twitter', 'instagram', 'facebook', 'linkedin', 'tiktok', 'youtube'],
                       help='Social media platform')
    parser.add_argument('--username', help='Username or identifier')
    parser.add_argument('--content_type',
                       choices=['tweets', 'posts', 'videos', 'hashtag', 'group_posts', 'company_posts', 'search', 'comments'],
                       help='Type of content to scrape')
    parser.add_argument('--target', help='Target username, hashtag, or identifier')
    parser.add_argument('--max_items', type=int, default=20, help='Maximum number of items to scrape')
    parser.add_argument('--task_id', help='Task identifier')
    parser.add_argument('--save_to_db', action='store_true', default=True,
                       help='Save results to database')

    args = parser.parse_args()

    try:
        if args.action == 'scrape_profile':
            if not args.platform or not args.username:
                print(json.dumps({'error': 'Platform and username are required for scrape_profile action'}))
                return

            result = scrape_social_media_profile(args.platform, args.username, args.task_id, args.save_to_db)
            print(json.dumps(result, indent=2))

        elif args.action == 'scrape_content':
            if not args.platform or not args.content_type or not args.target:
                print(json.dumps({'error': 'Platform, content_type, and target are required for scrape_content action'}))
                return

            result = scrape_social_media_content(args.platform, args.content_type, args.target,
                                               args.max_items, args.task_id, args.save_to_db)
            print(json.dumps(result, indent=2))

        elif args.action == 'get_status':
            if not args.task_id:
                print(json.dumps({'error': 'Task ID is required for get_status action'}))
                return

            result = get_task_status(args.task_id)
            print(json.dumps(result, indent=2))

        elif args.action == 'get_platforms':
            result = get_supported_platforms()
            print(json.dumps(result, indent=2))

    except Exception as e:
        print(json.dumps({'error': str(e)}))

if __name__ == '__main__':
    main()
