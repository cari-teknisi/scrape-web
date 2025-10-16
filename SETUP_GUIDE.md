# Social Media Scraping Application - Setup Guide

This guide will help you set up and run the Social Media Scraping Application using Docker.

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed and running
- Git (to clone the repository)
- At least 4GB RAM available for Docker

### Step 1: Clone and Navigate
```bash
git clone <repository-url>
cd scrape-web
```

### Step 2: Start the Application
```bash
# Make the start script executable
chmod +x start.sh

# Start all services
./start.sh
```

### Step 3: Access the Application
Open your browser and go to: **http://localhost:8000**

## 🐳 Docker Services

The application consists of the following Docker services:

- **Nginx** (Port 8000) - Web server
- **Laravel** - PHP application server
- **MySQL** (Port 3306) - Database
- **Redis** (Port 6379) - Cache and sessions
- **Python Scraper** - Social media scraping engine

## 📁 Project Structure

```
scrape-web/
├── app/
│   ├── Http/Controllers/
│   │   └── SocialMediaController.php
│   └── Services/
│       └── SocialMediaScrapingService.php
├── python_scraper/
│   ├── scrapers/
│   │   └── social_media_scrapers.py
│   ├── utils/
│   ├── database/
│   └── main.py
├── resources/views/social-media/
│   ├── index.blade.php
│   └── create-profile.blade.php
├── routes/web.php
├── docker-compose.yml
├── Dockerfile
└── start.sh
```

## 🔧 Manual Setup (Alternative)

If you prefer to run without Docker:

### 1. Install Dependencies
```bash
# PHP dependencies
composer install

# Node.js dependencies
npm install
npm run build

# Python dependencies
cd python_scraper
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Setup Database
```bash
php artisan migrate
php artisan storage:link
```

### 4. Start Services
```bash
# Start Laravel development server
php artisan serve

# In another terminal, start queue worker (optional)
php artisan queue:work
```

## 🧪 Testing the Setup

### Test the Application
```bash
# If using Docker
docker-compose exec laravel php test-scraping.php

# If running locally
php test-scraping.php
```

### Test Python Scraper
```bash
# If using Docker
docker-compose exec python-scraper python main.py --action get_platforms

# If running locally
cd python_scraper
python main.py --action get_platforms
```

## 📊 Supported Platforms

The application supports scraping from:

- **Twitter/X** - User profiles, tweets, hashtags
- **Instagram** - User profiles, posts, hashtags
- **Facebook** - Page posts, group posts
- **LinkedIn** - User profiles, company posts
- **TikTok** - User profiles, videos, hashtags
- **YouTube** - Channel videos, search results, comments

## 🛠️ Troubleshooting

### Common Issues

#### 1. Docker Not Running
```bash
# Start Docker Desktop
# Then run:
./start.sh
```

#### 2. Port Already in Use
```bash
# Stop existing containers
docker-compose down

# Check what's using port 8000
lsof -i :8000

# Kill the process or change port in docker-compose.yml
```

#### 3. Database Connection Issues
```bash
# Check if MySQL is running
docker-compose ps mysql

# View MySQL logs
docker-compose logs mysql

# Reset database
docker-compose down -v
docker-compose up -d
```

#### 4. Python Dependencies Missing
```bash
# Rebuild Python container
docker-compose build python-scraper
docker-compose up -d python-scraper
```

#### 5. Laravel Permissions
```bash
# Fix storage permissions
docker-compose exec laravel chown -R www-data:www-data /var/www/storage
docker-compose exec laravel chmod -R 755 /var/www/storage
```

### Useful Commands

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs laravel
docker-compose logs nginx
docker-compose logs python-scraper

# Access containers
docker-compose exec laravel bash
docker-compose exec python-scraper bash

# Run artisan commands
docker-compose exec laravel php artisan migrate
docker-compose exec laravel php artisan cache:clear

# Restart services
docker-compose restart laravel
docker-compose restart nginx

# Complete reset
docker-compose down -v
docker system prune -f
./start.sh
```

## 🔍 Monitoring

### Check Application Status
- **Web Interface**: http://localhost:8000
- **Environment Status**: Dashboard shows system health
- **Recent Tasks**: View scraping job history
- **Statistics**: Monitor scraping performance

### Log Files
- **Laravel Logs**: `storage/logs/laravel.log`
- **Scraping Logs**: `storage/logs/scraping/social_media/`
- **Nginx Logs**: Available in nginx container

## 🚨 Rate Limiting & Ethics

### Platform Rate Limits
- **Twitter**: 300 requests per 15 minutes
- **Instagram**: 200 requests per hour
- **Facebook**: 200 requests per hour
- **LinkedIn**: 100 requests per day
- **TikTok**: 1000 requests per hour
- **YouTube**: 10,000 requests per day

### Ethical Guidelines
- Only scrape publicly available data
- Respect robots.txt files
- Implement reasonable delays
- Monitor for rate limiting responses
- Use the application responsibly

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Review the logs: `docker-compose logs`
3. Ensure all prerequisites are met
4. Verify Docker has sufficient resources (4GB+ RAM)

## 🎯 Next Steps

After successful setup:

1. **Explore the Dashboard**: Visit http://localhost:8000
2. **Test Profile Scraping**: Try scraping a Twitter profile
3. **Test Content Scraping**: Scrape posts or videos
4. **Review Results**: Check the database for scraped data
5. **Export Data**: Use the export functionality

---

**Note**: This application is designed for legitimate data collection and research purposes. Always respect platform policies and use responsibly.
