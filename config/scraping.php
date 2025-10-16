<?php

return [
    /*
    |--------------------------------------------------------------------------
    | Python Configuration
    |--------------------------------------------------------------------------
    |
    | Configuration for Python scraping engine
    |
    */
    'python_path' => env('PYTHON_PATH', 'python3'),

    /*
    |--------------------------------------------------------------------------
    | Social Media Platforms
    |--------------------------------------------------------------------------
    |
    | Supported social media platforms and their configurations
    |
    */
    'social_media_platforms' => [
        'twitter' => [
            'name' => 'Twitter/X',
            'description' => 'Microblogging and social networking platform',
            'base_url' => 'https://twitter.com',
            'features' => ['User profiles', 'Tweets', 'Hashtags', 'Replies', 'Retweets'],
            'rate_limits' => 'Strict rate limiting, requires authentication for most features',
            'timeout' => 60,
            'max_retries' => 3,
        ],
        'instagram' => [
            'name' => 'Instagram',
            'description' => 'Photo and video sharing social networking platform',
            'base_url' => 'https://www.instagram.com',
            'features' => ['User profiles', 'Posts', 'Stories', 'Hashtags', 'Reels'],
            'rate_limits' => 'Moderate rate limiting, some features require login',
            'timeout' => 60,
            'max_retries' => 3,
        ],
        'facebook' => [
            'name' => 'Facebook',
            'description' => 'Social networking platform',
            'base_url' => 'https://www.facebook.com',
            'features' => ['Pages', 'Groups', 'Posts', 'Comments', 'Reactions'],
            'rate_limits' => 'Strict rate limiting, most content requires authentication',
            'timeout' => 60,
            'max_retries' => 3,
        ],
        'linkedin' => [
            'name' => 'LinkedIn',
            'description' => 'Professional networking platform',
            'base_url' => 'https://www.linkedin.com',
            'features' => ['Profiles', 'Company pages', 'Posts', 'Articles'],
            'rate_limits' => 'Strict rate limiting, requires authentication',
            'timeout' => 60,
            'max_retries' => 3,
        ],
        'tiktok' => [
            'name' => 'TikTok',
            'description' => 'Video sharing social networking platform',
            'base_url' => 'https://www.tiktok.com',
            'features' => ['User profiles', 'Videos', 'Hashtags', 'Comments'],
            'rate_limits' => 'Moderate rate limiting, some content may be region-restricted',
            'timeout' => 60,
            'max_retries' => 3,
        ],
        'youtube' => [
            'name' => 'YouTube',
            'description' => 'Video sharing platform',
            'base_url' => 'https://www.youtube.com',
            'features' => ['Channels', 'Videos', 'Comments', 'Playlists'],
            'rate_limits' => 'Moderate rate limiting, public content accessible',
            'timeout' => 60,
            'max_retries' => 3,
        ],
    ],

    /*
    |--------------------------------------------------------------------------
    | Content Types
    |--------------------------------------------------------------------------
    |
    | Available content types for each platform
    |
    */
    'content_types' => [
        'twitter' => ['tweets', 'hashtag'],
        'instagram' => ['posts', 'hashtag'],
        'facebook' => ['posts', 'group_posts'],
        'linkedin' => ['company_posts'],
        'tiktok' => ['videos', 'hashtag'],
        'youtube' => ['videos', 'search', 'comments']
    ],

    /*
    |--------------------------------------------------------------------------
    | Anti-Bot Configuration
    |--------------------------------------------------------------------------
    |
    | Settings for avoiding detection on social media platforms
    |
    */
    'anti_bot' => [
        'enabled' => env('SCRAPING_ANTI_BOT', true),
        'user_agent_rotation' => true,
        'proxy_rotation' => env('SCRAPING_USE_PROXIES', false),
        'random_delays' => true,
        'min_delay' => 2,
        'max_delay' => 8,
        'rate_limit' => [
            'requests_per_minute' => 30,
            'requests_per_hour' => 500,
        ],
        'session_rotation' => true,
        'session_rotation_interval' => 50, // requests
    ],

    /*
    |--------------------------------------------------------------------------
    | Database Configuration
    |--------------------------------------------------------------------------
    |
    | Database settings for storing social media scraping results
    |
    */
    'database' => [
        'connection' => env('SCRAPING_DB_CONNECTION', 'mysql'),
        'tables' => [
            'tasks' => 'scraping_tasks',
            'results' => 'scraping_results',
            'errors' => 'scraping_errors',
            'logs' => 'scraping_logs',
        ],
    ],

    /*
    |--------------------------------------------------------------------------
    | Output Configuration
    |--------------------------------------------------------------------------
    |
    | Settings for output formats and storage
    |
    */
    'output' => [
        'formats' => ['json', 'csv', 'excel'],
        'default_format' => 'json',
        'storage_path' => storage_path('app/scraping/social_media'),
        'log_path' => storage_path('logs/scraping/social_media'),
    ],

    /*
    |--------------------------------------------------------------------------
    | Queue Configuration
    |--------------------------------------------------------------------------
    |
    | Queue settings for background processing
    |
    */
    'queue' => [
        'enabled' => env('SCRAPING_QUEUE_ENABLED', false),
        'connection' => env('SCRAPING_QUEUE_CONNECTION', 'default'),
        'queue_name' => env('SCRAPING_QUEUE_NAME', 'social_media_scraping'),
    ],

    /*
    |--------------------------------------------------------------------------
    | Logging Configuration
    |--------------------------------------------------------------------------
    |
    | Logging settings for social media scraping operations
    |
    */
    'logging' => [
        'enabled' => env('SCRAPING_LOGGING_ENABLED', true),
        'level' => env('SCRAPING_LOG_LEVEL', 'info'),
        'channels' => ['daily', 'slack'],
        'retention_days' => 30,
        'social_media_specific' => true,
    ],

    /*
    |--------------------------------------------------------------------------
    | Security Configuration
    |--------------------------------------------------------------------------
    |
    | Security settings for social media scraping operations
    |
    */
    'security' => [
        'allowed_platforms' => env('SCRAPING_ALLOWED_PLATFORMS', 'twitter,instagram,facebook,linkedin,tiktok,youtube'),
        'blocked_domains' => env('SCRAPING_BLOCKED_DOMAINS', ''),
        'max_items_per_request' => env('SCRAPING_MAX_ITEMS', 100),
        'max_execution_time' => env('SCRAPING_MAX_EXECUTION_TIME', 300),
        'require_authentication' => env('SCRAPING_REQUIRE_AUTH', false),
    ],

    /*
    |--------------------------------------------------------------------------
    | Cache Configuration
    |--------------------------------------------------------------------------
    |
    | Cache settings for social media scraping results
    |
    */
    'cache' => [
        'enabled' => env('SCRAPING_CACHE_ENABLED', true),
        'ttl' => env('SCRAPING_CACHE_TTL', 1800), // 30 minutes
        'prefix' => 'social_media:',
    ],

    /*
    |--------------------------------------------------------------------------
    | Platform-Specific Settings
    |--------------------------------------------------------------------------
    |
    | Platform-specific configurations
    |
    */
    'platform_settings' => [
        'twitter' => [
            'require_auth' => true,
            'api_rate_limit' => 300, // requests per 15 minutes
            'max_tweets_per_request' => 100,
        ],
        'instagram' => [
            'require_auth' => false,
            'api_rate_limit' => 200, // requests per hour
            'max_posts_per_request' => 50,
        ],
        'facebook' => [
            'require_auth' => true,
            'api_rate_limit' => 200, // requests per hour
            'max_posts_per_request' => 25,
        ],
        'linkedin' => [
            'require_auth' => true,
            'api_rate_limit' => 100, // requests per day
            'max_posts_per_request' => 20,
        ],
        'tiktok' => [
            'require_auth' => false,
            'api_rate_limit' => 1000, // requests per hour
            'max_videos_per_request' => 30,
        ],
        'youtube' => [
            'require_auth' => false,
            'api_rate_limit' => 10000, // requests per day
            'max_videos_per_request' => 50,
        ],
    ],
];
