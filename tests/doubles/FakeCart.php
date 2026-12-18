<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\Cart\Cart. Kind: fake + spy.
 *
 * Use it when the cart is a COLLABORATOR (e.g. testing Coupon::getCoupon()). When the
 * cart itself is under test (Cart::getProducts()), use the real Cart with FakeDb instead.
 *
 * Product lines have the same keys the real getProducts() returns, so code under test
 * can read any of them. Totals use the same arithmetic as the real class.
 *
 *   $cart = (new FakeCart())
 *       ->withProduct(1003, price: 100.0, quantity: 1, extra: ['tax_class_id' => 9])
 *       ->withProduct(1000, price: 50.0, quantity: 2);
 *   $cart->getSubTotal(); // 200.0
 */
final class FakeCart
{
    /** @var array<int, array<string, mixed>> keyed by cart_id */
    private array $lines = [];

    private int $nextCartId = 1;

    /** @var list<array{method: string, args: array<int, mixed>}> */
    private array $calls = [];

    public function __construct(private ?FakeTax $tax = null, private bool $pricesIncludeTax = true)
    {
    }

    /**
     * @param array<string, mixed> $extra any other product keys (option, tax_class_id, shipping, ...)
     */
    public function withProduct(int $productId, float $price, int $quantity = 1, array $extra = []): self
    {
        $cartId = (int)($extra['cart_id'] ?? $this->nextCartId);
        $this->nextCartId = max($this->nextCartId, $cartId) + 1;

        $this->lines[$cartId] = self::line($cartId, $productId, $price, $quantity, $extra);

        return $this;
    }

    /**
     * Build a product line with every key the real Cart::getProducts() returns.
     *
     * @param array<string, mixed> $extra
     * @return array<string, mixed>
     */
    public static function line(int $cartId, int $productId, float $price, int $quantity = 1, array $extra = []): array
    {
        $line = $extra + [
            'cart_id'         => $cartId,
            'product_id'      => $productId,
            'master_id'       => 0,
            'name'            => 'Product ' . $productId,
            'model'           => 'MODEL' . $productId,
            'image'           => '',
            'option'          => [],
            'subscription'    => [],
            'download'        => [],
            'quantity'        => $quantity,
            'minimum'         => 1,
            'minimum_status'  => true,
            'subtract'        => 1,
            'stock'           => true,
            'stock_status'    => true,
            'price'           => $price,
            'reward'          => 0,
            'points'          => 0,
            'tax_class_id'    => 0,
            'shipping'        => 1,
            'weight'          => 0.0,
            'weight_class_id' => 1,
            'length'          => 0.0,
            'width'           => 0.0,
            'height'          => 0.0,
            'length_class_id' => 1,
            'status'          => 1,
        ];
        $line['total'] = $extra['total'] ?? $line['price'] * $line['quantity'];

        return $line;
    }

    // ----- Same interface as the real Cart ------------------------------------------------

    /** @return array<int, array<string, mixed>> */
    public function getProducts(): array
    {
        $this->record(__FUNCTION__);

        return $this->lines;
    }

    /** @param array<int|string, mixed> $option @param array<string, mixed> $override */
    public function add(int $product_id, int $quantity = 1, array $option = [], int $subscription_plan_id = 0, array $override = []): void
    {
        $this->record(__FUNCTION__, func_get_args());

        foreach ($this->lines as $cartId => $line) {
            if ($line['product_id'] === $product_id && $line['option'] == $option) {
                $this->lines[$cartId]['quantity'] += $quantity;
                $this->lines[$cartId]['total'] = $line['price'] * $this->lines[$cartId]['quantity'];

                return;
            }
        }

        $price = (float)($override['price'] ?? 0.0);
        $this->withProduct($product_id, $price, $quantity, ['option' => $option] + $override);
    }

