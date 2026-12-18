<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Coupon;

use CSC411\Tests\Doubles\StubModel;
use Opencart\Catalog\Model\Extension\Opencart\Total\Coupon as CouponTotal;
use Opencart\Catalog\Model\Marketing\Coupon;
use PHPUnit\Framework\Attributes\CoversMethod;
use PHPUnit\Framework\Attributes\Group;
use PHPUnit\Framework\Attributes\TestDox;

/**
 * White-box path tests for Coupon::getCoupon() (catalog/model/marketing/coupon.php, lines 60-80).
 *
 * The black-box tests already run every line and branch of getCoupon() (coverage/initial),
 * but not every PATH through the eligible-product loop. These tests take the two paths the
 * black-box cases never combine, written from the code:
 *   - a product that matches the product list skips the category checks (outer `continue`);
 *   - a product that matches two eligible categories: the inner `continue` only moves to the
 *     next category, so the product is listed twice (static-analysis finding SA-08).
 */
#[Group('white-box')]
#[CoversMethod(Coupon::class, 'getCoupon')]
final class CouponWhiteBoxTest extends CouponTestCase
{
    /** Category lookup stub: $map[product][category] = number of matches. */
    private function categoryLookup(array $map): StubModel
    {
        $stub = new StubModel([
            'getTotalCategoriesByCategoryId' => fn (int $productId, int $categoryId) => $map[$productId][$categoryId] ?? 0,
        ]);
        $this->f->load->provide('catalog/product', $stub);

        return $stub;
    }

    #[TestDox('TC-F4-WB-01 (lines 63-67): a product on the coupon\'s product list is accepted without any category lookup')]
    public function testProductListMatchSkipsTheCategoryChecks(): void
    {
        $this->restrictedProducts = [self::PROD_A];
        $this->restrictedCategories = [self::DT_CAT];
        $model = $this->couponModel();
        $lookup = $this->categoryLookup([self::PROD_A => [self::DT_CAT => 1]]);

        $result = $model->getCoupon(self::CODE);

        $this->assertAccepted($result);
        self::assertSame([self::PROD_A], $result['product'], 'listed once');
        self::assertSame([], $lookup->callsTo('getTotalCategoriesByCategoryId'), 'the outer continue skips the category loop');
    }

    #[TestDox('TC-F4-WB-02 (lines 70-77, SA-08): a product in two eligible categories is listed twice, but the shopper is still discounted once')]
    public function testProductInTwoEligibleCategoriesIsDiscountedOnce(): void
    {
        $this->restrictedProducts = [];
        $this->restrictedCategories = [self::DT_CAT, self::DT_SUBCAT];
        $this->f->cart->clear();
        $this->f->cart->withProduct(self::PROD_D, 120.0);
        $model = $this->couponModel();
        $this->categoryLookup([self::PROD_D => [self::DT_CAT => 1, self::DT_SUBCAT => 1]]);

        $result = $model->getCoupon(self::CODE);

        // What the code does (SA-08): the inner `continue` only skips to the next category.
        self::assertSame([self::PROD_D, self::PROD_D], $result['product'], 'listed once per matching category');

        // Why it is harmless: the order total checks eligibility with in_array(), so the
        // duplicate does not double the discount. 10 % of 120.00 = 12.00, not 24.00.
        $this->f->session->data['coupon'] = self::CODE;
        $this->f->load->provideLanguage('extension/opencart/total/coupon', ['text_coupon' => 'Coupon (%s)']);
        $totals = [];
        $taxes = [];
        $total = $this->f->cart->getSubTotal();
        $this->f->model(CouponTotal::class)->getTotal($totals, $taxes, $total);

        self::assertEqualsWithDelta(-12.0, $totals[0]['value'], 0.001);
        self::assertEqualsWithDelta(108.0, $total, 0.001);
    }
}
