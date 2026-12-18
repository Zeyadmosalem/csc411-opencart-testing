<?php
declare(strict_types=1);

namespace CSC411\Tests\Integration;

use Opencart\Catalog\Model\Marketing\Coupon;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\Attributes\TestDox;

/**
 * Cart ↔ Coupons: the real coupon model decides from the real cart contents, the logged-in
 * customer and the coupon tables (oc_coupon, oc_coupon_product, oc_coupon_history).
 */
#[CoversClass(Coupon::class)]
final class CartCouponIntegrationTest extends IntegrationTestCase
{
    #[TestDox('TC-F4-IT-03 (REQ-07g): TESTPRODUCT is accepted only when its product (1003) is in the cart, and only that product is eligible')]
    public function testProductRestrictedCouponFollowsTheCart(): void
    {
        $this->cart()->add(self::PRODUCT_STOCK5, 1);
        $this->startShopping();
        self::assertSame([], $this->model('marketing/coupon')->getCoupon('TESTPRODUCT'), 'rejected: no eligible product in the cart');

        $this->cart()->add(self::PRODUCT_PLAIN, 1);
        $this->startShopping();
        $coupon = $this->model('marketing/coupon')->getCoupon('TESTPRODUCT');

        self::assertSame('TESTPRODUCT', $coupon['code'] ?? null, 'accepted once product 1003 is in the cart');
        self::assertSame([self::PRODUCT_PLAIN], array_map('intval', $coupon['product']), 'only 1003 is discounted, not 1000');
    }

    #[TestDox('TC-F4-IT-04 (REQ-07e/f): usage history and login come from the database – TESTONCEPERCUST is used up for customer 1000 but not for 1001; TESTLOGIN needs a login')]
    public function testCustomerHistoryAndLoginComeFromTheDatabase(): void
    {
        $this->cart()->add(self::PRODUCT_PLAIN, 1);
        $this->startShopping();
        self::assertSame([], $this->model('marketing/coupon')->getCoupon('TESTLOGIN'), 'guest: login-only coupon rejected');

        $this->loginAs(self::CUSTOMER_MAIN);
        $this->cart()->add(self::PRODUCT_PLAIN, 1);
        $this->startShopping();
        self::assertNotSame([], $this->model('marketing/coupon')->getCoupon('TESTLOGIN'), 'logged in: login-only coupon accepted');
        self::assertSame([], $this->model('marketing/coupon')->getCoupon('TESTONCEPERCUST'), 'customer 1000 already used it (oc_coupon_history)');

        $this->loginAs(self::CUSTOMER_SECOND);
        $this->cart()->add(self::PRODUCT_PLAIN, 1);
        $this->startShopping();
        self::assertNotSame([], $this->model('marketing/coupon')->getCoupon('TESTONCEPERCUST'), 'customer 1001 has not used it');
    }

    #[TestDox('TC-F4-IT-07 (REQ-07g): TESTCATEGORY (category Components) accepts product 1002 from its subcategory Monitors through oc_category_path, and rejects a cart without it')]
    public function testCategoryCouponIncludesSubcategories(): void
    {
        $this->cart()->add(self::PRODUCT_PLAIN, 1);          // in Desktops (20) only
        $this->startShopping();
        self::assertSame([], $this->model('marketing/coupon')->getCoupon('TESTCATEGORY'), 'rejected: no product of Components or its subcategories');

        $this->cart()->add(self::PRODUCT_OPTION, 1);         // in Monitors (28), a child of Components (25)
        $this->startShopping();
        $coupon = $this->model('marketing/coupon')->getCoupon('TESTCATEGORY');

        self::assertSame('TESTCATEGORY', $coupon['code'] ?? null, 'accepted: the subcategory counts');
        self::assertSame([self::PRODUCT_OPTION], array_map('intval', $coupon['product']), 'only 1002 is eligible');
    }
}