    public function update(int $cart_id, int $quantity): void
    {
        $this->record(__FUNCTION__, func_get_args());

        if (isset($this->lines[$cart_id])) {
            $this->lines[$cart_id]['quantity'] = $quantity;
            $this->lines[$cart_id]['total'] = $this->lines[$cart_id]['price'] * $quantity;
        }
    }

    public function has(int $cart_id): bool
    {
        return isset($this->lines[$cart_id]);
    }

    public function remove(int $cart_id): void
    {
        $this->record(__FUNCTION__, func_get_args());
        unset($this->lines[$cart_id]);
    }

    public function clear(): void
    {
        $this->record(__FUNCTION__);
        $this->lines = [];
    }

    /** @return list<array<string, mixed>> */
    public function getSubscriptions(): array
    {
        return array_values(array_filter($this->lines, fn (array $l) => (bool)$l['subscription']));
    }

    /** Sum of line weights for shippable lines (no unit conversion: all lines use one class). */
    public function getWeight(): float
    {
        $weight = 0.0;

        foreach ($this->lines as $line) {
            if ($line['shipping']) {
                $weight += (float)$line['weight'];
            }
        }

        return $weight;
    }

    public function getSubTotal(): float
    {
        $this->record(__FUNCTION__);
        $total = 0.0;

        foreach ($this->lines as $line) {
            $total += $line['total'];
        }

        return $total;
    }

    /** @return array<int, float> tax_rate_id => amount (needs a FakeTax, else empty) */
    public function getTaxes(): array
    {
        $taxes = [];

        if ($this->tax === null) {
            return $taxes;
        }

        foreach ($this->lines as $line) {
            if (!$line['tax_class_id']) {
                continue;
            }

            foreach ($this->tax->getRates((float)$line['price'], (int)$line['tax_class_id']) as $rate) {
                // Like the real Cart::getTaxes(): a percentage counts per item, a fixed amount once per line.
                $quantity = $rate['type'] === 'P' ? $line['quantity'] : 1;
                $taxes[$rate['tax_rate_id']] = ($taxes[$rate['tax_rate_id']] ?? 0.0) + $rate['amount'] * $quantity;
            }
        }

        return $taxes;
    }

    public function getTotal(): float
    {
        $total = 0.0;

        foreach ($this->lines as $line) {
            $price = $this->tax === null
                ? (float)$line['price']
                : $this->tax->calculate((float)$line['price'], (int)$line['tax_class_id'], $this->pricesIncludeTax);
            $total += $price * $line['quantity'];
        }

        return $total;
    }

    public function countProducts(): int
    {
        $count = 0;

        foreach ($this->lines as $line) {
            $count += (int)$line['quantity'];
        }

        return $count;
    }

    public function hasProducts(): bool
    {
        return $this->lines !== [];
    }

    public function hasSubscription(): bool
    {
        return $this->getSubscriptions() !== [];
    }

    public function hasStock(): bool
    {
        foreach ($this->lines as $line) {
            if (!$line['stock_status']) {
                return false;
            }
        }

        return true;
    }

    public function hasMinimum(): bool
    {
        foreach ($this->lines as $line) {
            if (!$line['minimum_status']) {
                return false;
            }
        }

        return true;
    }

    public function hasShipping(): bool
    {
        foreach ($this->lines as $line) {
            if ($line['shipping']) {
                return true;
            }
        }

        return false;
    }

    public function hasDownload(): bool
    {
        foreach ($this->lines as $line) {
            if ($line['download']) {
                return true;
            }
        }

        return false;
    }

    // ----- Spy -------------------------------------------------------------------------

    /** @return list<array{method: string, args: array<int, mixed>}> */
    public function calls(): array
    {
        return $this->calls;
    }

    public function callCount(string $method): int
    {
        return count(array_filter($this->calls, fn (array $c) => $c['method'] === $method));
    }

    /** @param array<int, mixed> $args */
    private function record(string $method, array $args = []): void
    {
        $this->calls[] = ['method' => $method, 'args' => $args];
    }
}
