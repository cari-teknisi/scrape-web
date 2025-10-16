<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\SocialMediaController;
use App\Http\Controllers\WebScrapingController;
use App\Http\Controllers\ScrapingController;
use App\Http\Controllers\DashboardController;

/*
|--------------------------------------------------------------------------
| Web Routes
|--------------------------------------------------------------------------
|
| Here is where you can register web routes for your application. These
| routes are loaded by the RouteServiceProvider and all of them will
| be assigned to the "web" middleware group. Make something great!
|
*/

Route::get('/', function () {
    return redirect()->route('social-media.index');
});

// Social Media Scraping Routes (Primary)
Route::prefix('social-media')->name('social-media.')->group(function () {
    Route::get('/', [SocialMediaController::class, 'index'])->name('index');

    // Profile scraping
    Route::get('/profile/create', [SocialMediaController::class, 'createProfile'])->name('create-profile');
    Route::post('/profile/store', [SocialMediaController::class, 'storeProfile'])->name('store-profile');

    // Content scraping
    Route::get('/content/create', [SocialMediaController::class, 'createContent'])->name('create-content');
    Route::post('/content/store', [SocialMediaController::class, 'storeContent'])->name('store-content');

    // Examples
    Route::get('/examples/{platform}', [SocialMediaController::class, 'examples'])->name('examples');

    // AJAX Routes
    Route::post('/execute-profile', [SocialMediaController::class, 'executeProfile'])->name('execute-profile');
    Route::post('/execute-content', [SocialMediaController::class, 'executeContent'])->name('execute-content');
    Route::get('/task-status/{taskId}', [SocialMediaController::class, 'getTaskStatus'])->name('task-status');
    Route::get('/platforms', [SocialMediaController::class, 'getPlatforms'])->name('platforms');
    Route::get('/content-types/{platform}', [SocialMediaController::class, 'getContentTypes'])->name('content-types');
    Route::get('/environment', [SocialMediaController::class, 'checkEnvironment'])->name('environment');
    Route::get('/statistics', [SocialMediaController::class, 'getStatistics'])->name('statistics');
    Route::post('/export', [SocialMediaController::class, 'export'])->name('export');
    Route::get('/recent-tasks', [SocialMediaController::class, 'recentTasks'])->name('recent-tasks');
    Route::delete('/destroy/{taskId}', [SocialMediaController::class, 'destroy'])->name('destroy');

    // Results
    Route::get('/results/{taskId}', [SocialMediaController::class, 'results'])->name('results');
});

// Legacy Web Scraping Routes (Secondary)
Route::prefix('web-scraping')->name('web-scraping.')->group(function () {
    Route::get('/', [WebScrapingController::class, 'index'])->name('index');
    Route::get('/create', [WebScrapingController::class, 'create'])->name('create');
    Route::post('/store', [WebScrapingController::class, 'store'])->name('store');

    // AJAX Routes
    Route::post('/execute', [WebScrapingController::class, 'execute'])->name('execute');
    Route::post('/execute-multiple', [WebScrapingController::class, 'executeMultiple'])->name('execute-multiple');
    Route::get('/task-status/{taskId}', [WebScrapingController::class, 'getTaskStatus'])->name('task-status');
    Route::get('/methods', [WebScrapingController::class, 'getMethods'])->name('methods');
    Route::get('/environment', [WebScrapingController::class, 'checkEnvironment'])->name('environment');
    Route::post('/install-dependencies', [WebScrapingController::class, 'installDependencies'])->name('install-dependencies');
    Route::get('/statistics', [WebScrapingController::class, 'getStatistics'])->name('statistics');
    Route::post('/export', [WebScrapingController::class, 'export'])->name('export');
    Route::get('/recent-tasks', [WebScrapingController::class, 'recentTasks'])->name('recent-tasks');
    Route::delete('/destroy/{taskId}', [WebScrapingController::class, 'destroy'])->name('destroy');

    // Results
    Route::get('/results/{taskId}', [WebScrapingController::class, 'results'])->name('results');
});

// Legacy Scraping Routes (for backward compatibility)
Route::prefix('scraping')->name('scraping.')->group(function () {
    Route::get('/', [ScrapingController::class, 'index'])->name('index');
    Route::get('/create', [ScrapingController::class, 'create'])->name('create');
    Route::post('/store', [ScrapingController::class, 'store'])->name('store');
    Route::get('/jobs/{job}', [ScrapingController::class, 'show'])->name('jobs.show');
    Route::post('/jobs/{job}/execute', [ScrapingController::class, 'execute'])->name('jobs.execute');
    Route::delete('/jobs/{job}', [ScrapingController::class, 'destroy'])->name('jobs.destroy');
    Route::get('/jobs/{job}/data', [ScrapingController::class, 'data'])->name('jobs.data');
    Route::get('/jobs/{job}/export', [ScrapingController::class, 'export'])->name('jobs.export');
    Route::get('/status', [ScrapingController::class, 'status'])->name('status');
    Route::post('/jobs/{job}/retry', [ScrapingController::class, 'retry'])->name('jobs.retry');
});

// Dashboard Routes
Route::prefix('dashboard')->name('dashboard.')->group(function () {
    Route::get('/', [DashboardController::class, 'index'])->name('index');
});
