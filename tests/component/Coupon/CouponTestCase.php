<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Coupon;

use CSC411\Tests\Doubles\CatalogFixture;
use CSC411\Tests\Doubles\Rows;
use CSC411\Tests\Doubles\StubModel;
use Opencart\Catalog\Model\Marketing\Coupon;
use PHPUnit\Framework\TestCase;

/**
 * Shared set-up for the coupon component tests: the "base coupon" and "base situation"
 * from Osama's decision table (docs/test-design/decision-table.md, section 4), built with
 * the test doubles so the real Coupon model runs without a database.
 *
 * Base coupon: 10 %, enabled, start today-7, end today+7, minimum total 100.00,
 * uses per coupon 10 (0 used), uses per customer 1 (0 used), login required,
 * restricted to DT-PROD-A and DT-PROD-C.
 * Base situation: customer 1000 logged in, cart = 1 x DT-PROD-A (120.00).
 */
abstract class CouponTestCase extends TestCase
{
    protected const CODE = 'DTBASE';
    protected const COUPON_ID = 2000;
    protected const CUSTOMER_ID = 1000;

    // Decision-table products (section 4) and category.
    protected const PROD_A = 3001;   // eligible, 120.00
    protected const PROD_B = 3002;   // not eligible, 120.00
    protected const PROD_C = 3003;   // eligible, 99.99
    protected const PROD_D = 3004;   // only in a subcategory of DT-CAT, 120.00
    protected const DT_CAT = 5000;
    protected const DT_SUBCAT = 5001;

    protected CatalogFixture $f;

    /** @var array<string, mixed> */
    protected array $coupon;

    /** @var list<int> */
    protected array $restrictedProducts = [self::PROD_A, self::PROD_C];

    /** @var list<int> categories returned by the coupon_category query (with subcategories) */
    protected array $restrictedCategories = [];

    protected int $usesSoFar = 0;
    protected int $usesByThisCustomer = 0;

    protected function setUp(): void
    {
        $this->f = CatalogFixture::create();
        $this->coupon = Rows::coupon([
            'coupon_id'     => self::COUPON_ID,
            'code'          => self::CODE,
            'type'          => 'P',
            'discount'      => '10.0000',
            'total'         => '100.0000',
            'date_start'    => Rows::day(-7),
            'date_end'      => Rows::day(7),
            'uses_total'    => 10,
            'uses_customer' => 1,
            'logged'        => 1,
        ]);
        $this->f->loginAs(self::CUSTOMER_ID);
        $this->f->cart->withProduct(self::PROD_A, 120.0);
    }

    /**
     * Load the coupon data into FakeDb and build the real Coupon model.
     * Call it after changing $this->coupon or the other set-up fields.
     */
    protected function couponModel(): Coupon
    {
        $db = $this->f->db;
        $code = $this->coupon['code'];

        // getCouponByCode(): the SQL itself filters `status` = '1', so a disabled coupon
        // is simply not returned. Mirror that here.
        $db->onTable('coupon', fn (string $sql) =>
            (str_contains($sql, "`code` = '" . $db->escape((string)$code) . "'") && (int)$this->coupon['status'] === 1)
                ? [$this->coupon] : []);

        $db->onTable('coupon_product', array_map(
            fn (int $id) => ['coupon_id' => self::COUPON_ID, 'product_id' => $id], $this->restrictedProducts));
        $db->onTable('coupon_category', array_map(
            fn (int $id) => ['coupon_id' => self::COUPON_ID, 'category_id' => $id], $this->restrictedCategories));

        // getTotalHistories() and getTotalHistoriesByCustomerId() both read coupon_history.
        $db->onRegex('/FROM `oc_coupon_history`(?!.*`customer_id`)/s', [['total' => $this->usesSoFar]]);
        $db->onRegex('/FROM `oc_coupon_history`.*`ch`.`customer_id` = \'(\d+)\'/s',
            fn (string $sql, array $m) => [['total' => (int)$m[1] === self::CUSTOMER_ID ? $this->usesByThisCustomer : 0]]);

        // Category restrictions load catalog/product; DT-PROD-D is only in the subcategory.
        $this->f->load->provide('catalog/product', new StubModel([
            'getTotalCategoriesByCategoryId' => fn (int $productId, int $categoryId) =>
                ($productId === self::PROD_D && $categoryId === self::DT_SUBCAT) ? 1 : 0,
        ]));

        return $this->f->model(Coupon::class, 'marketing/coupon');
    }

    protected function asGuest(): void
    {
        $this->f->customer->logout();
        unset($this->f->session->data['customer_id']);
    }

    /** @param array<string, mixed> $result */
    protected function assertAccepted(array $result, string $message = ''): void
    {
        self::assertNotSame([], $result, $message ?: 'coupon should be accepted');
        self::assertSame(self::CODE, $result['code']);
    }

    /** @param array<string, mixed> $result */
    protected function assertRejected(array $result, string $message = ''): void
    {
        self::assertSame([], $result, $message ?: 'coupon should be rejected');
    }
}
