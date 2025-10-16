<?php

namespace App\Http\Controllers;

use App\Services\PythonScrapingService;
use Illuminate\Http\Request;
use Illuminate\Http\JsonResponse;
use Illuminate\View\View;
use Illuminate\Http\RedirectResponse;

class WebScrapingController extends Controller
{
    public function __construct(
        private PythonScrapingService $pythonScrapingService
    ) {}

    /**
     * Display the web scraping dashboard
     */
    public function index(): View
    {
        $availableMethods = $this->pythonScrapingService->getAvailableMethods();
        $statistics = $this->pythonScrapingService->getStatistics();
        $environmentCheck = $this->pythonScrapingService->checkEnvironment();

        return view('web-scraping.index', compact('availableMethods', 'statistics', 'environmentCheck'));
    }

    /**
     * Show the scraping form
     */
    public function create(): View
    {
        $availableMethods = $this->pythonScrapingService->getAvailableMethods();

        return view('web-scraping.create', compact('availableMethods'));
    }

    /**
     * Store a new scraping job
     */
    public function store(Request $request): RedirectResponse
    {
        $request->validate([
            'url' => 'required|url',
            'method' => 'required|string|in:requests,selenium,playwright,scrapy',
            'selectors' => 'required|array',
            'selectors.*' => 'required|string',
            'execute_now' => 'boolean'
        ]);

        $url = $request->input('url');
        $method = $request->input('method');
        $selectors = $request->input('selectors');
        $executeNow = $request->boolean('execute_now');

        if ($executeNow) {
            $result = $this->pythonScrapingService->scrapeUrl($url, $selectors, $method);

            if ($result['success']) {
                return redirect()->route('web-scraping.index')
                    ->with('success', 'Scraping completed successfully! Found ' . count($result['results']) . ' items.');
            } else {
                return redirect()->back()
                    ->with('error', 'Scraping failed: ' . ($result['error'] ?? 'Unknown error'))
                    ->withInput();
            }
        }

        // Store job for later execution
        // This would typically save to a jobs table
        return redirect()->route('web-scraping.index')
            ->with('success', 'Scraping job created successfully!');
    }

    /**
     * Execute scraping via AJAX
     */
    public function execute(Request $request): JsonResponse
    {
        $request->validate([
            'url' => 'required|url',
            'method' => 'required|string|in:requests,selenium,playwright,scrapy',
            'selectors' => 'required|array',
            'selectors.*' => 'required|string'
        ]);

        $url = $request->input('url');
        $method = $request->input('method');
        $selectors = $request->input('selectors');

        $result = $this->pythonScrapingService->scrapeUrl($url, $selectors, $method);

        return response()->json($result);
    }

    /**
     * Execute multiple URL scraping
     */
    public function executeMultiple(Request $request): JsonResponse
    {
        $request->validate([
            'urls' => 'required|array',
            'urls.*' => 'required|url',
            'method' => 'required|string|in:requests,selenium,playwright,scrapy',
            'selectors' => 'required|array',
            'selectors.*' => 'required|string'
        ]);

        $urls = $request->input('urls');
        $method = $request->input('method');
        $selectors = $request->input('selectors');

        $result = $this->pythonScrapingService->scrapeMultipleUrls($urls, $selectors, $method);

        return response()->json($result);
    }

    /**
     * Get task status
     */
    public function getTaskStatus(string $taskId): JsonResponse
    {
        $status = $this->pythonScrapingService->getTaskStatus($taskId);

        return response()->json($status);
    }

    /**
     * Get available methods
     */
    public function getMethods(): JsonResponse
    {
        $methods = $this->pythonScrapingService->getAvailableMethods();

        return response()->json($methods);
    }

    /**
     * Check environment
     */
    public function checkEnvironment(): JsonResponse
    {
        $environment = $this->pythonScrapingService->checkEnvironment();

        return response()->json($environment);
    }

    /**
     * Install dependencies
     */
    public function installDependencies(): JsonResponse
    {
        $result = $this->pythonScrapingService->installDependencies();

        return response()->json($result);
    }

    /**
     * Get statistics
     */
    public function getStatistics(): JsonResponse
    {
        $statistics = $this->pythonScrapingService->getStatistics();

        return response()->json($statistics);
    }

    /**
     * Export results
     */
    public function export(Request $request): JsonResponse
    {
        $request->validate([
            'task_id' => 'required|string',
            'format' => 'required|string|in:json,csv,excel'
        ]);

        $taskId = $request->input('task_id');
        $format = $request->input('format');

        // Get task results from database
        $results = \DB::table('scraping_results')
            ->where('task_id', $taskId)
            ->get();

        if ($format === 'csv') {
            // Generate CSV
            $csvData = [];
            foreach ($results as $result) {
                $data = json_decode($result->data, true);
                $csvData[] = $data;
            }

            return response()->json([
                'success' => true,
                'format' => 'csv',
                'data' => $csvData
            ]);
        }

        return response()->json([
            'success' => true,
            'format' => $format,
            'data' => $results
        ]);
    }

    /**
     * Show scraping results
     */
    public function results(string $taskId): View
    {
        $task = \DB::table('scraping_tasks')->where('task_id', $taskId)->first();
        $results = \DB::table('scraping_results')->where('task_id', $taskId)->get();
        $errors = \DB::table('scraping_errors')->where('task_id', $taskId)->get();

        return view('web-scraping.results', compact('task', 'results', 'errors'));
    }

    /**
     * Show recent tasks
     */
    public function recentTasks(): JsonResponse
    {
        $tasks = \DB::table('scraping_tasks')
            ->orderBy('created_at', 'desc')
            ->limit(10)
            ->get();

        return response()->json($tasks);
    }

    /**
     * Delete task and results
     */
    public function destroy(string $taskId): JsonResponse
    {
        try {
            \DB::beginTransaction();

            // Delete related data
            \DB::table('scraping_results')->where('task_id', $taskId)->delete();
            \DB::table('scraping_errors')->where('task_id', $taskId)->delete();
            \DB::table('scraping_logs')->where('task_id', $taskId)->delete();

            // Delete task
            \DB::table('scraping_tasks')->where('task_id', $taskId)->delete();

            \DB::commit();

            return response()->json([
                'success' => true,
                'message' => 'Task and all related data deleted successfully'
            ]);

        } catch (\Exception $e) {
            \DB::rollBack();

            return response()->json([
                'success' => false,
                'error' => $e->getMessage()
            ], 500);
        }
    }
}
