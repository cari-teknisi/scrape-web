<?php

namespace App\Http\Controllers;

use App\Services\SocialMediaScrapingService;
use Illuminate\Http\Request;
use Illuminate\Http\JsonResponse;
use Illuminate\View\View;
use Illuminate\Http\RedirectResponse;

class SocialMediaController extends Controller
{
    public function __construct(
        private SocialMediaScrapingService $socialMediaService
    ) {}

    /**
     * Display the social media scraping dashboard
     */
    public function index(): View
    {
        $supportedPlatforms = $this->socialMediaService->getSupportedPlatforms();
        $statistics = $this->socialMediaService->getStatistics();
        $environmentCheck = $this->socialMediaService->checkEnvironment();

        return view('social-media.index', compact('supportedPlatforms', 'statistics', 'environmentCheck'));
    }

    /**
     * Show the profile scraping form
     */
    public function createProfile(): View
    {
        $supportedPlatforms = $this->socialMediaService->getSupportedPlatforms();

        return view('social-media.create-profile', compact('supportedPlatforms'));
    }

    /**
     * Show the content scraping form
     */
    public function createContent(): View
    {
        $supportedPlatforms = $this->socialMediaService->getSupportedPlatforms();

        return view('social-media.create-content', compact('supportedPlatforms'));
    }

    /**
     * Store a new profile scraping job
     */
    public function storeProfile(Request $request): RedirectResponse
    {
        $request->validate([
            'platform' => 'required|string|in:twitter,instagram,facebook,linkedin,tiktok,youtube',
            'username' => 'required|string|max:255',
            'execute_now' => 'boolean'
        ]);

        $platform = $request->input('platform');
        $username = $request->input('username');
        $executeNow = $request->boolean('execute_now');

        if ($executeNow) {
            $result = $this->socialMediaService->scrapeProfile($platform, $username);

            if ($result['success']) {
                return redirect()->route('social-media.index')
                    ->with('success', "Profile scraping completed successfully! Found " . count($result['results']) . " items.");
            } else {
                return redirect()->back()
                    ->with('error', 'Profile scraping failed: ' . ($result['error'] ?? 'Unknown error'))
                    ->withInput();
            }
        }

        // Store job for later execution
        return redirect()->route('social-media.index')
            ->with('success', 'Profile scraping job created successfully!');
    }

    /**
     * Store a new content scraping job
     */
    public function storeContent(Request $request): RedirectResponse
    {
        $request->validate([
            'platform' => 'required|string|in:twitter,instagram,facebook,linkedin,tiktok,youtube',
            'content_type' => 'required|string',
            'target' => 'required|string|max:255',
            'max_items' => 'nullable|integer|min:1|max:1000',
            'execute_now' => 'boolean'
        ]);

        $platform = $request->input('platform');
        $contentType = $request->input('content_type');
        $target = $request->input('target');
        $maxItems = $request->input('max_items', 20);
        $executeNow = $request->boolean('execute_now');

        if ($executeNow) {
            $result = $this->socialMediaService->scrapeContent($platform, $contentType, $target, $maxItems);

            if ($result['success']) {
                return redirect()->route('social-media.index')
                    ->with('success', "Content scraping completed successfully! Found " . count($result['results']) . " items.");
            } else {
                return redirect()->back()
                    ->with('error', 'Content scraping failed: ' . ($result['error'] ?? 'Unknown error'))
                    ->withInput();
            }
        }

        // Store job for later execution
        return redirect()->route('social-media.index')
            ->with('success', 'Content scraping job created successfully!');
    }

    /**
     * Execute profile scraping via AJAX
     */
    public function executeProfile(Request $request): JsonResponse
    {
        $request->validate([
            'platform' => 'required|string|in:twitter,instagram,facebook,linkedin,tiktok,youtube',
            'username' => 'required|string|max:255'
        ]);

        $platform = $request->input('platform');
        $username = $request->input('username');

        $result = $this->socialMediaService->scrapeProfile($platform, $username);

        return response()->json($result);
    }

    /**
     * Execute content scraping via AJAX
     */
    public function executeContent(Request $request): JsonResponse
    {
        $request->validate([
            'platform' => 'required|string|in:twitter,instagram,facebook,linkedin,tiktok,youtube',
            'content_type' => 'required|string',
            'target' => 'required|string|max:255',
            'max_items' => 'nullable|integer|min:1|max:1000'
        ]);

        $platform = $request->input('platform');
        $contentType = $request->input('content_type');
        $target = $request->input('target');
        $maxItems = $request->input('max_items', 20);

        $result = $this->socialMediaService->scrapeContent($platform, $contentType, $target, $maxItems);

        return response()->json($result);
    }

