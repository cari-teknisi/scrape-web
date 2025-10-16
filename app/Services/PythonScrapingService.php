<?php

namespace App\Services;

use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;
use Symfony\Component\Process\Process;
use Symfony\Component\Process\Exception\ProcessFailedException;
use Illuminate\Support\Str;

class PythonScrapingService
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
     * Scrape a single URL using Python engine
     */
    public function scrapeUrl(string $url, array $selectors, string $method = 'requests', ?string $taskId = null): array
    {
        $taskId = $taskId ?? 'laravel_' . Str::uuid();

        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'scrape_url',
                '--url', $url,
                '--selectors', json_encode($selectors),
                '--method', $method,
                '--task-id', $taskId,
                '--save-to-db'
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

            Log::info('Python scraping completed', [
                'task_id' => $taskId,
                'url' => $url,
                'method' => $method,
                'success' => $result['success'] ?? false
            ]);

            return $result;

        } catch (\Exception $e) {
            Log::error('Python scraping failed', [
                'task_id' => $taskId,
                'url' => $url,
                'method' => $method,
                'error' => $e->getMessage()
            ]);

            return [
                'success' => false,
                'error' => $e->getMessage(),
                'results' => [],
                'statistics' => [],
                'errors' => [
                    [
                        'url' => $url,
                        'error' => $e->getMessage(),
                        'method' => $method
                    ]
                ]
            ];
        }
    }

    /**
     * Scrape multiple URLs using Python engine
     */
    public function scrapeMultipleUrls(array $urls, array $selectors, string $method = 'requests', ?string $taskId = null): array
    {
        $taskId = $taskId ?? 'laravel_' . Str::uuid();

        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'scrape_multiple',
                '--urls', ...$urls,
                '--selectors', json_encode($selectors),
                '--method', $method,
                '--task-id', $taskId,
                '--save-to-db'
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

            Log::info('Python multiple URL scraping completed', [
                'task_id' => $taskId,
                'url_count' => count($urls),
                'method' => $method,
                'success' => $result['success'] ?? false
            ]);

            return $result;

        } catch (\Exception $e) {
            Log::error('Python multiple URL scraping failed', [
                'task_id' => $taskId,
                'url_count' => count($urls),
                'method' => $method,
                'error' => $e->getMessage()
            ]);

            return [
                'success' => false,
                'error' => $e->getMessage(),
                'results' => [],
                'statistics' => [],
                'errors' => [
                    [
                        'urls' => $urls,
                        'error' => $e->getMessage(),
                        'method' => $method
                    ]
                ]
            ];
        }
    }

    /**
     * Get task status from Python engine
     */
    public function getTaskStatus(string $taskId): array
    {
        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'get_status',
                '--task-id', $taskId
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
     * Get available scraping methods
     */
    public function getAvailableMethods(): array
    {
        try {
            $process = new Process([
                $this->pythonPath,
                $this->scriptPath,
                '--action', 'get_methods'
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
            Log::error('Failed to get available methods', [
                'error' => $e->getMessage()
            ]);

            return [
                'error' => $e->getMessage(),
                'available_methods' => ['requests'],
                'method_info' => []
            ];
        }
    }

    /**
     * Check if Python environment is properly set up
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
            $result = $this->getAvailableMethods();
            $checks['database_connection'] = !isset($result['error']);
        } catch (\Exception $e) {
            Log::error('Database connection check failed', ['error' => $e->getMessage()]);
        }

        return $checks;
    }

    /**
     * Install Python dependencies
     */
    public function installDependencies(): array
    {
        try {
            $requirementsPath = base_path('python_scraper/requirements.txt');

            if (!file_exists($requirementsPath)) {
                return [
                    'success' => false,
                    'error' => 'Requirements.txt file not found'
                ];
            }

            $process = new Process([
                $this->pythonPath,
                '-m',
                'pip',
                'install',
                '-r',
                $requirementsPath
            ], $this->workingDirectory);

            $process->setTimeout(300);
            $process->run();

            if (!$process->isSuccessful()) {
                throw new ProcessFailedException($process);
            }

            return [
                'success' => true,
                'message' => 'Dependencies installed successfully',
                'output' => $process->getOutput()
            ];

        } catch (\Exception $e) {
            Log::error('Failed to install Python dependencies', [
                'error' => $e->getMessage()
            ]);

            return [
                'success' => false,
                'error' => $e->getMessage()
            ];
        }
    }

    /**
     * Get scraping statistics
     */
    public function getStatistics(): array
    {
        try {
            // Get recent tasks from database
            $recentTasks = \DB::table('scraping_tasks')
                ->orderBy('created_at', 'desc')
                ->limit(10)
                ->get();

            $stats = [
                'total_tasks' => \DB::table('scraping_tasks')->count(),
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
                'completed_tasks' => 0,
                'failed_tasks' => 0,
                'total_results' => 0,
                'total_errors' => 0,
                'recent_tasks' => []
            ];
        }
    }
}
