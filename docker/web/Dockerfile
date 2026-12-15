# OpenCart 4.1.0.4 (system under test) on PHP 8.2 + Apache.
#
# The code comes from the official release zip, pinned by version and SHA-256,
# so every laptop and CI run the same SUT. The database is NOT created here:
# MySQL loads docker/db/initdb/*.sql on start (see docker-compose.yml).
FROM php:8.2-apache-bookworm

ARG OPENCART_VERSION=4.1.0.4
ARG OPENCART_SHA256=cdef537f5a0a7e1b4ddbe16f589dd2e80b10150a09bfbe93ce76ef2d5c3218c0

# PHP extensions OpenCart checks for: mysqli, gd, curl, openssl, zlib (+ zip).
# curl, openssl and zlib are already compiled into the official image.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      libfreetype6-dev libjpeg62-turbo-dev libpng-dev libzip-dev unzip \
 && docker-php-ext-configure gd --with-freetype --with-jpeg \
 && docker-php-ext-install -j"$(nproc)" gd zip mysqli \
 && rm -rf /var/lib/apt/lists/*

# Download, verify and unpack OpenCart.
#  - upload/            -> /var/www/html          (web root)
#  - system/storage/    -> /var/www/storage       (outside the web root, as OpenCart advises)
#  - install/           -> /opt/opencart-install  (kept only to regenerate the base SQL; not served)
RUN curl -fsSL -o /tmp/opencart.zip \
      "https://github.com/opencart/opencart/releases/download/${OPENCART_VERSION}/opencart-${OPENCART_VERSION}.zip" \
 && echo "${OPENCART_SHA256}  /tmp/opencart.zip" | sha256sum -c - \
 && unzip -q /tmp/opencart.zip 'upload/*' -d /tmp/opencart \
 && cp -a /tmp/opencart/upload/. /var/www/html/ \
 && mv /var/www/html/system/storage /var/www/storage \
 && mv /var/www/html/install /opt/opencart-install \
 && rm -f /var/www/html/config-dist.php /var/www/html/admin/config-dist.php \
 && rm -rf /tmp/opencart /tmp/opencart.zip

# Config files read the database and URL settings from environment variables.
COPY config.php /var/www/html/config.php
COPY admin-config.php /var/www/html/admin/config.php
COPY php.ini /usr/local/etc/php/conf.d/opencart.ini

RUN a2enmod rewrite \
 && chown -R www-data:www-data /var/www/html /var/www/storage

HEALTHCHECK --interval=5s --timeout=5s --start-period=20s --retries=12 \
  CMD curl -fsS -o /dev/null http://localhost/index.php || exit 1
