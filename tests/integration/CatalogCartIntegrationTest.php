<?php
declare(strict_types=1);

namespace CSC411\Tests\Integration;

use Opencart\System\Library\Cart\Cart;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\Attributes\TestDox;

/**
 * Catalog ↔ Cart: the real Cart reads product data (name, price, stock, minimum, status)
 * from the catalogue tables of the seeded database.
 */
#[CoversClass(Cart::class)]
final class CatalogCartIntegrationTest extends IntegrationTestCase
{
    #[TestDox('TC-F2-IT-01 (REQ-05): a product added to the cart is stored in oc_cart and shown with its catalogue name, model and price')]
    public function testCartShowsCatalogueData(): void
    {
        $this->cart()->add(self::PRODUCT_PLAIN, 2);

        $stored = $this->rows("SELECT `product_id`, `quantity` FROM `oc_cart` WHERE `session_id` = '" . $this->session->getId() . "'");
        self::assertSame([['product_id' => '1003', 'quantity' => '2']], $stored, 'the cart line is written to the database');

        $this->startShopping();                              // next request: a new Cart reads it back
        $lines = array_values($this->cart()->getProducts());

        self::assertCount(1, $lines);
        self::assertSame('CSC411 Plain Taxable Item', $lines[0]['name']);
        self::assertSame('CSC411-PLAIN', $lines[0]['model']);
        self::assertEqualsWithDelta(100.00, $lines[0]['price'], 0.001);
        self::assertEqualsWithDelta(200.00, $lines[0]['total'], 0.001);
        self::assertEqualsWithDelta(200.00, $this->cart()->getSubTotal(), 0.001);
    }

    #[TestDox('TC-F3-IT-02 (REQ-03, REQ-06): catalogue stock and minimum quantity decide the cart flags; a disabled product never reaches the cart')]
    public function testStockMinimumAndStatusComeFromTheCatalogue(): void
    {
        $this->cart()->add(self::PRODUCT_STOCK5, 6);         // stock 5
        $this->cart()->add(self::PRODUCT_MIN3, 2);           // minimum 3
        $this->cart()->add(self::PRODUCT_DISABLED, 1);       // status 0
        $this->startShopping();

        $byProduct = [];
        foreach ($this->cart()->getProducts() as $line) {
            $byProduct[$line['product_id']] = $line;
        }

        self::assertArrayNotHasKey(self::PRODUCT_DISABLED, $byProduct, 'a disabled product is dropped from the cart');
        self::assertFalse($byProduct[self::PRODUCT_STOCK5]['stock_status'], '6 > stock 5 is out of stock');
        self::assertFalse($byProduct[self::PRODUCT_MIN3]['minimum_status'], '2 < minimum 3');
        self::assertFalse($this->cart()->hasStock(), 'checkout must be blocked (REQ-06)');
        self::assertFalse($this->cart()->hasMinimum(), 'checkout must be blocked (REQ-03)');

        // Bringing both lines inside the limits clears both flags.
        foreach ($this->cart()->getProducts() as $line) {
            $this->cart()->update((int)$line['cart_id'], $line['product_id'] == self::PRODUCT_STOCK5 ? 5 : 3);
        }
        $this->startShopping();
        self::assertTrue($this->cart()->hasStock(), '5 of 5 is in stock');
        self::assertTrue($this->cart()->hasMinimum(), '3 meets the minimum');
    }
}
