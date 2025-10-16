#!/usr/bin/env python3
"""
Social Media Scraping Examples
This file contains example scripts for scraping different social media platforms
"""

import sys
import json
import time
from datetime import datetime

# Add the current directory to Python path
sys.path.append('.')

from scrapers.social_media_scrapers import SocialMediaScraperFactory
from utils.logger import scraping_logger

def example_twitter_scraping():
    """Example: Scrape Twitter user profile and tweets"""
    print("=== Twitter Scraping Example ===")

    # Create Twitter scraper
    scraper = SocialMediaScraperFactory.create_scraper('twitter', 'example_twitter')

    try:
        # Scrape user profile
        print("Scraping Twitter user profile...")
        profile_results = scraper.scrape_user_profile('elonmusk')
        print(f"Profile data: {json.dumps(profile_results, indent=2)}")

        # Scrape user tweets
        print("\nScraping user tweets...")
        tweets_results = scraper.scrape_user_tweets('elonmusk', max_tweets=5)
        print(f"Tweets data: {json.dumps(tweets_results, indent=2)}")

        # Scrape hashtag
        print("\nScraping hashtag tweets...")
        hashtag_results = scraper.scrape_hashtag('AI', max_tweets=5)
        print(f"Hashtag data: {json.dumps(hashtag_results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def example_instagram_scraping():
    """Example: Scrape Instagram user profile and posts"""
    print("\n=== Instagram Scraping Example ===")

    # Create Instagram scraper
    scraper = SocialMediaScraperFactory.create_scraper('instagram', 'example_instagram')

    try:
        # Scrape user profile
        print("Scraping Instagram user profile...")
        profile_results = scraper.scrape_user_profile('instagram')
        print(f"Profile data: {json.dumps(profile_results, indent=2)}")

        # Scrape user posts
        print("\nScraping user posts...")
        posts_results = scraper.scrape_user_posts('instagram', max_posts=5)
        print(f"Posts data: {json.dumps(posts_results, indent=2)}")

        # Scrape hashtag
        print("\nScraping hashtag posts...")
        hashtag_results = scraper.scrape_hashtag('photography', max_posts=5)
        print(f"Hashtag data: {json.dumps(hashtag_results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def example_facebook_scraping():
    """Example: Scrape Facebook page posts"""
    print("\n=== Facebook Scraping Example ===")

    # Create Facebook scraper
    scraper = SocialMediaScraperFactory.create_scraper('facebook', 'example_facebook')

    try:
        # Scrape page posts
        print("Scraping Facebook page posts...")
        posts_results = scraper.scrape_page_posts('Meta', max_posts=5)
        print(f"Posts data: {json.dumps(posts_results, indent=2)}")

        # Scrape group posts (example)
        print("\nScraping Facebook group posts...")
        group_results = scraper.scrape_group_posts('123456789', max_posts=5)
        print(f"Group posts data: {json.dumps(group_results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def example_linkedin_scraping():
    """Example: Scrape LinkedIn company posts and user profile"""
    print("\n=== LinkedIn Scraping Example ===")

    # Create LinkedIn scraper
    scraper = SocialMediaScraperFactory.create_scraper('linkedin', 'example_linkedin')

    try:
        # Scrape company posts
        print("Scraping LinkedIn company posts...")
        company_results = scraper.scrape_company_posts('microsoft', max_posts=5)
        print(f"Company posts data: {json.dumps(company_results, indent=2)}")

        # Scrape user profile
        print("\nScraping LinkedIn user profile...")
        profile_results = scraper.scrape_user_profile('bill-gates')
        print(f"Profile data: {json.dumps(profile_results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def example_tiktok_scraping():
    """Example: Scrape TikTok user profile and videos"""
    print("\n=== TikTok Scraping Example ===")

    # Create TikTok scraper
    scraper = SocialMediaScraperFactory.create_scraper('tiktok', 'example_tiktok')

    try:
        # Scrape user profile
        print("Scraping TikTok user profile...")
        profile_results = scraper.scrape_user_profile('tiktok')
        print(f"Profile data: {json.dumps(profile_results, indent=2)}")

        # Scrape user videos
        print("\nScraping user videos...")
        videos_results = scraper.scrape_user_videos('tiktok', max_videos=5)
        print(f"Videos data: {json.dumps(videos_results, indent=2)}")

        # Scrape hashtag
        print("\nScraping hashtag videos...")
        hashtag_results = scraper.scrape_hashtag('dance', max_videos=5)
        print(f"Hashtag data: {json.dumps(hashtag_results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def example_youtube_scraping():
    """Example: Scrape YouTube channel videos and search results"""
    print("\n=== YouTube Scraping Example ===")

    # Create YouTube scraper
    scraper = SocialMediaScraperFactory.create_scraper('youtube', 'example_youtube')

    try:
        # Scrape channel videos
        print("Scraping YouTube channel videos...")
        channel_results = scraper.scrape_channel_videos('UCX6OQ3DkcsbYNE6H8uQQuVA', max_videos=5)
        print(f"Channel videos data: {json.dumps(channel_results, indent=2)}")

        # Scrape search results
        print("\nScraping YouTube search results...")
        search_results = scraper.scrape_search_results('artificial intelligence', max_videos=5)
        print(f"Search results data: {json.dumps(search_results, indent=2)}")

        # Scrape video comments
        print("\nScraping YouTube video comments...")
        comments_results = scraper.scrape_video_comments('dQw4w9WgXcQ', max_comments=5)
        print(f"Comments data: {json.dumps(comments_results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def example_batch_scraping():
    """Example: Batch scraping across multiple platforms"""
    print("\n=== Batch Scraping Example ===")

    # Define scraping tasks
    tasks = [
        {'platform': 'twitter', 'username': 'elonmusk', 'type': 'profile'},
        {'platform': 'instagram', 'username': 'instagram', 'type': 'profile'},
        {'platform': 'youtube', 'channel_id': 'UCX6OQ3DkcsbYNE6H8uQQuVA', 'type': 'videos'},
    ]

    all_results = {}

    for task in tasks:
        platform = task['platform']
        print(f"\nScraping {platform}...")

        try:
            scraper = SocialMediaScraperFactory.create_scraper(platform, f'batch_{platform}')

            if task['type'] == 'profile':
                results = scraper.scrape_user_profile(task['username'])
            elif task['type'] == 'videos':
                results = scraper.scrape_channel_videos(task['channel_id'], max_videos=3)
            else:
                continue

            all_results[platform] = results
            print(f"✓ {platform} scraping completed")

            scraper.cleanup()

        except Exception as e:
            print(f"✗ {platform} scraping failed: {e}")
            all_results[platform] = {'error': str(e)}

    print(f"\nBatch scraping summary: {json.dumps(all_results, indent=2)}")

def example_with_anti_bot_measures():
    """Example: Scraping with enhanced anti-bot measures"""
    print("\n=== Anti-Bot Measures Example ===")

    # Create scraper with anti-bot measures
    scraper = SocialMediaScraperFactory.create_scraper('twitter', 'example_anti_bot')

    try:
        # Enable enhanced anti-bot measures
        scraper.session_manager.anti_bot.random_delay(5, 10)  # Longer delays
        scraper.session_manager.rotate_session()  # Rotate session

        print("Scraping with enhanced anti-bot measures...")
        results = scraper.scrape_user_profile('twitter', headless=True)
        print(f"Results: {json.dumps(results, indent=2)}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        scraper.cleanup()

def main():
    """Run all examples"""
    print("Social Media Scraping Examples")
    print("=" * 50)

    # Run individual platform examples
    example_twitter_scraping()
    example_instagram_scraping()
    example_facebook_scraping()
    example_linkedin_scraping()
    example_tiktok_scraping()
    example_youtube_scraping()

    # Run batch scraping example
    example_batch_scraping()

    # Run anti-bot measures example
    example_with_anti_bot_measures()

    print("\n" + "=" * 50)
    print("All examples completed!")

if __name__ == '__main__':
    main()
