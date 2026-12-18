<?php
declare(strict_types=1);

namespace CSC411\Tests\Integration;

use CSC411\Tests\Doubles\FakeSession;
use Opencart\System\Engine\Config;
use Opencart\System\Engine\Event;
use Opencart\System\Engine\Factory;
use Opencart\System\Engine\Loader;
use Opencart\System\Engine\Registry;
use Opencart\System\Library\Cache;
use Opencart\System\Library\Cart\Cart;
use Opencart\System\Library\Cart\Customer;
use Opencart\System\Library\Cart\Tax;
use Opencart\System\Library\Cart\Weight;
use Opencart\System\Library\DB;
use Opencart\System\Library\Request;
use PHPUnit\Framework\TestCase;

/**
 * Base class for integration tests: REAL OpenCart classes working together on the REAL
 * Docker database (seeded by docker/db/initdb/02-seed.sql). Nothing is faked except the
 * HTTP session storage, which is an in-memory array (FakeSession): it only holds the
 * session id and customer_id, and is not one of the modules under test.
 *
 * Wiring follows system/framework.php and catalog/controller/startup/setting.php:
 * Config (settings loaded from oc_setting), Event, Factory, Loader, Cache, DB, Request,
 * Customer, Tax, Weight and Cart are all the real classes.
 *
 * Isolation: every test runs inside a database transaction that is rolled back in
 * tearDown(), so the seed data is the same for every test and for the next run.
 *
 * Needs the Docker environment: docker compose up -d --wait
 * Connection: CSC411_DB_HOST (default 127.0.0.1) and CSC411_DB_PORT (default 3307).
 */
abstract class IntegrationTestCase extends TestCase
{
    // Seed IDs (docker/db/initdb/02-seed.sql)
    protected const PRODUCT_STOCK5 = 1000;   // stock 5, price 50.00
    protected const PRODUCT_MIN3 = 1001;     // minimum quantity 3, price 10.00
    protected const PRODUCT_OPTION = 1002;   // price 25.00, category Monitors (28), a child of Components (25)
    protected const PRODUCT_PLAIN = 1003;    // price 100.00, tax class 9
    protected const PRODUCT_DISABLED = 1005; // status 0
    protected const CUSTOMER_MAIN = 1000;    // has used TESTONCEPERCUST once
    protected const CUSTOMER_SECOND = 1001;  // has not used it

    // Default OpenCart order statuses (oc_order_status)
    protected const STATUS_PENDING = 1;
    protected const STATUS_PROCESSING = 2;
    protected const STATUS_CANCELED = 7;

    protected Registry $registry;
    protected DB $db;
    protected Config $config;
    protected FakeSession $session;

    protected function setUp(): void
    {
        $storage = DIR_STORAGE . 'cache/';
        if (!is_dir($storage)) {
            mkdir($storage, 0777, true);
        }
        defined('DIR_CACHE') || define('DIR_CACHE', $storage);

        $this->registry = new Registry();
        $this->db = self::connect();
        $this->db->query('START TRANSACTION');

        $this->config = new Config();
        $this->config->set('application', 'Catalog');
        foreach ($this->db->query("SELECT `key`, `value`, `serialized` FROM `" . DB_PREFIX . "setting` WHERE `store_id` = '0'")->rows as $setting) {
            $this->config->set($setting['key'], $setting['serialized'] ? json_decode($setting['value'], true) : $setting['value']);
        }
        // Set by the storefront start-up controllers (store, language, customer group) for the default store.
        $this->config->set('config_store_id', 0);
        $this->config->set('config_language_id', 1);

        $this->registry->set('db', $this->db);
        $this->registry->set('config', $this->config);
        $this->registry->set('event', new Event($this->registry));
        $this->registry->set('factory', new Factory($this->registry));
        $this->registry->set('load', new Loader($this->registry));
        $this->registry->set('cache', new Cache('file', 3600));
        $this->registry->set('request', new Request());

        $this->session = new FakeSession('csc411-it-' . bin2hex(random_bytes(6)));
        $this->registry->set('session', $this->session);

        $this->startShopping();
    }

    protected function tearDown(): void
    {
        $this->db->query('ROLLBACK');
    }

    /** (Re)build the customer, tax, weight and cart objects, as a new page request would. */
    protected function startShopping(): void
    {
        $this->registry->set('customer', new Customer($this->registry));
        $this->registry->set('tax', new Tax($this->registry));
        $this->registry->set('weight', new Weight($this->registry));
        $this->registry->set('cart', new Cart($this->registry));
    }

    /** Log a seeded customer in for the next request (the real Customer reads session customer_id). */
    protected function loginAs(int $customerId): void
    {
        $this->session->data['customer_id'] = $customerId;
        $this->startShopping();
        self::assertSame($customerId, $this->customer()->getId(), "seed customer $customerId must exist and be enabled");
    }

    protected function cart(): Cart
    {
        return $this->registry->get('cart');
    }

    protected function customer(): Customer
    {
        return $this->registry->get('customer');
    }

    /** Load a real catalog model through the real Loader (events, proxy) and return it. */
    protected function model(string $route): object
    {
        $this->registry->get('load')->model($route);

        return $this->registry->get('model_' . str_replace('/', '_', $route));
    }

    /** @return array<int, array<string, mixed>> */
    protected function rows(string $sql): array
    {
        return $this->db->query($sql)->rows;
    }

    protected function value(string $sql): mixed
    {
        $row = $this->db->query($sql)->row;

        return $row ? reset($row) : null;
    }

    private static function connect(): DB
    {
        $host = getenv('CSC411_DB_HOST') ?: '127.0.0.1';
        $port = getenv('CSC411_DB_PORT') ?: '3307';

        try {
            return new DB('mysqli', $host, 'opencart', 'opencart', 'opencart', $port);
        } catch (\Throwable $e) {
            self::fail("Cannot reach the test database at $host:$port. Start it first: docker compose up -d --wait\n" . $e->getMessage());
        }
    }
}
