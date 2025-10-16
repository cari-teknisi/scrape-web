<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Scrape Social Media Profile</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js" defer></script>
</head>
<body class="bg-gray-100">
    <div class="min-h-screen">
        <!-- Header -->
        <header class="bg-white shadow">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div class="flex justify-between h-16">
                    <div class="flex items-center">
                        <a href="{{ route('social-media.index') }}" class="text-gray-500 hover:text-gray-700 mr-4">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
                            </svg>
                        </a>
                        <h1 class="text-2xl font-bold text-gray-900">Scrape Social Media Profile</h1>
                    </div>
                </div>
            </div>
        </header>

        <!-- Main Content -->
        <main class="max-w-3xl mx-auto py-6 sm:px-6 lg:px-8">
            <div class="bg-white overflow-hidden shadow rounded-lg">
                <div class="px-4 py-5 sm:p-6">
                    <form action="{{ route('social-media.store-profile') }}" method="POST" x-data="{ loading: false }">
                        @csrf

                        <!-- Platform Selection -->
                        <div class="mb-6">
                            <label for="platform" class="block text-sm font-medium text-gray-700 mb-2">Platform</label>
                            <select id="platform" name="platform" required class="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                                <option value="">Select a platform</option>
                                @if(isset($supportedPlatforms['platforms']))
                                    @foreach($supportedPlatforms['platforms'] as $platform)
                                        <option value="{{ $platform }}" {{ old('platform') == $platform ? 'selected' : '' }}>
                                            {{ ucfirst($platform) }}
                                        </option>
                                    @endforeach
                                @endif
                            </select>
                            @error('platform')
                                <p class="mt-1 text-sm text-red-600">{{ $message }}</p>
                            @enderror
                        </div>

                        <!-- Username -->
                        <div class="mb-6">
                            <label for="username" class="block text-sm font-medium text-gray-700 mb-2">Username</label>
                            <input type="text" id="username" name="username" value="{{ old('username') }}" required
                                   class="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                                   placeholder="Enter username (e.g., elonmusk, instagram)">
                            @error('username')
                                <p class="mt-1 text-sm text-red-600">{{ $message }}</p>
                            @enderror
                        </div>

                        <!-- Execute Now Option -->
                        <div class="mb-6">
                            <div class="flex items-center">
                                <input type="checkbox" id="execute_now" name="execute_now" value="1" checked
                                       class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded">
                                <label for="execute_now" class="ml-2 block text-sm text-gray-900">
                                    Execute immediately
                                </label>
                            </div>
                            <p class="mt-1 text-sm text-gray-500">If unchecked, the task will be scheduled for later execution.</p>
                        </div>

                        <!-- Submit Button -->
                        <div class="flex justify-end space-x-3">
                            <a href="{{ route('social-media.index') }}"
                               class="bg-gray-300 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-400">
                                Cancel
                            </a>
                            <button type="submit"
                                    x-bind:disabled="loading"
                                    x-bind:class="{ 'opacity-50 cursor-not-allowed': loading }"
                                    class="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50">
                                <span x-show="!loading">Start Scraping</span>
                                <span x-show="loading" class="flex items-center">
                                    <svg class="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                                    </svg>
                                    Processing...
                                </span>
                            </button>
                        </div>
                    </form>
                </div>
            </div>

            <!-- Platform Examples -->
            <div class="mt-6 bg-white overflow-hidden shadow rounded-lg">
                <div class="px-4 py-5 sm:p-6">
                    <h3 class="text-lg leading-6 font-medium text-gray-900 mb-4">Platform Examples</h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div class="border rounded-lg p-4">
                            <h4 class="font-medium text-gray-900 mb-2">Twitter/X</h4>
                            <p class="text-sm text-gray-600 mb-2">Scrape user profiles and tweets</p>
                            <p class="text-xs text-gray-500">Example: elonmusk, twitter</p>
                        </div>
                        <div class="border rounded-lg p-4">
                            <h4 class="font-medium text-gray-900 mb-2">Instagram</h4>
                            <p class="text-sm text-gray-600 mb-2">Scrape user profiles and posts</p>
                            <p class="text-xs text-gray-500">Example: instagram, natgeo</p>
                        </div>
                        <div class="border rounded-lg p-4">
                            <h4 class="font-medium text-gray-900 mb-2">Facebook</h4>
                            <p class="text-sm text-gray-600 mb-2">Scrape page posts and groups</p>
                            <p class="text-xs text-gray-500">Example: Meta, microsoft</p>
                        </div>
                        <div class="border rounded-lg p-4">
                            <h4 class="font-medium text-gray-900 mb-2">LinkedIn</h4>
                            <p class="text-sm text-gray-600 mb-2">Scrape user profiles and company posts</p>
                            <p class="text-xs text-gray-500">Example: bill-gates, microsoft</p>
                        </div>
                        <div class="border rounded-lg p-4">
                            <h4 class="font-medium text-gray-900 mb-2">TikTok</h4>
                            <p class="text-sm text-gray-600 mb-2">Scrape user profiles and videos</p>
                            <p class="text-xs text-gray-500">Example: tiktok, charlidamelio</p>
                        </div>
                        <div class="border rounded-lg p-4">
                            <h4 class="font-medium text-gray-900 mb-2">YouTube</h4>
                            <p class="text-sm text-gray-600 mb-2">Scrape channel videos and comments</p>
                            <p class="text-xs text-gray-500">Example: UCX6OQ3DkcsbYNE6H8uQQuVA</p>
                        </div>
                    </div>
                </div>
            </div>
        </main>
    </div>

    <script>
        document.addEventListener('alpine:init', () => {
            Alpine.data('formData', () => ({
                loading: false,
                submitForm() {
                    this.loading = true;
                    return true;
                }
            }))
        })
    </script>
</body>
</html>
