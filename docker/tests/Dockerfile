# Test runner for the PHPUnit suites: PHP 8.2 CLI (same PHP minor version as the web
# container) with mysqli for the integration tests, Xdebug for statement AND branch
# coverage (PCOV cannot measure branches), Composer and Git.
# Not started by "docker compose up": it is in the "tools" profile and is run with
#   docker compose run --rm tests <command>
FROM php:8.2-cli-bookworm

RUN apt-get update \
 && apt-get install -y --no-install-recommends git unzip \
 && docker-php-ext-install -j"$(nproc)" mysqli \
 && pecl install xdebug-3.4.2 \
 && docker-php-ext-enable xdebug \
 && rm -rf /var/lib/apt/lists/* /tmp/pear

COPY --from=composer:2.9 /usr/bin/composer /usr/bin/composer

# Xdebug stays off unless a command asks for coverage (XDEBUG_MODE=coverage).
ENV XDEBUG_MODE=off \
    COMPOSER_ALLOW_SUPERUSER=1 \
    TZ=UTC

WORKDIR /app
