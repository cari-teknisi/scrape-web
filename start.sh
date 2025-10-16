#!/bin/bash

echo "🚀 Starting Social Media Scraping Application..."

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cat > .env << EOF
APP_NAME="Social Media Scraping"
APP_ENV=local
APP_KEY=
APP_DEBUG=true
APP_URL=http://localhost:8000

LOG_CHANNEL=stack
LOG_DEPRECATIONS_CHANNEL=null
LOG_LEVEL=debug

DB_CONNECTION=mysql
DB_HOST=mysql
DB_PORT=3306
DB_DATABASE=laravel
DB_USERNAME=laravel
DB_PASSWORD=laravel

BROADCAST_DRIVER=log
CACHE_DRIVER=redis
FILESYSTEM_DISK=local
QUEUE_CONNECTION=redis
SESSION_DRIVER=redis
SESSION_LIFETIME=120

REDIS_HOST=redis
REDIS_PASSWORD=null
REDIS_PORT=6379

MAIL_MAILER=smtp
MAIL_HOST=mailpit
MAIL_PORT=1025
MAIL_USERNAME=null
MAIL_PASSWORD=null
MAIL_ENCRYPTION=null
MAIL_FROM_ADDRESS="hello@example.com"
MAIL_FROM_NAME="\${APP_NAME}"

AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_DEFAULT_REGION=us-east-1
AWS_BUCKET=
AWS_USE_PATH_STYLE_ENDPOINT=false

PUSHER_APP_ID=
PUSHER_APP_KEY=
PUSHER_APP_SECRET=
PUSHER_HOST=
PUSHER_PORT=443
PUSHER_SCHEME=https
PUSHER_APP_CLUSTER=mt1

VITE_APP_NAME="\${APP_NAME}"
VITE_PUSHER_APP_KEY="\${PUSHER_APP_KEY}"
VITE_PUSHER_HOST="\${PUSHER_HOST}"
VITE_PUSHER_PORT="\${PUSHER_PORT}"
VITE_PUSHER_SCHEME="\${PUSHER_SCHEME}"
VITE_PUSHER_APP_CLUSTER="\${PUSHER_APP_CLUSTER}"

# Python Configuration
PYTHON_PATH=/usr/bin/python3

# Scraping Configuration
SCRAPING_ANTI_BOT=true
SCRAPING_USE_PROXIES=false
SCRAPING_MAX_ITEMS=100
SCRAPING_MAX_EXECUTION_TIME=300
SCRAPING_ALLOWED_PLATFORMS=twitter,instagram,facebook,linkedin,tiktok,youtube
SCRAPING_REQUIRE_AUTH=false
SCRAPING_QUEUE_ENABLED=true
SCRAPING_QUEUE_CONNECTION=redis
SCRAPING_QUEUE_NAME=social_media_scraping
SCRAPING_LOGGING_ENABLED=true
SCRAPING_LOG_LEVEL=info
SCRAPING_CACHE_ENABLED=true
SCRAPING_CACHE_TTL=1800
EOF
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose down

# Build and start containers
echo "🔨 Building and starting containers..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 45

# Check if containers are running
echo "📊 Checking container status..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ All containers are running!"
    echo "🌐 Access the application at: http://localhost:8000"
    echo ""
    echo "📊 Services Status:"
    docker-compose ps
    echo ""
    echo "📝 Useful Commands:"
    echo "  View Laravel logs: docker-compose logs laravel"
    echo "  View Nginx logs: docker-compose logs nginx"
    echo "  View Python scraper logs: docker-compose logs python-scraper"
    echo "  View MySQL logs: docker-compose logs mysql"
    echo "  View Redis logs: docker-compose logs redis"
    echo "  Access Laravel container: docker-compose exec laravel bash"
    echo "  Run artisan commands: docker-compose exec laravel php artisan"
    echo "  Test scraping: docker-compose exec laravel php test-scraping.php"
else
    echo "❌ Some containers failed to start"
    echo "📝 Checking logs..."
    docker-compose logs
    exit 1
fi

echo ""
echo "🎉 Social Media Scraping Application is ready!"
echo "📖 Visit http://localhost:8000 to start scraping social media platforms"
echo ""
echo "🔧 Quick Test:"
echo "  Run: docker-compose exec laravel php test-scraping.php"
