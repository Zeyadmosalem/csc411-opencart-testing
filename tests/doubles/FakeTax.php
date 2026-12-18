<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\Cart\Tax. Kind: fake.
 *
 * The real class loads rates from the database for an address; this one is given the
 * rates per tax class directly and uses the same arithmetic (P = percent, F = fixed).
 *
 *   $tax->addRate(9, rate: 20, name: 'VAT (20%)');                 // percent
 *   $tax->addRate(9, rate: 2, name: 'Eco Tax (-2.00)', type: 'F'); // fixed amount
 * (Tax class 9 "Taxable Goods" with these two rates is what the Docker seed uses.)
 */
final class FakeTax
{
    /** @var array<int, list<array{tax_rate_id: int, name: string, rate: float, type: string}>> */
    private array $taxRates = [];

    private int $nextRateId = 1;

    public function addRate(int $taxClassId, float $rate, string $name = 'Tax', string $type = 'P', ?int $taxRateId = null): self
    {
        if ($type !== 'P' && $type !== 'F') {
            throw new \InvalidArgumentException("FakeTax: type must be 'P' or 'F', got '$type'");
        }

        $this->taxRates[$taxClassId][] = [
            'tax_rate_id' => $taxRateId ?? $this->nextRateId++,
            'name'        => $name,
            'rate'        => $rate,
            'type'        => $type,
        ];

        return $this;
    }

    public function setShippingAddress(int $country_id, int $zone_id): void
    {
    }

    public function setPaymentAddress(int $country_id, int $zone_id): void
    {
    }

    public function setStoreAddress(int $country_id, int $zone_id): void
    {
    }

    public function calculate(float $value, int $tax_class_id, bool $calculate = true): float
    {
        if ($tax_class_id && $calculate) {
            return $value + $this->getTax($value, $tax_class_id);
        }

        return $value;
    }

    public function getTax(float $value, int $tax_class_id): float
    {
        $amount = 0.0;

        foreach ($this->getRates($value, $tax_class_id) as $rate) {
            $amount += $rate['amount'];
        }

        return $amount;
    }

    public function getRateName(int $tax_rate_id): string|false
    {
        foreach ($this->taxRates as $rates) {
            foreach ($rates as $rate) {
                if ($rate['tax_rate_id'] === $tax_rate_id) {
                    return $rate['name'];
                }
            }
        }

        return false;
    }

    /** @return array<int, array{tax_rate_id: int, name: string, rate: float, type: string, amount: float}> */
    public function getRates(float $value, int $tax_class_id): array
    {
        $data = [];

        foreach ($this->taxRates[$tax_class_id] ?? [] as $rate) {
            $amount = $data[$rate['tax_rate_id']]['amount'] ?? 0.0;
            $amount += $rate['type'] === 'F' ? $rate['rate'] : $value / 100 * $rate['rate'];

            $data[$rate['tax_rate_id']] = $rate + ['amount' => 0.0];
            $data[$rate['tax_rate_id']]['amount'] = $amount;
        }

        return $data;
    }

    public function clear(): void
    {
        $this->taxRates = [];
    }
}
