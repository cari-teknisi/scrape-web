#!/bin/bash

echo "🧪 Quick Test for Social Media Scraping Application"
echo "=================================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if containers are running
echo "📊 Checking container status..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Containers are running!"

    # Test Laravel application
    echo "🌐 Testing web application..."
    if curl -s http://localhost:8000 > /dev/null; then
        echo "✅ Web application is accessible at http://localhost:8000"
    else
        echo "❌ Web application is not accessible"
    fi

    # Test Python scraper
    echo "🐍 Testing Python scraper..."
    if docker-compose exec -T python-scraper python main.py --action get_platforms > /dev/null 2>&1; then
        echo "✅ Python scraper is working"
    else
        echo "❌ Python scraper is not working"
    fi

    # Test database connection
    echo "🗄️ Testing database connection..."
    if docker-compose exec -T laravel php artisan migrate:status > /dev/null 2>&1; then
        echo "✅ Database connection is working"
    else
        echo "❌ Database connection failed"
    fi

    echo ""
    echo "🎉 Quick test completed!"
    echo "📖 Visit http://localhost:8000 to use the application"

else
    echo "❌ Containers are not running"
    echo "💡 Run './start.sh' to start the application"
    exit 1
fi
