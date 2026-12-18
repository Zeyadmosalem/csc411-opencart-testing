<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles\Selftest;

use CSC411\Tests\Doubles\FakeCart;
use CSC411\Tests\Doubles\FakeTax;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\TestCase;

#[CoversClass(FakeCart::class)]
#[CoversClass(FakeTax::class)]
final class FakeCartTest extends TestCase
{
    public function testTotalsUseTheSameArithmeticAsTheRealCart(): void
    {
        // Same numbers seen in the Docker store: product 1003 (100.00, tax class 9),
        // VAT 20% + Eco Tax 2.00 fixed -> 122.00 including tax.
        $tax = (new FakeTax())
            ->addRate(9, 20, 'VAT (20%)', 'P', 86)
            ->addRate(9, 2, 'Eco Tax (-2.00)', 'F', 87);
        $cart = (new FakeCart($tax))
            ->withProduct(1003, 100.0, 1, ['tax_class_id' => 9])
            ->withProduct(1000, 50.0, 2);

        self::assertSame(200.0, $cart->getSubTotal());
        self::assertSame([86 => 20.0, 87 => 2.0], $cart->getTaxes());
        self::assertSame(222.0, $cart->getTotal());
        self::assertSame(3, $cart->countProducts());

        // Quantity 3 of the taxed product: the real getTaxes() multiplies the percentage rate
        // by the quantity but counts the fixed rate once per line ({86: 60, 87: 2}).
        $three = (new FakeCart($tax))->withProduct(1003, 100.0, 3, ['tax_class_id' => 9]);
        self::assertSame([86 => 60.0, 87 => 2.0], $three->getTaxes());
    }

    public function testLinesHaveEveryKeyTheRealGetProductsReturns(): void
    {
        $line = (new FakeCart())->withProduct(1, 10.0)->getProducts()[1];

        foreach (['cart_id', 'product_id', 'option', 'subscription', 'download', 'quantity', 'minimum_status',
                     'stock', 'stock_status', 'price', 'total', 'reward', 'points', 'weight', 'tax_class_id', 'shipping'] as $key) {
            self::assertArrayHasKey($key, $line);
        }
    }

    public function testStockMinimumShippingAndDownloadFlags(): void
    {
        $cart = (new FakeCart())->withProduct(1, 10.0, 1, ['stock_status' => false, 'minimum_status' => false, 'shipping' => 0]);

        self::assertFalse($cart->hasStock());
        self::assertFalse($cart->hasMinimum());
        self::assertFalse($cart->hasShipping());
        self::assertFalse($cart->hasDownload());
        self::assertTrue($cart->hasProducts());
    }

    public function testAddUpdateRemoveClear(): void
    {
        $cart = new FakeCart();
        $cart->add(5, 2, [], 0, ['price' => 10.0]);
        $cart->add(5, 1);

        self::assertSame(3, $cart->getProducts()[1]['quantity']);
        self::assertSame(30.0, $cart->getSubTotal());

        $cart->update(1, 5);
        self::assertSame(50.0, $cart->getSubTotal());

        $cart->remove(1);
        self::assertFalse($cart->has(1));

        $cart->withProduct(6, 1.0);
        $cart->clear();
        self::assertFalse($cart->hasProducts());
        self::assertSame(1, $cart->callCount('clear'));
    }
}
