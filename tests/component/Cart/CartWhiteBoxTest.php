<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Cart;

use CSC411\Tests\Doubles\CatalogFixture;
use CSC411\Tests\Doubles\Rows;
use Opencart\System\Library\Cart\Cart;
use PHPUnit\Framework\Attributes\CoversMethod;
use PHPUnit\Framework\Attributes\Group;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\Attributes\TestDox;
use PHPUnit\Framework\TestCase;

/**
 * White-box gap tests for Cart::getProducts() (system/library/cart/cart.php, lines 75-308).
 *
 * The black-box component tests (CartProductsTest) left these parts of the function unrun
 * (coverage/initial): variants with a master product (lines 99-111), radio and checkbox
 * options and the "-" prefixes (124-178), text-type and unknown options (184-198), an empty
 * option field (93), subscriptions
 * (219-225), product discounts (233-241), reward points, downloads and option points
 * (261, 272, 287) and the cart-row override (293, 299). Each test below is written from the
 * code to reach one of those gaps, and checks the value the code must produce there.
 */
#[Group('white-box')]
#[CoversMethod(Cart::class, 'getProducts')]
final class CartWhiteBoxTest extends TestCase
{
    private CatalogFixture $f;

    /** @var list<array<string, mixed>> */
    private array $cartRows = [];

    /** @var array<int, array<string, mixed>> product rows by product_id */
    private array $products = [];

    /** @var array<int, array<string, mixed>> option rows by product_option_id */
    private array $options = [];

    /** @var array<int, array<string, mixed>> option value rows by product_option_value_id */
    private array $values = [];

    protected function setUp(): void
    {
        $this->f = CatalogFixture::create();
        $this->products[1002] = Rows::product(1002, ['model' => 'OPTION', 'price' => '25.0000', 'weight' => '2.00000000']);
    }

    private function inCart(int $productId, int $quantity, array $option = [], array $overrides = []): void
    {
        $this->cartRows[] = Rows::cart($productId, $quantity, $option, count($this->cartRows) + 1, $overrides);
    }

    private function option(int $id, string $type): void
    {
        $this->options[$id] = ['product_option_id' => $id, 'option_id' => 5, 'name' => ucfirst($type) . ' option', 'type' => $type];
    }

    /** @param array<string, mixed> $row */
    private function value(int $id, array $row): void
    {
        $this->values[$id] = $row + [
            'option_value_id' => $id, 'name' => 'Value ' . $id, 'quantity' => 100, 'subtract' => 0,
            'price' => '0.0000', 'price_prefix' => '+', 'points' => 0, 'points_prefix' => '+',
            'weight' => '0.00000000', 'weight_prefix' => '+',
        ];
    }

    private function cart(): Cart
    {
        $db = $this->f->db;
        $db->onTable('cart', $this->cartRows);
        $db->onRegex("/FROM `oc_product_to_store`.*`p2s`.`product_id` = '(\\d+)'/s",
            fn (string $sql, array $m) => isset($this->products[(int)$m[1]]) ? [$this->products[(int)$m[1]]] : []);
        $db->onRegex("/FROM `oc_product_option` `po`.*`po`.`product_option_id` = '(\\d+)'/s",
            fn (string $sql, array $m) => isset($this->options[(int)$m[1]]) ? [$this->options[(int)$m[1]]] : []);
        $db->onRegex("/FROM `oc_product_option_value` `pov`.*product_option_value_id`? = '(\\d+)'/s",
            fn (string $sql, array $m) => isset($this->values[(int)$m[1]]) ? [$this->values[(int)$m[1]]] : []);

        return $this->f->useRealCart();
    }

    private function line(): array
    {
        $lines = $this->cart()->getProducts();
        self::assertCount(1, $lines);

        return reset($lines);
    }

