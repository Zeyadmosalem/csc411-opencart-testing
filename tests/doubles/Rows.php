<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Database rows with every column the OpenCart code reads, for feeding FakeDb.
 * Defaults are a plain, valid record; pass only the columns a test is about.
 * Names and ids follow the Docker seed (docker/db/initdb/02-seed.sql) where one exists.
 *
 *   $f->db->onTable('coupon', [Rows::coupon(['code' => 'TESTMIN100', 'total' => 100])]);
 *   $f->db->onTable('cart', [Rows::cart(1003, quantity: 2)]);
 *   $f->db->onTable('product_to_store', [Rows::product(1003, ['price' => 100])]);
 */
final class Rows
{
    /**
     * oc_coupon. Default: TEST10P, 10% off, no minimum, valid from yesterday to +30 days.
     *
     * @param array<string, mixed> $overrides
     * @return array<string, mixed>
     */
    public static function coupon(array $overrides = []): array
    {
        return $overrides + [
            'coupon_id'     => 1000,
            'name'          => 'Test 10 percent',
            'code'          => 'TEST10P',
            'type'          => 'P',
            'discount'      => '10.0000',
            'logged'        => 0,
            'shipping'      => 0,
            'total'         => '0.0000',
            'date_start'    => self::day(-1),
            'date_end'      => self::day(30),
            'uses_total'    => 0,
            'uses_customer' => 0,
            'status'        => 1,
            'date_added'    => self::day(-1) . ' 00:00:00',
        ];
    }

    /**
     * oc_cart. $option is the product_option_id => value map, stored as JSON as OpenCart does.
     *
     * @param array<int|string, mixed> $option
     * @param array<string, mixed>     $overrides
     * @return array<string, mixed>
     */
    public static function cart(int $productId, int $quantity = 1, array $option = [], int $cartId = 1, array $overrides = []): array
    {
        return $overrides + [
            'cart_id'              => $cartId,
            'customer_id'          => 0,
            'session_id'           => 'csc411-test-session',
            'store_id'             => 0,
            'product_id'           => $productId,
            'subscription_plan_id' => 0,
            'option'               => json_encode($option),
            'quantity'             => $quantity,
            'override'             => '',
            'price'                => '0.0000',
            'date_added'           => self::day(0) . ' 00:00:00',
        ];
    }

    /**
     * The row Cart::getProducts() reads: oc_product_to_store JOIN oc_product JOIN
     * oc_product_description. Default: enabled, in stock (100), minimum 1, price 100.
     *
     * @param array<string, mixed> $overrides
     * @return array<string, mixed>
     */
    public static function product(int $productId, array $overrides = []): array
    {
        return $overrides + [
            'product_id'      => $productId,
            'store_id'        => 0,
            'master_id'       => 0,
            'model'           => 'MODEL' . $productId,
            'location'        => '',
            'variant'         => '',
            'override'        => '',
            'quantity'        => 100,
            'stock_status_id' => 7,
            'image'           => '',
            'manufacturer_id' => 0,
            'shipping'        => 1,
            'price'           => '100.0000',
            'points'          => 0,
            'tax_class_id'    => 0,
            'date_available'  => self::day(-30),
            'weight'          => '0.00000000',
            'weight_class_id' => 1,
            'length'          => '0.00000000',
            'width'           => '0.00000000',
            'height'          => '0.00000000',
            'length_class_id' => 1,
            'subtract'        => 1,
            'minimum'         => 1,
            'rating'          => 0,
            'sort_order'      => 0,
            'status'          => 1,
            'date_added'      => self::day(-30) . ' 00:00:00',
            'date_modified'   => self::day(-30) . ' 00:00:00',
            'language_id'     => 1,
            'name'            => 'Product ' . $productId,
            'description'     => '',
            'tag'             => '',
            'meta_title'      => 'Product ' . $productId,
            'meta_description' => '',
            'meta_keyword'    => '',
        ];
    }

    /** Date $offset days from today, Y-m-d, in UTC (the Docker stack's time zone). */
    public static function day(int $offset): string
    {
        return gmdate('Y-m-d', strtotime(sprintf('%+d days', $offset)));
    }
}