    /**
     * Get task status
     */
    public function getTaskStatus(string $taskId): JsonResponse
    {
        $status = $this->socialMediaService->getTaskStatus($taskId);

        return response()->json($status);
    }

    /**
     * Get supported platforms
     */
    public function getPlatforms(): JsonResponse
    {
        $platforms = $this->socialMediaService->getSupportedPlatforms();

        return response()->json($platforms);
    }

    /**
     * Get content types for a specific platform
     */
    public function getContentTypes(string $platform): JsonResponse
    {
        $contentTypes = $this->socialMediaService->getContentTypesForPlatform($platform);

        return response()->json([
            'success' => true,
            'platform' => $platform,
            'content_types' => $contentTypes
        ]);
    }

    /**
     * Check environment
     */
    public function checkEnvironment(): JsonResponse
    {
        $environment = $this->socialMediaService->checkEnvironment();

        return response()->json($environment);
    }

    /**
     * Get statistics
     */
    public function getStatistics(): JsonResponse
    {
        $statistics = $this->socialMediaService->getStatistics();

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

        return view('social-media.results', compact('task', 'results', 'errors'));
    }

    /**
     * Show recent tasks
     */
    public function recentTasks(): JsonResponse
    {
        $tasks = \DB::table('scraping_tasks')
            ->whereIn('method', ['twitter', 'instagram', 'facebook', 'linkedin', 'tiktok', 'youtube'])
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

    /**
     * Show platform-specific examples
     */
    public function examples(string $platform): View
    {
        $examples = $this->getPlatformExamples($platform);

        return view('social-media.examples', compact('platform', 'examples'));
    }

    /**
     * Get platform-specific examples
     */
    private function getPlatformExamples(string $platform): array
    {
        $examples = [
            'twitter' => [
                'profile' => [
                    'username' => 'elonmusk',
                    'description' => 'Scrape Twitter user profile information'
                ],
                'tweets' => [
                    'username' => 'elonmusk',
                    'description' => 'Scrape user tweets'
                ],
                'hashtag' => [
                    'hashtag' => 'AI',
                    'description' => 'Scrape tweets by hashtag'
                ]
            ],
            'instagram' => [
                'profile' => [
                    'username' => 'instagram',
                    'description' => 'Scrape Instagram user profile'
                ],
                'posts' => [
                    'username' => 'instagram',
                    'description' => 'Scrape user posts'
                ],
                'hashtag' => [
                    'hashtag' => 'photography',
                    'description' => 'Scrape posts by hashtag'
                ]
            ],
            'facebook' => [
                'posts' => [
                    'page' => 'Meta',
                    'description' => 'Scrape Facebook page posts'
                ],
                'group_posts' => [
                    'group_id' => '123456789',
                    'description' => 'Scrape Facebook group posts'
                ]
            ],
            'linkedin' => [
                'company_posts' => [
                    'company' => 'microsoft',
                    'description' => 'Scrape LinkedIn company posts'
                ],
                'profile' => [
                    'username' => 'bill-gates',
                    'description' => 'Scrape LinkedIn user profile'
                ]
            ],
            'tiktok' => [
                'profile' => [
                    'username' => 'tiktok',
                    'description' => 'Scrape TikTok user profile'
                ],
                'videos' => [
                    'username' => 'tiktok',
                    'description' => 'Scrape user videos'
                ],
                'hashtag' => [
                    'hashtag' => 'dance',
                    'description' => 'Scrape videos by hashtag'
                ]
            ],
            'youtube' => [
                'videos' => [
                    'channel_id' => 'UCX6OQ3DkcsbYNE6H8uQQuVA',
                    'description' => 'Scrape YouTube channel videos'
                ],
                'search' => [
                    'query' => 'artificial intelligence',
                    'description' => 'Scrape YouTube search results'
                ],
                'comments' => [
                    'video_id' => 'dQw4w9WgXcQ',
                    'description' => 'Scrape YouTube video comments'
                ]
            ]
        ];

        return $examples[$platform] ?? [];
    }
}
