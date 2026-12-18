<?php
declare(strict_types=1);

namespace CSC411\Tests\Integration;

use Opencart\Catalog\Model\Checkout\Order;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\Attributes\Group;
use PHPUnit\Framework\Attributes\TestDox;

/**
 * Cart ↔ Checkout/Order ↔ Catalog stock ↔ Coupons: an order is built from the real cart
 * (the same data the checkout confirm step sends to addOrder) and moved through statuses
 * with the real order model, which updates product stock and coupon history.
 */
#[CoversClass(Order::class)]
final class CartOrderIntegrationTest extends IntegrationTestCase
{
    #[TestDox('TC-F5-IT-05 (REQ-12): an order placed from the cart with TEST10P becomes Pending, reduces stock 5 → 4 and records one coupon use')]
    public function testPlacingAnOrderReducesStockAndRecordsTheCoupon(): void
    {
        $orderId = $this->placeOrderWithCoupon();

        self::assertSame(4, $this->stock(self::PRODUCT_STOCK5), 'stock subtracted when the order enters Pending (a processing status)');
        self::assertSame(self::STATUS_PENDING, (int)$this->value("SELECT `order_status_id` FROM `oc_order` WHERE `order_id` = '$orderId'"));
        self::assertSame(1, (int)$this->value("SELECT COUNT(*) FROM `oc_order_history` WHERE `order_id` = '$orderId'"), 'one history row');
        self::assertSame(
            [['coupon_id' => '1000', 'customer_id' => '1000', 'amount' => '-5.0000']],
            $this->rows("SELECT `coupon_id`, `customer_id`, `amount` FROM `oc_coupon_history` WHERE `order_id` = '$orderId'"),
            'TEST10P use recorded with the discount amount'
        );
        self::assertSame(
            ['sub_total' => '50.0000', 'coupon' => '-5.0000', 'total' => '45.0000'],
            array_column($this->rows("SELECT `code`, `value` FROM `oc_order_total` WHERE `order_id` = '$orderId' ORDER BY `sort_order`"), 'value', 'code')
        );
    }

    #[TestDox('TC-F6-IT-06 (REQ-13): cancelling that order restocks the product (4 → 5) and removes the coupon use')]
    public function testCancellingTheOrderRestocksAndRemovesTheCouponUse(): void
    {
        $orderId = $this->placeOrderWithCoupon();

        $this->model('checkout/order')->addHistory($orderId, self::STATUS_CANCELED, 'Cancelled by the integration test');

        self::assertSame(5, $this->stock(self::PRODUCT_STOCK5), 'restocked when the order leaves the processing statuses');
        self::assertSame(0, (int)$this->value("SELECT COUNT(*) FROM `oc_coupon_history` WHERE `order_id` = '$orderId'"), 'coupon use removed');
        self::assertSame(
            [self::STATUS_PENDING, self::STATUS_CANCELED],
            array_map('intval', array_column($this->rows("SELECT `order_status_id` FROM `oc_order_history` WHERE `order_id` = '$orderId' ORDER BY `order_history_id`"), 'order_status_id')),
            'both changes are in the order history'
        );
    }

    /**
     * DEF-002 (REQ-13, RR-08): the state model allows Pending → Processing → Shipped → Complete
     * and → Canceled from Pending, Processing or Shipped; Complete and Canceled are final.
     * OpenCart accepts every change, and re-opening a cancelled order takes the stock again.
     */
    #[Group('known-defect')]
    #[TestDox('TC-F6-IT-08 (REQ-13, DEF-002): a forbidden status change (Canceled → Processing) is refused and leaves stock alone [expected to fail]')]
    public function testForbiddenTransitionIsRefused(): void
    {
        $orderId = $this->placeOrderWithCoupon();
        $orders = $this->model('checkout/order');
        $orders->addHistory($orderId, self::STATUS_CANCELED, 'Cancelled');
        self::assertSame(5, $this->stock(self::PRODUCT_STOCK5), 'restocked by the valid cancel');

        $orders->addHistory($orderId, self::STATUS_PROCESSING, 'Re-opened by mistake');   // not in the state model

        self::assertSame(self::STATUS_CANCELED, (int)$this->value("SELECT `order_status_id` FROM `oc_order` WHERE `order_id` = '$orderId'"),
            'DEF-002: a final state must not be left');
        self::assertSame(5, $this->stock(self::PRODUCT_STOCK5), 'DEF-002: stock must not be taken again');
    }

