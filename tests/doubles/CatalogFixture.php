<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

use Opencart\System\Engine\Config;
use Opencart\System\Engine\Registry;

/**
 * One call builds a real OpenCart Registry for the storefront (catalog) with every
 * collaborator replaced by a double, so a component test can build a real model or
 * library class on top of it. Each double is a typed public property for set-up/asserts.
 *
 *   $f = CatalogFixture::create();
 *   $f->db->onTable('coupon', [...]);
 *   $f->loginAs(1000);
 *   $f->cart->withProduct(1003, price: 100.0);
 *   $coupon = $f->model(\Opencart\Catalog\Model\Marketing\Coupon::class, 'marketing/coupon');
 *   $coupon->getCoupon('TEST10P');
 *
 * Registry keys set: db, config, session, customer, cart, tax, load, weight, language.
 * Config defaults match the Docker store: store 0, language 1, customer group 1, tax on.
 */
final class CatalogFixture
{
    public const CONFIG_DEFAULTS = [
        'config_store_id'          => 0,
        'config_language_id'       => 1,
        'config_customer_group_id' => 1,
        'config_tax'               => 1,
        'config_session_expire'    => 86400,
        'config_weight_class_id'   => 1,
        'config_length_class_id'   => 1,
        'config_currency'          => 'USD',
    ];

    public readonly Registry $registry;
    public readonly FakeDb $db;
    public readonly Config $config;
    public readonly FakeSession $session;
    public FakeCustomer $customer;
    /** FakeCart, or the real Cart after useRealCart(). */
    public FakeCart|\Opencart\System\Library\Cart\Cart $cart;
    public readonly FakeTax $tax;
    public readonly FakeLoader $load;
    public readonly FakeWeight $weight;
    public readonly FakeLanguage $language;

    /** @param array<string, mixed> $config overrides for CONFIG_DEFAULTS */
    public static function create(array $config = []): self
    {
        return new self($config);
    }

    /** @param array<string, mixed> $config */
    private function __construct(array $config)
    {
        $this->registry = new Registry();
        $this->db = new FakeDb();
        $this->config = new Config();
        $this->session = new FakeSession();
        $this->customer = FakeCustomer::guest();
        $this->tax = new FakeTax();
        $this->cart = new FakeCart($this->tax);
        $this->load = new FakeLoader($this->registry);
        $this->weight = new FakeWeight();
        $this->language = new FakeLanguage();

        foreach ($config + self::CONFIG_DEFAULTS as $key => $value) {
            $this->config->set($key, $value);
        }

        $this->registry->set('db', $this->db);
        $this->registry->set('config', $this->config);
        $this->registry->set('session', $this->session);
        $this->registry->set('customer', $this->customer);
        $this->registry->set('cart', $this->cart);
        $this->registry->set('tax', $this->tax);
        $this->registry->set('load', $this->load);
        $this->registry->set('weight', $this->weight);
        $this->registry->set('language', $this->language);
    }

    /** Log a customer in: replaces the customer double and sets session customer_id. */
    public function loginAs(int $customerId, int $groupId = 1): FakeCustomer
    {
        $this->customer = FakeCustomer::loggedIn($customerId, $groupId);
        $this->registry->set('customer', $this->customer);
        $this->session->data['customer_id'] = $customerId;

        return $this->customer;
    }

    /**
     * Swap FakeCart for the REAL OpenCart Cart, reading its rows from FakeDb. Use this
     * when the cart is the class under test (e.g. white-box tests of getProducts()).
     * Register the FakeDb rows (cart, product_to_store, ...) BEFORE calling: the real
     * constructor reads the cart straight away.
     */
    public function useRealCart(): \Opencart\System\Library\Cart\Cart
    {
        $cart = new \Opencart\System\Library\Cart\Cart($this->registry);
        $this->registry->set('cart', $cart);
        $this->cart = $cart;      // so $f->cart is the cart the code under test really uses

        return $cart;
    }

    /** Put a different object in the registry (e.g. the real Cart instead of FakeCart). */
    public function replace(string $key, object $value): void
    {
        $this->registry->set($key, $value);
    }

    /**
     * Build a real OpenCart model on this registry. If $route is given, the model is also
     * registered as `model_<route>`, because OpenCart models call themselves that way
     * (Coupon::getCoupon() calls $this->model_marketing_coupon->getCouponByCode()).
     *
     * @template T of \Opencart\System\Engine\Model
     * @param class-string<T> $class
     * @return T
     */
    public function model(string $class, ?string $route = null): object
    {
        $model = new $class($this->registry);

        if ($route !== null) {
            $this->load->provide($route, $model);
            $this->registry->set(FakeLoader::keyFor($route), $model);
        }

        return $model;
    }
}
