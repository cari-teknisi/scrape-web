FROM php:8.2-fpm

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    libpng-dev \
    libonig-dev \
    libxml2-dev \
    libzip-dev \
    zip \
    unzip \
    nodejs \
    npm \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    wget \
    gnupg \
    lsb-release \
    software-properties-common \
    && docker-php-ext-install pdo_mysql mbstring exif pcntl bcmath gd zip

# Install Composer
COPY --from=composer:latest /usr/bin/composer /usr/bin/composer

# Set working directory
WORKDIR /var/www

# Copy composer files first for better caching
COPY composer.json composer.lock ./

# Install PHP dependencies
RUN composer install --no-dev --optimize-autoloader --no-interaction

# Copy package files
COPY package.json package-lock.json ./

# Install Node.js dependencies
RUN npm install

# Copy application code
COPY . .

# Install Python dependencies for social media scraping
RUN pip3 install --upgrade pip && \
    pip3 install \
    requests==2.31.0 \
    httpx==0.25.2 \
    beautifulsoup4==4.12.2 \
    lxml==4.9.3 \
    selenium==4.15.2 \
    playwright==1.40.0 \
    scrapy==2.11.0 \
    parsel==1.8.1 \
    pandas==2.1.3 \
    openpyxl==3.1.2 \
    fake-useragent==1.4.0 \
    python-dotenv==1.0.0 \
    pymysql==1.1.0 \
    redis==5.0.1 \
    celery==5.3.4 \
    loguru==0.7.2 \
    aiohttp==3.9.1 \
    asyncio-throttle==1.0.2 \
    retrying==1.3.4 \
    webdriver-manager==4.0.1

# Install Playwright browsers
RUN playwright install chromium

# Build assets
RUN npm run build

# Set permissions
RUN chown -R www-data:www-data /var/www \
    && chmod -R 755 /var/www/storage \
    && chmod -R 755 /var/www/bootstrap/cache

# Create necessary directories
RUN mkdir -p /var/www/storage/logs/scraping/social_media \
    && mkdir -p /var/www/storage/app/scraping/social_media \
    && chown -R www-data:www-data /var/www/storage

EXPOSE 9000

CMD ["php-fpm"]
