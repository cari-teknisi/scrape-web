import time
import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
from scrapers.base_scraper import BaseScraper
from utils.logger import scraping_logger

class TwitterScraper(BaseScraper):
    """Scraper for Twitter/X platform"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.base_url = "https://twitter.com"

    def scrape_user_profile(self, username: str, **kwargs) -> List[Dict[str, Any]]:
        """Scrape Twitter user profile"""
        url = f"{self.base_url}/{username}"

        selectors = {
            'username': '[data-testid="UserName"] span',
            'display_name': '[data-testid="UserName"] div span',
            'bio': '[data-testid="UserDescription"]',
            'location': '[data-testid="UserLocation"]',
            'website': '[data-testid="UserUrl"] a',
            'join_date': '[data-testid="UserJoinDate"]',
            'following_count': '[data-testid="UserFollowStats"] a[href*="/following"] span',
            'followers_count': '[data-testid="UserFollowStats"] a[href*="/followers"] span',
            'tweets_count': '[data-testid="UserFollowStats"] a[href*="/status"] span'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_user_tweets(self, username: str, max_tweets: int = 20, **kwargs) -> List[Dict[str, Any]]:
        """Scrape user tweets"""
        url = f"{self.base_url}/{username}"

        selectors = {
            'tweet_text': '[data-testid="tweetText"]',
            'tweet_id': '[data-testid="tweet"]',
            'timestamp': 'time',
            'likes_count': '[data-testid="like"] span',
            'retweets_count': '[data-testid="retweet"] span',
            'replies_count': '[data-testid="reply"] span',
            'media': '[data-testid="tweetPhoto"] img'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_hashtag(self, hashtag: str, max_tweets: int = 20, **kwargs) -> List[Dict[str, Any]]:
        """Scrape tweets by hashtag"""
        url = f"{self.base_url}/hashtag/{hashtag}"

        selectors = {
            'tweet_text': '[data-testid="tweetText"]',
            'username': '[data-testid="User-Name"] a',
            'display_name': '[data-testid="User-Name"] span',
            'timestamp': 'time',
            'likes_count': '[data-testid="like"] span',
            'retweets_count': '[data-testid="retweet"] span',
            'replies_count': '[data-testid="reply"] span'
        }

        return self.scrape(url, selectors, **kwargs)

class InstagramScraper(BaseScraper):
    """Scraper for Instagram platform"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.base_url = "https://www.instagram.com"

    def scrape_user_profile(self, username: str, **kwargs) -> List[Dict[str, Any]]:
        """Scrape Instagram user profile"""
        url = f"{self.base_url}/{username}"

        selectors = {
            'username': 'h2',
            'display_name': 'h1',
            'bio': 'h1 + div',
            'website': 'a[target="_blank"]',
            'posts_count': 'li:nth-child(1) span',
            'followers_count': 'li:nth-child(2) span',
            'following_count': 'li:nth-child(3) span',
            'profile_pic': 'img[alt*="profile picture"]'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_user_posts(self, username: str, max_posts: int = 12, **kwargs) -> List[Dict[str, Any]]:
        """Scrape user posts"""
        url = f"{self.base_url}/{username}"

        selectors = {
            'post_image': 'img[alt*="Photo by"]',
            'post_caption': 'div[data-testid="post-caption"]',
            'likes_count': 'section span',
            'comments_count': 'ul li span',
            'timestamp': 'time',
            'post_url': 'a[href*="/p/"]'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_hashtag(self, hashtag: str, max_posts: int = 12, **kwargs) -> List[Dict[str, Any]]:
        """Scrape posts by hashtag"""
        url = f"{self.base_url}/explore/tags/{hashtag}"

        selectors = {
            'post_image': 'img[alt*="Photo by"]',
            'post_caption': 'div[data-testid="post-caption"]',
            'username': 'a[href^="/"]',
            'likes_count': 'section span',
            'post_url': 'a[href*="/p/"]'
        }

        return self.scrape(url, selectors, **kwargs)

class FacebookScraper(BaseScraper):
    """Scraper for Facebook platform"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.base_url = "https://www.facebook.com"

    def scrape_page_posts(self, page_username: str, max_posts: int = 10, **kwargs) -> List[Dict[str, Any]]:
        """Scrape Facebook page posts"""
        url = f"{self.base_url}/{page_username}"

        selectors = {
            'post_text': '[data-testid="post_message"]',
            'post_author': '[data-testid="post_author"]',
            'timestamp': 'abbr',
            'likes_count': '[data-testid="UFI2ReactionsCount/root"]',
            'comments_count': '[data-testid="UFI2CommentsCount/root"]',
            'shares_count': '[data-testid="UFI2SharesCount/root"]',
            'post_image': 'img[data-testid="post_image"]'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_group_posts(self, group_id: str, max_posts: int = 10, **kwargs) -> List[Dict[str, Any]]:
        """Scrape Facebook group posts"""
        url = f"{self.base_url}/groups/{group_id}"

        selectors = {
            'post_text': '[data-testid="post_message"]',
            'post_author': '[data-testid="post_author"]',
            'timestamp': 'abbr',
            'likes_count': '[data-testid="UFI2ReactionsCount/root"]',
            'comments_count': '[data-testid="UFI2CommentsCount/root"]',
            'shares_count': '[data-testid="UFI2SharesCount/root"]'
        }

        return self.scrape(url, selectors, **kwargs)

class LinkedInScraper(BaseScraper):
    """Scraper for LinkedIn platform"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.base_url = "https://www.linkedin.com"

    def scrape_company_posts(self, company_name: str, max_posts: int = 10, **kwargs) -> List[Dict[str, Any]]:
        """Scrape LinkedIn company posts"""
        url = f"{self.base_url}/company/{company_name}/posts"

        selectors = {
            'post_text': '.feed-shared-text',
            'post_author': '.feed-shared-actor__name',
            'timestamp': '.feed-shared-actor__sub-description',
            'likes_count': '.social-details-social-counts__reactions-count',
            'comments_count': '.social-details-social-counts__comments',
            'shares_count': '.social-details-social-counts__shares'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_user_profile(self, username: str, **kwargs) -> List[Dict[str, Any]]:
        """Scrape LinkedIn user profile"""
        url = f"{self.base_url}/in/{username}"

        selectors = {
            'name': '.text-heading-xlarge',
            'headline': '.text-body-medium',
            'location': '.text-body-small',
            'about': '.pv-shared-text-with-see-more',
            'experience': '.experience__company-name',
            'education': '.education__school-name',
            'skills': '.skill-categories-entity__name-text'
        }

        return self.scrape(url, selectors, **kwargs)

class TikTokScraper(BaseScraper):
    """Scraper for TikTok platform"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.base_url = "https://www.tiktok.com"

    def scrape_user_profile(self, username: str, **kwargs) -> List[Dict[str, Any]]:
        """Scrape TikTok user profile"""
        url = f"{self.base_url}/@{username}"

        selectors = {
            'username': '[data-e2e="user-title"]',
            'display_name': '[data-e2e="user-subtitle"]',
            'bio': '[data-e2e="user-bio"]',
            'followers_count': '[data-e2e="followers-count"]',
            'following_count': '[data-e2e="following-count"]',
            'likes_count': '[data-e2e="likes-count"]',
            'video_count': '[data-e2e="video-count"]'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_user_videos(self, username: str, max_videos: int = 20, **kwargs) -> List[Dict[str, Any]]:
        """Scrape user videos"""
        url = f"{self.base_url}/@{username}"

        selectors = {
            'video_caption': '[data-e2e="video-caption"]',
            'video_url': 'a[href*="/video/"]',
            'likes_count': '[data-e2e="like-count"]',
            'comments_count': '[data-e2e="comment-count"]',
            'shares_count': '[data-e2e="share-count"]',
            'timestamp': 'time'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_hashtag(self, hashtag: str, max_videos: int = 20, **kwargs) -> List[Dict[str, Any]]:
        """Scrape videos by hashtag"""
        url = f"{self.base_url}/tag/{hashtag}"

        selectors = {
            'video_caption': '[data-e2e="video-caption"]',
            'username': '[data-e2e="user-title"]',
            'likes_count': '[data-e2e="like-count"]',
            'comments_count': '[data-e2e="comment-count"]',
            'shares_count': '[data-e2e="share-count"]'
        }

        return self.scrape(url, selectors, **kwargs)

class YouTubeScraper(BaseScraper):
    """Scraper for YouTube platform"""

    def __init__(self, task_id: str = None):
        super().__init__(task_id)
        self.base_url = "https://www.youtube.com"

    def scrape_channel_videos(self, channel_id: str, max_videos: int = 20, **kwargs) -> List[Dict[str, Any]]:
        """Scrape YouTube channel videos"""
        url = f"{self.base_url}/channel/{channel_id}/videos"

        selectors = {
            'video_title': '#video-title',
            'video_url': 'a#video-title',
            'channel_name': '#channel-name a',
            'view_count': '#metadata-line span',
            'upload_date': '#metadata-line span:last-child',
            'video_duration': '.ytp-time-duration',
            'video_thumbnail': '#img'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_search_results(self, query: str, max_videos: int = 20, **kwargs) -> List[Dict[str, Any]]:
        """Scrape YouTube search results"""
        url = f"{self.base_url}/results?search_query={query}"

        selectors = {
            'video_title': '#video-title',
            'video_url': 'a#video-title',
            'channel_name': '#channel-name a',
            'view_count': '#metadata-line span',
            'upload_date': '#metadata-line span:last-child',
            'video_description': '#description-text'
        }

        return self.scrape(url, selectors, **kwargs)

    def scrape_video_comments(self, video_id: str, max_comments: int = 50, **kwargs) -> List[Dict[str, Any]]:
        """Scrape YouTube video comments"""
        url = f"{self.base_url}/watch?v={video_id}"

        selectors = {
            'comment_text': '#content-text',
            'comment_author': '#author-text a',
            'comment_likes': '#vote-count-middle',
            'comment_timestamp': '#header-author #published-time-text',
            'reply_count': '#reply-count'
        }

        return self.scrape(url, selectors, **kwargs)

class SocialMediaScraperFactory:
    """Factory for creating social media scrapers"""

    SCRAPERS = {
        'twitter': TwitterScraper,
        'instagram': InstagramScraper,
        'facebook': FacebookScraper,
        'linkedin': LinkedInScraper,
        'tiktok': TikTokScraper,
        'youtube': YouTubeScraper
    }

    @classmethod
    def create_scraper(cls, platform: str, task_id: str = None):
        """Create a social media scraper instance"""
        if platform not in cls.SCRAPERS:
            raise ValueError(f"Unsupported platform: {platform}")

        scraper_class = cls.SCRAPERS[platform]
        return scraper_class(task_id=task_id)

    @classmethod
    def get_supported_platforms(cls):
        """Get list of supported social media platforms"""
        return list(cls.SCRAPERS.keys())

    @classmethod
    def get_platform_info(cls):
        """Get information about each platform"""
        return {
            'twitter': {
                'name': 'Twitter/X',
                'description': 'Microblogging and social networking platform',
                'features': ['User profiles', 'Tweets', 'Hashtags', 'Replies', 'Retweets'],
                'rate_limits': 'Strict rate limiting, requires authentication for most features'
            },
            'instagram': {
                'name': 'Instagram',
                'description': 'Photo and video sharing social networking platform',
                'features': ['User profiles', 'Posts', 'Stories', 'Hashtags', 'Reels'],
                'rate_limits': 'Moderate rate limiting, some features require login'
            },
            'facebook': {
                'name': 'Facebook',
                'description': 'Social networking platform',
                'features': ['Pages', 'Groups', 'Posts', 'Comments', 'Reactions'],
                'rate_limits': 'Strict rate limiting, most content requires authentication'
            },
            'linkedin': {
                'name': 'LinkedIn',
                'description': 'Professional networking platform',
                'features': ['Profiles', 'Company pages', 'Posts', 'Articles'],
                'rate_limits': 'Strict rate limiting, requires authentication'
            },
            'tiktok': {
                'name': 'TikTok',
                'description': 'Video sharing social networking platform',
                'features': ['User profiles', 'Videos', 'Hashtags', 'Comments'],
                'rate_limits': 'Moderate rate limiting, some content may be region-restricted'
            },
            'youtube': {
                'name': 'YouTube',
                'description': 'Video sharing platform',
                'features': ['Channels', 'Videos', 'Comments', 'Playlists'],
                'rate_limits': 'Moderate rate limiting, public content accessible'
            }
        }