    #[TestDox('TC-F3-WB-01 (lines 97-111): a variant takes its fixed option from the variant data and its options from the master product')]
    public function testVariantUsesMasterProductOptions(): void
    {
        // Product 2000 is a variant of 1002 ("Blue" fixed): variant + override set option 1000 = value 1001.
        $this->products[2000] = Rows::product(2000, [
            'master_id' => 1002, 'price' => '25.0000',
            'variant' => json_encode(['1000' => '1001']), 'override' => json_encode(['1000' => true]),
        ]);
        $this->option(1000, 'select');
        $this->value(1001, ['name' => 'Blue']);
        $this->inCart(2000, 1);                       // no option chosen in the cart row

        $line = $this->line();

        self::assertSame('Blue', $line['option'][0]['value'], 'option comes from the variant data');
        self::assertCount(1, $this->f->db->queriesMatching("/`po`.`product_option_id` = '1000' AND `po`.`product_id` = '1002'/"),
            'options are read from the master product 1002, not the variant 2000');
    }

    #[TestDox('TC-F3-WB-02 (lines 117-147): a radio option with "-" price, points and weight prefixes, and too little option stock')]
    public function testRadioOptionMinusPrefixesAndOptionStock(): void
    {
        $this->products[1002]['points'] = 10;
        $this->option(1000, 'radio');
        $this->value(1001, ['name' => 'Small', 'price' => '4.0000', 'price_prefix' => '-', 'points' => 3, 'points_prefix' => '-',
            'weight' => '0.50000000', 'weight_prefix' => '-', 'subtract' => 1, 'quantity' => 1]);
        $this->inCart(1002, 2, [1000 => 1001]);

        $line = $this->line();

        self::assertEquals(21.0, $line['price'], '25.00 - 4.00');
        self::assertEquals(42.0, $line['total']);
        self::assertEquals(14, $line['points'], '(10 - 3) points x 2');
        self::assertEquals(3.0, $line['weight'], '(2.0 - 0.5) kg x 2');
        self::assertFalse($line['stock_status'], 'only 1 of this option value left for a quantity of 2');
    }

    #[TestDox('TC-F3-WB-03 (lines 150-178): a checkbox option adds every ticked value, with "+" and "-" prefixes, and an out-of-stock value')]
    public function testCheckboxOptionWithSeveralValues(): void
    {
        $this->option(1000, 'checkbox');
        $this->value(1001, ['name' => 'Gift wrap', 'price' => '3.0000', 'price_prefix' => '+', 'points' => 2, 'points_prefix' => '+',
            'weight' => '0.20000000', 'weight_prefix' => '+']);
        $this->value(1002, ['name' => 'No box', 'price' => '1.0000', 'price_prefix' => '-', 'points' => 1, 'points_prefix' => '-',
            'weight' => '0.10000000', 'weight_prefix' => '-', 'subtract' => 1, 'quantity' => 0]);
        $this->inCart(1002, 1, [1000 => [1001, 1002]]);

        $line = $this->line();

        self::assertEquals(27.0, $line['price'], '25.00 + 3.00 - 1.00');
        self::assertSame(['Gift wrap', 'No box'], array_column($line['option'], 'value'));
        self::assertEquals(2.1, round($line['weight'], 2), '2.0 + 0.2 - 0.1');
        self::assertFalse($line['stock_status'], 'a ticked value with quantity 0 and subtract on is out of stock');
    }

    /** @return array<string, array{string}> */
    public static function typedOptions(): array
    {
        return ['text' => ['text'], 'textarea' => ['textarea'], 'file' => ['file'], 'date' => ['date'],
                'datetime' => ['datetime'], 'time' => ['time']];
    }

    #[TestDox('TC-F3-WB-04 (lines 183-198): a $_dataName option keeps the typed value and does not change price or stock')]
    #[DataProvider('typedOptions')]
    public function testTypedOptionKeepsTheValue(string $type): void
    {
        $this->option(1000, $type);
        $this->inCart(1002, 1, [1000 => 'Happy birthday']);

        $line = $this->line();

        self::assertSame('Happy birthday', $line['option'][0]['value']);
        self::assertSame(0, $line['option'][0]['product_option_value_id']);
        self::assertEquals(25.0, $line['price']);
        self::assertTrue($line['stock_status']);
    }