    /** Customer 1000 buys 1 × product 1000 (50.00) with TEST10P (10 %) and the order is confirmed as Pending. */
    private function placeOrderWithCoupon(): int
    {
        self::assertSame(5, $this->stock(self::PRODUCT_STOCK5), 'seed stock');

        $this->loginAs(self::CUSTOMER_MAIN);
        $this->cart()->add(self::PRODUCT_STOCK5, 1);
        $this->startShopping();

        $coupon = $this->model('marketing/coupon')->getCoupon('TEST10P');
        self::assertNotSame([], $coupon, 'TEST10P is valid for this cart');

        $subTotal = $this->cart()->getSubTotal();
        $discount = round($subTotal * (float)$coupon['discount'] / 100, 2);

        $products = [];
        foreach ($this->cart()->getProducts() as $line) {
            $products[] = [
                'product_id' => $line['product_id'], 'master_id' => $line['master_id'], 'name' => $line['name'],
                'model' => $line['model'], 'option' => [], 'subscription' => [], 'quantity' => $line['quantity'],
                'price' => $line['price'], 'total' => $line['total'], 'tax' => 0, 'reward' => 0,
            ];
        }

        $customer = $this->customer();
        $address = $this->rows("SELECT * FROM `oc_address` WHERE `customer_id` = '" . self::CUSTOMER_MAIN . "'")[0];
        $addressFields = static fn (string $prefix): array => [
            $prefix . '_address_id' => $address['address_id'], $prefix . '_firstname' => $address['firstname'],
            $prefix . '_lastname' => $address['lastname'], $prefix . '_company' => '', $prefix . '_address_1' => $address['address_1'],
            $prefix . '_address_2' => '', $prefix . '_city' => $address['city'], $prefix . '_postcode' => $address['postcode'],
            $prefix . '_country' => 'Egypt', $prefix . '_country_id' => $address['country_id'], $prefix . '_zone' => 'Al Qahirah',
            $prefix . '_zone_id' => $address['zone_id'], $prefix . '_address_format' => '', $prefix . '_custom_field' => [],
        ];

        $order = [
            'subscription_id' => 0, 'invoice_prefix' => (string)$this->config->get('config_invoice_prefix'),
            'store_id' => 0, 'store_name' => (string)$this->config->get('config_name'), 'store_url' => 'http://localhost:8080/',
            'customer_id' => $customer->getId(), 'customer_group_id' => $customer->getGroupId(),
            'firstname' => $customer->getFirstName(), 'lastname' => $customer->getLastName(),
            'email' => $customer->getEmail(), 'telephone' => $customer->getTelephone(), 'custom_field' => [],
            'payment_method' => ['name' => 'Cash On Delivery', 'code' => 'cod.cod'],
            'shipping_method' => ['name' => 'Flat Shipping Rate', 'code' => 'flat.flat', 'cost' => 0.0],
            'products' => $products,
            'totals' => [
                ['extension' => 'opencart', 'code' => 'sub_total', 'title' => 'Sub-Total', 'value' => $subTotal, 'sort_order' => 1],
                ['extension' => 'opencart', 'code' => 'coupon', 'title' => 'Coupon (TEST10P)', 'value' => -$discount, 'sort_order' => 4],
                ['extension' => 'opencart', 'code' => 'total', 'title' => 'Total', 'value' => $subTotal - $discount, 'sort_order' => 9],
            ],
            'comment' => '', 'total' => $subTotal - $discount, 'affiliate_id' => 0, 'commission' => 0, 'marketing_id' => 0,
            'tracking' => '', 'language_id' => 1, 'language_code' => 'en-gb', 'currency_id' => 2, 'currency_code' => 'USD',
            'currency_value' => 1.0, 'ip' => '127.0.0.1', 'forwarded_ip' => '', 'user_agent' => 'PHPUnit', 'accept_language' => 'en',
        ] + $addressFields('payment') + $addressFields('shipping');

        $orders = $this->model('checkout/order');
        $orderId = $orders->addOrder($order);
        $orders->addHistory($orderId, self::STATUS_PENDING);  // what checkout/confirm does when the order is confirmed

        return $orderId;
    }

    private function stock(int $productId): int
    {
        return (int)$this->value("SELECT `quantity` FROM `oc_product` WHERE `product_id` = '$productId'");
    }
}
