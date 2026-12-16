<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\Cart\Weight. Kind: stub.
 * The real Cart needs one in the registry. Every weight class counts as the same unit,
 * so convert() returns the value unchanged unless a factor is given for a class pair.
 */
final class FakeWeight
{
    /** @var array<string, float> "from>to" => factor */
    private array $factors = [];

    public function setFactor(int $from, int $to, float $factor): self
    {
        $this->factors[$from . '>' . $to] = $factor;

        return $this;
    }

    public function convert(float $value, int $from, int $to): float
    {
        return $value * ($this->factors[$from . '>' . $to] ?? 1.0);
    }

    public function format(float $value, int $weight_class_id, string $decimal_point = '.', string $thousand_point = ','): string
    {
        return number_format($value, 2, $decimal_point, $thousand_point);
    }

    public function getUnit(int $weight_class_id): string
    {
        return 'kg';
    }
}
