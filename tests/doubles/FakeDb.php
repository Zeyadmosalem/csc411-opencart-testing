<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\DB (risk R-11: tests must not need MySQL).
 *
 * Kind: fake + spy. It answers queries from canned rows and records every SQL string.
 *
 * Results have the same shape as OpenCart's mysqli adaptor: a SELECT (or SHOW) returns
 * an object with `row`, `rows` and `num_rows`; any other statement returns true.
 * One difference: rows are returned exactly as the test gave them. The real adaptor returns
 * every column as a string ('1003', '100.0000'), so a test that compares types must give
 * string values (or the integration tests, which use the real database, must check it).
 *
 * Rules: register rows for a table, a substring or a regular expression. When several
 * rules match, the one registered LAST wins, so a test can override a default set up
 * in setUp(). A SELECT that no rule matches returns an empty result, like an empty table,
 * except `SELECT COUNT(*) AS x` without GROUP BY, which returns one row [x => 0] as MySQL does.
 *
 *   $db->onTable('coupon', [['coupon_id' => 1, 'code' => 'TEST10P', ...]]);
 *   $db->onRegex('/COUNT\(\*\).*coupon_history/', [['total' => 2]]);
 *   $db->on("`code` = 'NOPE'", []);
 *   $db->onRegex('/coupon_product/', fn (string $sql, array $m) => [...]);  // computed rows
 */
final class FakeDb
{
    /** @var list<array{type: string, pattern: string, rows: array<int, array<string, mixed>>|\Closure}> */
    private array $rules = [];

    /** @var list<string> */
    private array $log = [];

    private int $lastId = 0;
    private int $affected = 0;
    private bool $connected = true;

    // ----- Set-up --------------------------------------------------------------------

    /**
     * Rows for any query whose FROM table is the given table (name without prefix).
     * Matches the exact name only: 'coupon' does not match `oc_coupon_product`, and a
     * table that is only JOINed does not count (coupon_history ... JOIN coupon is a
     * coupon_history query).
     *
     * @param array<int, array<string, mixed>>|\Closure $rows
     */
    public function onTable(string $table, array|\Closure $rows): self
    {
        $name = preg_quote(DB_PREFIX . $table, '/');

        return $this->onRegex('/\bFROM\s+`' . $name . '`/i', $rows);
    }

    /**
     * Rows for any query containing $needle (case-sensitive, exact text).
     *
     * @param array<int, array<string, mixed>>|\Closure $rows
     */
    public function on(string $needle, array|\Closure $rows): self
    {
        $this->rules[] = ['type' => 'text', 'pattern' => $needle, 'rows' => $rows];

        return $this;
    }

    /**
     * Rows for any query matching $regex. A closure receives the SQL and the match groups.
     *
     * @param array<int, array<string, mixed>>|\Closure $rows
     */
    public function onRegex(string $regex, array|\Closure $rows): self
    {
        if (@preg_match($regex, '') === false) {
            throw new \InvalidArgumentException('FakeDb: invalid regular expression ' . $regex);
        }

        $this->rules[] = ['type' => 'regex', 'pattern' => $regex, 'rows' => $rows];

        return $this;
    }

    /** Value getLastId() returns after the next INSERT. */
    public function setLastId(int $id): self
    {
        $this->lastId = $id;

        return $this;
    }

    public function setConnected(bool $connected): self
    {
        $this->connected = $connected;

        return $this;
    }

    // ----- The \Opencart\System\Library\DB interface ----------------------------------

    /**
     * @return \stdClass|true
     */
    public function query(string $sql): \stdClass|bool
    {
        $this->log[] = $sql;

        $rows = $this->rowsFor($sql);

        if (!preg_match('/^\s*(SELECT|SHOW|DESCRIBE)\b/i', $sql)) {
            // Writes: a matching closure may still run (to simulate a side effect).
            $this->affected = $rows === null ? 1 : count($rows);

            return true;
        }

        $rows ??= $this->emptyResultFor($sql);
        $result = new \stdClass();
        $result->num_rows = count($rows);
        $result->row = $rows[0] ?? [];
        $result->rows = $rows;
        $this->affected = count($rows);

        return $result;
    }

    /** Same characters as mysqli::real_escape_string. */
    public function escape(string $value): string
    {
        return str_replace(
            ['\\', "\0", "\n", "\r", "'", '"', "\x1a"],
            ['\\\\', '\\0', '\\n', '\\r', "\\'", '\\"', '\\Z'],
            $value
        );
    }

    public function countAffected(): int
    {
        return $this->affected;
    }

    public function getLastId(): int
    {
        return $this->lastId;
    }

    public function isConnected(): bool
    {
        return $this->connected;
    }

    // ----- Spy: what the code under test asked for -----------------------------------

    /** @return list<string> every SQL string, in order */
    public function queries(): array
    {
        return $this->log;
    }

    /** @return list<string> the SQL strings that contain $needle */
    public function queriesContaining(string $needle): array
    {
        return array_values(array_filter($this->log, fn (string $sql) => str_contains($sql, $needle)));
    }

    /** @return list<string> the SQL strings that match $regex */
    public function queriesMatching(string $regex): array
    {
        return array_values(array_filter($this->log, fn (string $sql) => preg_match($regex, $sql) === 1));
    }

    public function lastQuery(): ?string
    {
        return $this->log === [] ? null : $this->log[array_key_last($this->log)];
    }

    public function resetLog(): void
    {
        $this->log = [];
    }

    // ----- Internals --------------------------------------------------------------------

    /** @return array<int, array<string, mixed>> */
    private function emptyResultFor(string $sql): array
    {
        if (preg_match('/^\s*SELECT\s+COUNT\(\*\)\s+AS\s+`?(\w+)`?/i', $sql, $m) && !preg_match('/\bGROUP\s+BY\b/i', $sql)) {
            return [[$m[1] => 0]];
        }

        return [];
    }

    /** @return array<int, array<string, mixed>>|null null when no rule matches */
    private function rowsFor(string $sql): ?array
    {
        for ($i = count($this->rules) - 1; $i >= 0; $i--) {
            $rule = $this->rules[$i];
            $matches = [];

            if ($rule['type'] === 'text') {
                $hit = str_contains($sql, $rule['pattern']);
            } else {
                $hit = preg_match($rule['pattern'], $sql, $matches) === 1;
            }

            if ($hit) {
                $rows = $rule['rows'] instanceof \Closure ? ($rule['rows'])($sql, $matches) : $rule['rows'];

                return array_values($rows ?? []);
            }
        }

        return null;
    }
}
