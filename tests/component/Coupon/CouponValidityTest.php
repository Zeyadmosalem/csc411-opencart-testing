<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Coupon;

use CSC411\Tests\Doubles\Rows;
use Opencart\Catalog\Model\Marketing\Coupon;
use PHPUnit\Framework\Attributes\CoversMethod;
use PHPUnit\Framework\Attributes\Group;
use PHPUnit\Framework\Attributes\TestDox;

/**
 * Component tests of Coupon::getCoupon() (REQ-07), one per decision-table rule.
 * Each rejection test makes exactly one condition false (decision table, section 3).
 * IDs: TC-F4-CT-nn, traced to the decision-table case TC-F4-DT-nn they implement.
 */
#[CoversMethod(Coupon::class, 'getCoupon')]
final class CouponValidityTest extends CouponTestCase
{
    #[TestDox('TC-F4-CT-01 (DT-01, R1): every condition true with every limit set is accepted')]
    public function testAllConditionsTrueIsAccepted(): void
    {
        $result = $this->couponModel()->getCoupon(self::CODE);

        $this->assertAccepted($result);
        self::assertSame([self::PROD_A], $result['product'], 'only the eligible product in the cart is listed');
    }

    #[TestDox('TC-F4-CT-02 (DT-02, R1): no dates, no minimum, no limits, no restriction, guest is accepted')]
    public function testNoLimitsGuestIsAccepted(): void
    {
        $this->coupon = Rows::coupon([
            'coupon_id' => self::COUPON_ID, 'code' => self::CODE,
            'date_start' => '0000-00-00', 'date_end' => '0000-00-00',
            'total' => '0.0000', 'uses_total' => 0, 'uses_customer' => 0, 'logged' => 0,
        ]);
        $this->restrictedProducts = [];
        $this->asGuest();

        $result = $this->couponModel()->getCoupon(self::CODE);

        $this->assertAccepted($result);
        self::assertSame([], $result['product'], 'no restriction: the discount applies to the whole cart');
    }

    #[TestDox('TC-F4-CT-03 (DT-03, R2): a code that does not exist is rejected')]
    public function testUnknownCodeIsRejected(): void
    {
        $this->assertRejected($this->couponModel()->getCoupon('NOSUCHCODE'));
    }

    #[TestDox('TC-F4-CT-04 (DT-04, R2): a disabled coupon is rejected, and the lookup asks for enabled coupons only')]
    public function testDisabledCouponIsRejected(): void
    {
        // OpenCart rejects a disabled coupon in SQL (`status` = '1' in getCouponByCode()), so the
        // FakeDb rule in CouponTestCase answers like that query. The assertion on the SQL text
        // below is what proves the PRODUCTION code asks for enabled coupons only.
        $this->coupon['status'] = 0;

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
        self::assertCount(1, $this->f->db->queriesMatching("/FROM `oc_coupon` WHERE `code` = 'DTBASE' AND `status` = '1'/"));
    }

    #[TestDox('TC-F4-CT-05 (DT-05, R3; TC-F4-BVA-04): a coupon that starts tomorrow is rejected')]
    public function testNotStartedIsRejected(): void
    {
        $this->coupon['date_start'] = Rows::day(1);

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-06 (DT-06, R3; TC-F4-BVA-07): a coupon that ended yesterday is rejected')]
    public function testExpiredIsRejected(): void
    {
        $this->coupon['date_end'] = Rows::day(-1);

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-07 (DT-07, R4; TC-F4-BVA-01): subtotal 99.99 below the minimum 100.00 is rejected')]
    public function testBelowMinimumTotalIsRejected(): void
    {
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_C, 99.99);

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-08 (TC-F4-BVA-02): subtotal exactly 100.00 meets the minimum and is accepted')]
    public function testExactlyMinimumTotalIsAccepted(): void
    {
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_C, 100.00);

        $this->assertAccepted($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-20 (TC-F4-BVA-03): subtotal 100.01, one cent above the minimum 100.00, is accepted')]
    public function testJustAboveMinimumTotalIsAccepted(): void
    {
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_C, 100.01);

        $this->assertAccepted($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-09 (DT-08, R5): uses per coupon 2, already used twice by others, is rejected')]
    public function testCouponUsesExhaustedIsRejected(): void
    {
        $this->coupon['uses_total'] = 2;
        $this->usesSoFar = 2;

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-10 (DT-09, R6): this customer already used it once (limit 1) is rejected')]
    public function testCustomerUsesExhaustedIsRejected(): void
    {
        $this->usesSoFar = 1;
        $this->usesByThisCustomer = 1;

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-11 (DT-10, R7): a guest cannot use a login-only coupon')]
    public function testGuestOnLoginOnlyCouponIsRejected(): void
    {
        $this->asGuest();

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-12 (DT-11, R8): a cart with no eligible product is rejected')]
    public function testNoEligibleProductIsRejected(): void
    {
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_B, 120.0);

        $this->assertRejected($this->couponModel()->getCoupon(self::CODE));
    }

    #[TestDox('TC-F4-CT-13 (DT-13, R1): a product in any category the coupon-category lookup returns (here a subcategory) is accepted')]
    public function testProductInSubcategoryIsAccepted(): void
    {
        $this->restrictedProducts = [];
        $this->restrictedCategories = [self::DT_CAT, self::DT_SUBCAT];   // the query adds subcategories via category_path
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_D, 120.0);

        $result = $this->couponModel()->getCoupon(self::CODE);

        $this->assertAccepted($result);
        self::assertContains(self::PROD_D, $result['product']);
        self::assertSame(['catalog/product'], $this->f->load->loadedModels());
    }

    #[TestDox('TC-F4-CT-14 (TC-F4-BVA-05): a coupon that starts today is accepted')]
    public function testStartsTodayIsAccepted(): void
    {
        $this->coupon['date_start'] = Rows::day(0);

        $this->assertAccepted($this->couponModel()->getCoupon(self::CODE));
    }

    /**
     * Expected to FAIL: known defect RR-05. The team decided the end date is inclusive
     * (6 Dec), but getCoupon() requires strtotime(date_end) > now, and the end date is
     * read as 00:00 at its start, so the coupon stops working on its last day.
     * Excluded from the default run (group known-defect); run it with
     *   vendor/bin/phpunit --group known-defect
     */
    #[Group('known-defect')]
    #[TestDox('TC-F4-CT-15 (DT-12, TC-F4-BVA-06): a coupon whose end date is today is accepted [RR-05, expected to fail]')]
    public function testEndsTodayIsAccepted(): void
    {
        $this->coupon['date_end'] = Rows::day(0);

        $this->assertAccepted($this->couponModel()->getCoupon(self::CODE), 'RR-05: end date must be inclusive');
    }
}
