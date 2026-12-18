<?php
/**
 * PHPUnit bootstrap: loads OpenCart 4.1.0.4 from sut/ the same way OpenCart's own
 * system/startup.php and system/framework.php do, without starting the application.
 *
 * Nothing here opens a database connection. Component tests put the doubles from
 * tests/doubles into a real \Opencart\System\Engine\Registry instead.
 */
declare(strict_types=1);

date_default_timezone_set('UTC');

$root = dirname(__DIR__);
$upload = $root . '/sut/upload/';

if (!is_file($upload . 'system/engine/autoloader.php')) {
    fwrite(STDERR, "OpenCart source not found in sut/. Check it out first:\n"
        . "  git clone --branch 4.1.0.4 --depth 1 https://github.com/opencart/opencart.git sut\n");
    exit(1);
}

require $root . '/vendor/autoload.php';

// Constants OpenCart code reads at run time. VERSION and DB_PREFIX match docker/web/config.php;
// the directories point at sut/upload and a temporary storage folder instead of /var/www.
defined('VERSION') || define('VERSION', '4.1.0.4');
defined('DB_PREFIX') || define('DB_PREFIX', 'oc_');
defined('DIR_OPENCART') || define('DIR_OPENCART', $upload);
defined('DIR_SYSTEM') || define('DIR_SYSTEM', $upload . 'system/');
defined('DIR_EXTENSION') || define('DIR_EXTENSION', $upload . 'extension/');
defined('DIR_CATALOG') || define('DIR_CATALOG', $upload . 'catalog/');
defined('DIR_APPLICATION') || define('DIR_APPLICATION', $upload . 'catalog/');
defined('DIR_STORAGE') || define('DIR_STORAGE', sys_get_temp_dir() . '/csc411-opencart-storage/');

// OpenCart's own autoloader and helpers, registered as in system/framework.php.
require_once DIR_SYSTEM . 'engine/autoloader.php';
require_once DIR_SYSTEM . 'helper/general.php';
require_once DIR_SYSTEM . 'helper/validation.php';

$autoloader = new \Opencart\System\Engine\Autoloader();
$autoloader->register('Opencart\Catalog', DIR_CATALOG);
$autoloader->register('Opencart\Admin', $upload . 'admin/');
$autoloader->register('Opencart\Extension', DIR_EXTENSION);
$autoloader->register('Opencart\System', DIR_SYSTEM);
// Bundled "opencart" extension (order totals such as the coupon), as catalog/controller/startup/extension.php does.
$autoloader->register('Opencart\Catalog\Model\Extension\Opencart', DIR_EXTENSION . 'opencart/catalog/model/');
