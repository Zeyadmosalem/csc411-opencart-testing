<?php
// Storefront config for the Docker test environment.
// Same constants OpenCart's installer writes (install/cli_install.php), but the
// URL and database settings come from environment variables set in docker-compose.yml.

// APPLICATION
define('APPLICATION', 'Catalog');

// HTTP
define('HTTP_SERVER', getenv('OC_HTTP_SERVER') ?: 'http://localhost:8080/');

// DIR
define('DIR_OPENCART', '/var/www/html/');
define('DIR_APPLICATION', DIR_OPENCART . 'catalog/');
define('DIR_SYSTEM', DIR_OPENCART . 'system/');
define('DIR_EXTENSION', DIR_OPENCART . 'extension/');
define('DIR_IMAGE', DIR_OPENCART . 'image/');
define('DIR_STORAGE', '/var/www/storage/');
define('DIR_LANGUAGE', DIR_APPLICATION . 'language/');
define('DIR_TEMPLATE', DIR_APPLICATION . 'view/template/');
define('DIR_CONFIG', DIR_SYSTEM . 'config/');
define('DIR_CACHE', DIR_STORAGE . 'cache/');
define('DIR_DOWNLOAD', DIR_STORAGE . 'download/');
define('DIR_LOGS', DIR_STORAGE . 'logs/');
define('DIR_SESSION', DIR_STORAGE . 'session/');
define('DIR_UPLOAD', DIR_STORAGE . 'upload/');

// DB
define('DB_DRIVER', 'mysqli');
define('DB_HOSTNAME', getenv('OC_DB_HOSTNAME') ?: 'db');
define('DB_USERNAME', getenv('OC_DB_USERNAME') ?: 'opencart');
define('DB_PASSWORD', getenv('OC_DB_PASSWORD') ?: 'opencart');
define('DB_DATABASE', getenv('OC_DB_DATABASE') ?: 'opencart');
define('DB_PREFIX', 'oc_');
define('DB_PORT', getenv('OC_DB_PORT') ?: '3306');

// Cache
define('CACHE_ENGINE', 'file');
