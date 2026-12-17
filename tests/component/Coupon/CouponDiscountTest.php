<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Coupon;

use CSC411\Tests\Doubles\Rows;
use Opencart\Catalog\Model\Extension\Opencart\Total\Coupon as CouponTotal;
use PHPUnit\Framework\Attributes\CoversMethod;
use PHPUnit\Framework\Attributes\TestDox;

/**
 * Component tests of the coupon order total (REQ-08): how much the discount is once
 * getCoupon() has accepted the code. Class under test: the bundled "coupon" total
 * extension, Total\Coupon::getTotal(), with the real Coupon model behind it.
 */
#[CoversMethod(CouponTotal::class, 'getTotal')]
final class CouponDiscountTest extends CouponTestCase
{
    /** @return array{discount: float, total: float, lines: list<array<string, mixed>>} */
    private function applyCoupon(): array
    {
        $this->couponModel();   // registers model_marketing_coupon with the base data
        $this->f->session->data['coupon'] = self::CODE;
        $this->f->load->provideLanguage('extension/opencart/total/coupon', ['text_coupon' => 'Coupon (%s)']);

        $totals = [];
        $taxes = [];
        $total = $this->f->cart->getSubTotal();

        $this->f->model(CouponTotal::class)->getTotal($totals, $taxes, $total);

        $discount = 0.0;

        foreach ($totals as $line) {
            if ($line['code'] === 'coupon') {
                $discount = -$line['value'];
            }
        }

        return ['discount' => round($discount, 2), 'total' => round($total, 2), 'lines' => $totals];
    }

    #[TestDox('TC-F4-CT-16 (DT-01, REQ-08): 10 % on a 120.00 eligible product gives 12.00 off')]
    public function testPercentDiscountOnEligibleProduct(): void
    {
        $result = $this->applyCoupon();

        self::assertSame(12.0, $result['discount']);
        self::assertSame(108.0, $result['total']);
        self::assertSame('Coupon (DTBASE)', $result['lines'][0]['title']);
    }

    #[TestDox('TC-F4-CT-17 (DT-14, REQ-08): with an eligible and a non-eligible product, only the eligible one is discounted')]
    public function testOnlyEligibleProductIsDiscounted(): void
    {
        $this->f->cart->withProduct(self::PROD_B, 120.0);   // subtotal 240.00

        $result = $this->applyCoupon();

        self::assertSame(12.0, $result['discount'], '12.00, not 24.00');
        self::assertSame(228.0, $result['total']);
    }

    #[TestDox('TC-F4-CT-18 (REQ-08, RR-15): a fixed 20.00 coupon never discounts more than the eligible products cost (15.00)')]
    public function testFixedDiscountIsCappedAtTheEligibleSubtotal(): void
    {
        // Eligible product A costs 15.00, non-eligible B 120.00 (cart 135.00). The fixed
        // amount must be capped at the ELIGIBLE subtotal (15.00), not at the cart total:
        // the later "discount greater than total" check alone would still allow 20.00.
        $this->coupon['type'] = 'F';
        $this->coupon['discount'] = '20.0000';
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_A, 15.0);
        $this->f->cart->withProduct(self::PROD_B, 120.0);

        $result = $this->applyCoupon();

        self::assertSame(15.0, $result['discount'], 'capped at the eligible 15.00, not 20.00');
        self::assertSame(120.0, $result['total']);
    }

    #[TestDox('TC-F4-CT-19 (REQ-07/08): a rejected coupon adds no discount line and leaves the total unchanged')]
    public function testRejectedCouponChangesNothing(): void
    {
        $this->coupon['date_end'] = Rows::day(-1);

        $result = $this->applyCoupon();

        self::assertSame([], $result['lines']);
        self::assertSame(120.0, $result['total']);
    }
}
