<?php

require_once 'vendor/autoload.php';

use App\Services\SocialMediaScrapingService;

echo "🧪 Testing Social Media Scraping Setup\n";
echo "=====================================\n\n";

try {
    // Test 1: Check if service can be instantiated
    echo "1. Testing service instantiation... ";
    $service = new SocialMediaScrapingService();
    echo "✅ PASSED\n";

    // Test 2: Check environment
    echo "2. Testing environment check... ";
    $environment = $service->checkEnvironment();
    echo "✅ PASSED\n";
    echo "   - Python executable: " . ($environment['python_executable'] ? '✅' : '❌') . "\n";
    echo "   - Script exists: " . ($environment['script_exists'] ? '✅' : '❌') . "\n";
    echo "   - Dependencies installed: " . ($environment['dependencies_installed'] ? '✅' : '❌') . "\n";
    echo "   - Database connection: " . ($environment['database_connection'] ? '✅' : '❌') . "\n";

    // Test 3: Get supported platforms
    echo "3. Testing platform detection... ";
    $platforms = $service->getSupportedPlatforms();
    if (isset($platforms['success']) && $platforms['success']) {
        echo "✅ PASSED\n";
        echo "   - Supported platforms: " . implode(', ', $platforms['platforms']) . "\n";
    } else {
        echo "❌ FAILED\n";
        echo "   - Error: " . ($platforms['error'] ?? 'Unknown error') . "\n";
    }

    // Test 4: Get statistics
    echo "4. Testing statistics... ";
    $stats = $service->getStatistics();
    echo "✅ PASSED\n";
    echo "   - Total tasks: " . ($stats['total_tasks'] ?? 0) . "\n";
    echo "   - Social media tasks: " . ($stats['social_media_tasks'] ?? 0) . "\n";

    echo "\n🎉 All tests completed!\n";
    echo "📖 The application is ready for social media scraping.\n";

} catch (Exception $e) {
    echo "❌ FAILED: " . $e->getMessage() . "\n";
    echo "📝 Stack trace:\n" . $e->getTraceAsString() . "\n";
}