    #[TestDox('TC-F3-WB-09 (line 184, all conditions false): an option of an unknown type is ignored')]
    public function testUnknownOptionTypeIsIgnored(): void
    {
        $this->option(1000, 'colour-picker');
        $this->inCart(1002, 1, [1000 => '#ff0000']);

        $line = $this->line();

        self::assertSame([], $line['option']);
        self::assertEquals(25.0, $line['price']);
    }

    #[TestDox('TC-F3-WB-10 (line 173, second condition): a ticked checkbox value with 1 left is out of stock for a quantity of 2')]
    public function testCheckboxValueWithTooLittleStock(): void
    {
        $this->option(1000, 'checkbox');
        $this->value(1001, ['name' => 'Gift wrap', 'subtract' => 1, 'quantity' => 1]);
        $this->inCart(1002, 2, [1000 => [1001]]);

        self::assertFalse($this->line()['stock_status']);
    }

    #[TestDox('TC-F3-WB-11 (line 93, empty option field): a cart row stored without an option value still loads the product')]
    public function testEmptyOptionFieldIsAllowed(): void
    {
        $this->inCart(1002, 1, [], ['option' => '']);

        $line = $this->line();

        self::assertSame([], $line['option']);
        self::assertEquals(25.0, $line['total']);
    }

    /** @return array<string, array{int, float}> */
    public static function subscriptions(): array
    {
        return ['trial running: trial price' => [1, 5.0], 'no trial: plan price' => [0, 9.0]];
    }

    #[TestDox('TC-F3-WB-05 (lines 216-226): a subscription product is priced by its plan ($_dataName)')]
    #[DataProvider('subscriptions')]
    public function testSubscriptionPrice(int $trialStatus, float $expected): void
    {
        $this->f->db->onTable('product_subscription', [[
            'product_id' => 1002, 'subscription_plan_id' => 3, 'customer_group_id' => 1, 'price' => '9.0000',
            'trial_price' => '5.0000', 'trial_status' => $trialStatus, 'duration' => 12, 'name' => 'Monthly',
        ]]);
        $this->inCart(1002, 1, [], ['subscription_plan_id' => 3]);

        $line = $this->line();

        self::assertEquals($expected, $line['price']);
        self::assertSame(12, $line['subscription']['remaining'], 'remaining starts at the plan duration');
    }

    /** @return array<string, array{string, string, float}> */
    public static function discounts(): array
    {
        return [
            'F: fixed price'         => ['F', '20.0000', 20.0],
            'P: percentage off'      => ['P', '10.0000', 22.5],
            'S: amount subtracted'   => ['S', '4.0000', 21.0],
        ];
    }

    #[TestDox('TC-F3-WB-06 (lines 229-243): a quantity discount changes the price ($_dataName)')]
    #[DataProvider('discounts')]
    public function testProductDiscount(string $type, string $value, float $expected): void
    {
        $this->f->db->onTable('product_discount', [['product_id' => 1002, 'type' => $type, 'price' => $value, 'quantity' => 1]]);
        $this->inCart(1002, 2);

        self::assertEquals($expected, $this->line()['price']);
    }

    #[TestDox('TC-F3-WB-07 (lines 256-287): reward points, product points and downloads are attached to the line')]
    public function testRewardPointsAndDownloads(): void
    {
        $this->products[1002]['points'] = 10;
        $this->f->db->onTable('product_reward', [['points' => 5]]);
        $this->f->db->onTable('product_to_download', [['download_id' => 7, 'filename' => 'manual.pdf', 'name' => 'Manual']]);
        $this->inCart(1002, 3);

        $line = $this->line();

        self::assertEquals(15, $line['reward'], '5 reward points x 3');
        self::assertEquals(30, $line['points'], '10 points x 3');
        self::assertSame('manual.pdf', $line['download'][0]['filename']);
    }

    #[TestDox('TC-F3-WB-08 (lines 291-300): an override stored on the cart row replaces the computed values')]
    public function testCartRowOverride(): void
    {
        $this->inCart(1002, 1, [], ['override' => json_encode(['price' => 1.5, 'name' => 'Staff price'])]);

        $line = $this->line();

        self::assertEquals(1.5, $line['price']);
        self::assertSame('Staff price', $line['name']);
    }
}
