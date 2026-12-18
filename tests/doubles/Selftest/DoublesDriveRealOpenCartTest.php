<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles\Selftest;

use CSC411\Tests\Doubles\CatalogFixture;
use CSC411\Tests\Doubles\Rows;
use Opencart\Catalog\Model\Marketing\Coupon;
use PHPUnit\Framework\Attributes\CoversNothing;
use PHPUnit\Framework\TestCase;

/**
 * Proof that the doubles can drive the real OpenCart classes the team will test:
 * Coupon::getCoupon() and Cart::getProducts() run unchanged, with no database.
 * These are wiring checks, NOT the component tests (those live in tests/component).
 */
#[CoversNothing]
final class DoublesDriveRealOpenCartTest extends TestCase
{
    public function testRealCouponModelRunsOnTheDoubles(): void
    {
        $f = CatalogFixture::create();
        $f->db->onTable('coupon', [Rows::coupon()]);
        $f->cart->withProduct(1003, 100.0);
        $coupon = $f->model(Coupon::class, 'marketing/coupon');

        $result = $coupon->getCoupon('TEST10P');

        self::assertSame('TEST10P', $result['code']);
        self::assertSame([], $result['product']);
        self::assertCount(1, $f->db->queriesContaining("`code` = 'TEST10P'"));
    }

    public function testRealCouponModelSeesTheFakeCustomer(): void
    {
        $f = CatalogFixture::create();
        $f->db->onTable('coupon', [Rows::coupon(['logged' => 1])]);
        $f->cart->withProduct(1003, 100.0);
        $coupon = $f->model(Coupon::class, 'marketing/coupon');

        self::assertSame([], $coupon->getCoupon('TEST10P'), 'guest cannot use a login-only coupon');

        $f->loginAs(1000);
        $coupon = $f->model(Coupon::class, 'marketing/coupon');
        self::assertNotSame([], $coupon->getCoupon('TEST10P'));
    }

    public function testRealCartReadsItsLinesFromFakeDb(): void
    {
        $f = CatalogFixture::create();
        $f->db->onTable('cart', [Rows::cart(1003, quantity: 2)]);
        $f->db->onTable('product_to_store', [Rows::product(1003, ['price' => '100.0000', 'minimum' => 3])]);

        $cart = $f->useRealCart();
        $line = $cart->getProducts()[1];

        self::assertSame(1003, $line['product_id']);
        self::assertEquals(200.0, $line['total']);
        self::assertFalse($line['minimum_status'], 'quantity 2 is below minimum 3');
        self::assertTrue($line['stock_status']);
        self::assertEquals(200.0, $cart->getSubTotal());
    }
}
