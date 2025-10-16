<?php

namespace App\Services;

use Illuminate\Support\Facades\Log;
use Symfony\Component\Process\Process;
use Symfony\Component\Process\Exception\ProcessFailedException;
use Illuminate\Support\Str;

class SocialMediaScrapingService
{
    private string $pythonPath;
    private string $scriptPath;
    private string $workingDirectory;

    public function __construct()
    {
        $this->pythonPath = config('scraping.python_path', 'python3');
        $this->scriptPath = base_path('python_scraper/main.py');
        $this->workingDirectory = base_path('python_scraper');
    }

    /**
     * Scrape social media user profile
     */
    public function scrapeProfile(string $platform, string $username, ?string $taskId = null): array
    {
        $taskId = $taskId ?? 'laravel_social_' . Str::uuid();

        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'scrape_profile',
                '--platform', $platform,
                '--username', $username,
                '--task_id', $taskId,
                '--save_to_db'
            ], $this->workingDirectory);

            $process->setTimeout(300); // 5 minutes timeout
            $process->run();

            if (!$process->isSuccessful()) {
                throw new ProcessFailedException($process);
            }

            $output = $process->getOutput();
            $result = json_decode($output, true);

            if (json_last_error() !== JSON_ERROR_NONE) {
                throw new \Exception('Invalid JSON response from Python script: ' . $output);
            }

            Log::info('Social media profile scraping completed', [
                'task_id' => $taskId,
                'platform' => $platform,
                'username' => $username,
                'success' => $result['success'] ?? false
            ]);

            return $result;

        } catch (\Exception $e) {
            Log::error('Social media profile scraping failed', [
                'task_id' => $taskId,
                'platform' => $platform,
                'username' => $username,
                'error' => $e->getMessage()
            ]);

            return [
                'success' => false,
                'platform' => $platform,
                'username' => $username,
                'error' => $e->getMessage(),
                'results' => [],
                'statistics' => []
            ];
        }
    }

    /**
     * Scrape social media content (posts, tweets, videos, etc.)
     */
    public function scrapeContent(string $platform, string $contentType, string $target,
                                 int $maxItems = 20, ?string $taskId = null): array
    {
        $taskId = $taskId ?? 'laravel_social_' . Str::uuid();

        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'scrape_content',
                '--platform', $platform,
                '--content_type', $contentType,
                '--target', $target,
                '--max_items', (string) $maxItems,
                '--task_id', $taskId,
                '--save_to_db'
            ], $this->workingDirectory);

            $process->setTimeout(600); // 10 minutes timeout
            $process->run();

            if (!$process->isSuccessful()) {
                throw new ProcessFailedException($process);
            }

            $output = $process->getOutput();
            $result = json_decode($output, true);

            if (json_last_error() !== JSON_ERROR_NONE) {
                throw new \Exception('Invalid JSON response from Python script: ' . $output);
            }

            Log::info('Social media content scraping completed', [
                'task_id' => $taskId,
                'platform' => $platform,
                'content_type' => $contentType,
                'target' => $target,
                'success' => $result['success'] ?? false
            ]);

            return $result;

        } catch (\Exception $e) {
            Log::error('Social media content scraping failed', [
                'task_id' => $taskId,
                'platform' => $platform,
                'content_type' => $contentType,
                'target' => $target,
                'error' => $e->getMessage()
            ]);

            return [
                'success' => false,
                'platform' => $platform,
                'content_type' => $contentType,
                'target' => $target,
                'error' => $e->getMessage(),
                'results' => [],
                'statistics' => []
            ];
        }
    }

    /**
     * Get supported social media platforms
     */
    public function getSupportedPlatforms(): array
    {
        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'get_platforms'
            ], $this->workingDirectory);

            $process->setTimeout(30);
            $process->run();

            if (!$process->isSuccessful()) {
                throw new ProcessFailedException($process);
            }

            $output = $process->getOutput();
            $result = json_decode($output, true);

            if (json_last_error() !== JSON_ERROR_NONE) {
                throw new \Exception('Invalid JSON response from Python script: ' . $output);
            }

            return $result;

        } catch (\Exception $e) {
            Log::error('Failed to get supported platforms', [
                'error' => $e->getMessage()
            ]);

            return [
                'success' => false,
                'error' => $e->getMessage(),
                'platforms' => [],
                'platform_info' => []
            ];
        }
    }

    /**
     * Get task status
     */
    public function getTaskStatus(string $taskId): array
    {
        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'get_status',
                '--task_id', $taskId
            ], $this->workingDirectory);

            $process->setTimeout(30);
            $process->run();

            if (!$process->isSuccessful()) {
                throw new ProcessFailedException($process);
            }

            $output = $process->getOutput();
            $result = json_decode($output, true);

            if (json_last_error() !== JSON_ERROR_NONE) {
                throw new \Exception('Invalid JSON response from Python script: ' . $output);
            }

            return $result;

        } catch (\Exception $e) {
            Log::error('Failed to get task status', [
                'task_id' => $taskId,
                'error' => $e->getMessage()
            ]);

            return [
                'status' => 'error',
                'error' => $e->getMessage()
            ];
        }
    }

    /**
     * Get platform-specific content types
     */
    public function getContentTypesForPlatform(string $platform): array
    {
        $contentTypes = [
            'twitter' => ['tweets', 'hashtag'],
            'instagram' => ['posts', 'hashtag'],
            'facebook' => ['posts', 'group_posts'],
            'linkedin' => ['company_posts'],
            'tiktok' => ['videos', 'hashtag'],
            'youtube' => ['videos', 'search', 'comments']
        ];

        return $contentTypes[$platform] ?? [];
    }

    /**
     * Get social media scraping statistics
     */
    public function getStatistics(): array
    {
        try {
            // Get recent tasks from database
            $recentTasks = \DB::table('scraping_tasks')
                ->where('method', 'like', '%twitter%')
                ->orWhere('method', 'like', '%instagram%')
                ->orWhere('method', 'like', '%facebook%')
                ->orWhere('method', 'like', '%linkedin%')
                ->orWhere('method', 'like', '%tiktok%')
                ->orWhere('method', 'like', '%youtube%')
                ->orderBy('created_at', 'desc')
                ->limit(10)
                ->get();

            $stats = [
                'total_tasks' => \DB::table('scraping_tasks')->count(),
                'social_media_tasks' => \DB::table('scraping_tasks')
                    ->whereIn('method', ['twitter', 'instagram', 'facebook', 'linkedin', 'tiktok', 'youtube'])
                    ->count(),
                'completed_tasks' => \DB::table('scraping_tasks')->where('status', 'completed')->count(),
                'failed_tasks' => \DB::table('scraping_tasks')->where('status', 'failed')->count(),
                'total_results' => \DB::table('scraping_results')->count(),
                'total_errors' => \DB::table('scraping_errors')->count(),
                'recent_tasks' => $recentTasks
            ];

            return $stats;

        } catch (\Exception $e) {
            Log::error('Failed to get statistics', [
                'error' => $e->getMessage()
            ]);

            return [
                'error' => $e->getMessage(),
                'total_tasks' => 0,
                'social_media_tasks' => 0,
                'completed_tasks' => 0,
                'failed_tasks' => 0,
                'total_results' => 0,
                'total_errors' => 0,
                'recent_tasks' => []
            ];
        }
    }

    /**
     * Check if Python environment is properly set up for social media scraping
     */
    public function checkEnvironment(): array
    {
        $checks = [
            'python_executable' => false,
            'script_exists' => false,
            'dependencies_installed' => false,
            'database_connection' => false
        ];

        // Check Python executable
        try {
            $process = new Process([$this->pythonPath, '--version']);
            $process->run();
            $checks['python_executable'] = $process->isSuccessful();
        } catch (\Exception $e) {
            Log::error('Python executable check failed', ['error' => $e->getMessage()]);
        }

        // Check if script exists
        $checks['script_exists'] = file_exists($this->scriptPath);

        // Check dependencies
        try {
            $process = new Process([
                $this->pythonPath,
                '-c',
                'import requests, beautifulsoup4, selenium, playwright, scrapy, pandas'
            ], $this->workingDirectory);
            $process->run();
            $checks['dependencies_installed'] = $process->isSuccessful();
        } catch (\Exception $e) {
            Log::error('Dependencies check failed', ['error' => $e->getMessage()]);
        }

        // Check database connection
        try {
            $result = $this->getSupportedPlatforms();
            $checks['database_connection'] = !isset($result['error']);
        } catch (\Exception $e) {
            Log::error('Database connection check failed', ['error' => $e->getMessage()]);
        }

        return $checks;
    }
}
