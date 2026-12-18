<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\Language. Kind: fake.
 * Holds strings in memory. get() returns the key itself when no string is set, so a
 * test can still see which text the code asked for.
 */
final class FakeLanguage
{
    /** @var array<string, string> */
    private array $data = [];

    public function get(string $key): string
    {
        return $this->data[$key] ?? $key;
    }

    public function set(string $key, string $value): void
    {
        $this->data[$key] = $value;
    }

    /** @return array<string, string> */
    public function all(string $prefix = ''): array
    {
        if ($prefix === '') {
            return $this->data;
        }

        $found = [];

        foreach ($this->data as $key => $value) {
            if (str_starts_with($key, $prefix . '_')) {
                $found[substr($key, strlen($prefix) + 1)] = $value;
            }
        }

        return $found;
    }

    public function clear(): void
    {
        $this->data = [];
    }
}
