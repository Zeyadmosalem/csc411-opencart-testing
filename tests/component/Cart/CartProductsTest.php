<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Cart;

use CSC411\Tests\Doubles\CatalogFixture;
use CSC411\Tests\Doubles\Rows;
use Opencart\System\Library\Cart\Cart;
use PHPUnit\Framework\Attributes\CoversMethod;
use PHPUnit\Framework\Attributes\TestDox;
use PHPUnit\Framework\TestCase;

/**
 * Component tests of the real Cart::getProducts() and the totals built on it, reading
 * cart and product rows from FakeDb (no MySQL). Products mirror the Docker seed:
 * 1000 STOCK5 (stock 5, 50.00), 1001 MIN3 (minimum 3, 10.00), 1002 OPTION (25.00, required
 * option with values Red/Blue), 1003 PLAIN (100.00). IDs are numbered per feature:
 * TC-F2-CT-nn for adding to the cart (REQ-03), TC-F3-CT-nn for the cart contents (REQ-05, REQ-06).
 */
#[CoversMethod(Cart::class, 'getProducts')]
#[CoversMethod(Cart::class, 'getSubTotal')]
#[CoversMethod(Cart::class, 'hasStock')]
#[CoversMethod(Cart::class, 'hasMinimum')]
final class CartProductsTest extends TestCase
{
    private CatalogFixture $f;

    /** @var list<array<string, mixed>> */
    private array $cartRows = [];

    /** @var array<int, array<string, mixed>> product rows by product_id */
    private array $products = [];

    protected function setUp(): void
    {
        $this->f = CatalogFixture::create();
        $this->products = [
            1000 => Rows::product(1000, ['model' => 'STOCK5', 'quantity' => 5, 'price' => '50.0000']),
            1001 => Rows::product(1001, ['model' => 'MIN3', 'minimum' => 3, 'price' => '10.0000']),
            1002 => Rows::product(1002, ['model' => 'OPTION', 'price' => '25.0000']),
            1003 => Rows::product(1003, ['model' => 'PLAIN', 'price' => '100.0000']),
        ];
    }

    /** @param array<int|string, mixed> $option */
    private function inCart(int $productId, int $quantity, array $option = []): void
    {
        $this->cartRows[] = Rows::cart($productId, $quantity, $option, cartId: count($this->cartRows) + 1);
    }

    private function cart(): Cart
    {
        $this->f->db->onTable('cart', $this->cartRows);
        $this->f->db->onRegex("/FROM `oc_product_to_store`.*`p2s`.`product_id` = '(\\d+)'/s",
            fn (string $sql, array $m) => isset($this->products[(int)$m[1]]) ? [$this->products[(int)$m[1]]] : []);

        return $this->f->useRealCart();
    }

    #[TestDox('TC-F3-CT-01 (REQ-05): line total is price x quantity and the subtotal adds the lines')]
    public function testLineTotalsAndSubtotal(): void
    {
        $this->inCart(1003, 2);
        $this->inCart(1000, 1);

        $cart = $this->cart();

        self::assertEquals(200.0, $cart->getProducts()[1]['total']);
        self::assertEquals(50.0, $cart->getProducts()[2]['total']);
        self::assertEquals(250.0, $cart->getSubTotal());
    }

    #[TestDox('TC-F3-CT-02 (REQ-06): quantity 6 of a product with stock 5 flags the line and the cart as out of stock')]
    public function testQuantityAboveStockIsFlagged(): void
    {
        $this->inCart(1000, 6);

        $cart = $this->cart();

        self::assertFalse($cart->getProducts()[1]['stock_status']);
        self::assertFalse($cart->hasStock());
    }

    #[TestDox('TC-F3-CT-03 (REQ-06): quantity equal to the stock (5 of 5) is in stock')]
    public function testQuantityEqualToStockIsInStock(): void
    {
        $this->inCart(1000, 5);

        self::assertTrue($this->cart()->hasStock());
    }

    #[TestDox('TC-F2-CT-01 (REQ-03): quantity 2 of a minimum-3 product is added but fails the minimum')]
    public function testBelowMinimumQuantityIsFlagged(): void
    {
        $this->inCart(1001, 2);

        $cart = $this->cart();

        self::assertCount(1, $cart->getProducts(), 'REQ-03: the product IS added below the minimum');
        self::assertFalse($cart->getProducts()[1]['minimum_status']);
        self::assertFalse($cart->hasMinimum());
    }

    #[TestDox('TC-F2-CT-02 (REQ-03): quantity 3 of a minimum-3 product meets the minimum')]
    public function testMinimumQuantityIsMet(): void
    {
        $this->inCart(1001, 3);

        self::assertTrue($this->cart()->hasMinimum());
    }

    #[TestDox('TC-F3-CT-04 (REQ-06): two cart lines of the same product (different option keys) count together against its stock')]
    public function testSameProductLinesShareTheStock(): void
    {
        // 3 + 3 = 6 of STOCK5: each line alone is within stock, together they are not.
        // The option keys only make the two lines distinct; Cart::getProducts() sums the
        // quantity per product_id, so option rows are not needed.
        $this->inCart(1000, 3, [1 => 'a']);
        $this->inCart(1000, 3, [1 => 'b']);
        $this->f->db->onTable('product_option', []);   // the options do not exist: no price change

        $cart = $this->cart();

        self::assertFalse($cart->getProducts()[1]['stock_status']);
        self::assertFalse($cart->getProducts()[2]['stock_status']);
    }

    #[TestDox('TC-F3-CT-05 (REQ-05): a select option priced "+5.00" adds 5.00 to the unit price and the line total')]
    public function testSelectOptionAddsToThePrice(): void
    {
        $this->inCart(1002, 2, [1000 => 1000]);   // product_option 1000, value 1000 (Red); this test prices it at +5.00
        $this->f->db->onTable('product_option', [[
            'product_option_id' => 1000, 'option_id' => 5, 'name' => 'Select', 'type' => 'select',
        ]]);
        $this->f->db->onTable('product_option_value', [[
            'option_value_id' => 39, 'name' => 'Red', 'quantity' => 100, 'subtract' => 1,
            'price' => '5.0000', 'price_prefix' => '+', 'points' => 0, 'points_prefix' => '+',
            'weight' => '0.00000000', 'weight_prefix' => '+',
        ]]);

        $line = $this->cart()->getProducts()[1];

        self::assertEquals(30.0, $line['price']);   // 25.00 + 5.00
        self::assertEquals(60.0, $line['total']);   // x 2
        self::assertSame('Red', $line['option'][0]['value']);
    }

    #[TestDox('TC-F3-CT-06 (REQ-05): a product that is no longer available is removed from the cart and its totals')]
    public function testUnavailableProductIsDropped(): void
    {
        $this->inCart(1003, 1);
        $this->inCart(9999, 1);   // not returned by the product query (disabled or deleted)

        $cart = $this->cart();

        self::assertCount(1, $cart->getProducts());
        self::assertEquals(100.0, $cart->getSubTotal());
        self::assertCount(1, $this->f->db->queriesMatching("/^DELETE FROM `oc_cart` WHERE `cart_id` = '2'/"),
            'the stale cart row is deleted');
    }
}
