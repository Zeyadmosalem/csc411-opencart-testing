<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles\Selftest;

use CSC411\Tests\Doubles\FakeDb;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\TestCase;

#[CoversClass(FakeDb::class)]
final class FakeDbTest extends TestCase
{
    private FakeDb $db;

    protected function setUp(): void
    {
        $this->db = new FakeDb();
    }

    public function testSelectResultHasTheMysqliAdaptorShape(): void
    {
        $this->db->onTable('coupon', [['coupon_id' => 1, 'code' => 'A'], ['coupon_id' => 2, 'code' => 'B']]);

        $result = $this->db->query("SELECT * FROM `oc_coupon` WHERE `status` = '1'");

        self::assertSame(2, $result->num_rows);
        self::assertSame(['coupon_id' => 1, 'code' => 'A'], $result->row);
        self::assertCount(2, $result->rows);
    }

    public function testUnmatchedSelectIsAnEmptyTable(): void
    {
        $result = $this->db->query("SELECT * FROM `oc_product` WHERE `product_id` = '1'");

        self::assertSame(0, $result->num_rows);
        self::assertSame([], $result->row);
        self::assertSame([], $result->rows);
    }

    public function testUnmatchedCountReturnsZeroLikeMysql(): void
    {
        $result = $this->db->query("SELECT COUNT(*) AS `total` FROM `oc_coupon_history` WHERE 1");

        self::assertSame(1, $result->num_rows);
        self::assertSame(['total' => 0], $result->row);
    }

    public function testTableRuleMatchesOnlyTheExactFromTable(): void
    {
        $this->db->onTable('coupon', [['coupon_id' => 1]]);

        self::assertSame(0, $this->db->query("SELECT * FROM `oc_coupon_product` WHERE 1")->num_rows);
        self::assertSame(
            ['total' => 0],
            $this->db->query("SELECT COUNT(*) AS `total` FROM `oc_coupon_history` `ch` LEFT JOIN `oc_coupon` `c` ON (1)")->row,
            'a table that is only joined must not answer the query'
        );
    }

    public function testLastRegisteredRuleWins(): void
    {
        $this->db->onTable('coupon', [['code' => 'DEFAULT']]);
        $this->db->on("`code` = 'OTHER'", [['code' => 'OTHER']]);

        self::assertSame('OTHER', $this->db->query("SELECT * FROM `oc_coupon` WHERE `code` = 'OTHER'")->row['code']);
        self::assertSame('DEFAULT', $this->db->query("SELECT * FROM `oc_coupon` WHERE `code` = 'X'")->row['code']);
    }

    public function testClosureRuleReceivesSqlAndMatchGroups(): void
    {
        $this->db->onRegex("/`product_id` = '(\\d+)'/", fn (string $sql, array $m) => [['product_id' => (int)$m[1]]]);

        self::assertSame(42, $this->db->query("SELECT * FROM `oc_product` WHERE `product_id` = '42'")->row['product_id']);
    }

    public function testWritesReturnTrueAndAreLogged(): void
    {
        $this->db->setLastId(77);

        self::assertTrue($this->db->query("INSERT INTO `oc_cart` SET `product_id` = '1'"));
        self::assertTrue($this->db->query("DELETE FROM `oc_cart` WHERE 1"));
        self::assertSame(77, $this->db->getLastId());
        self::assertCount(2, $this->db->queries());
        self::assertCount(1, $this->db->queriesContaining('INSERT INTO `oc_cart`'));
        self::assertCount(1, $this->db->queriesMatching('/^DELETE/'));
        self::assertSame("DELETE FROM `oc_cart` WHERE 1", $this->db->lastQuery());
    }

    public function testEscapeMatchesMysqliRealEscapeString(): void
    {
        self::assertSame("O\\'Brien \\\"x\\\" a\\\\b\\n", $this->db->escape("O'Brien \"x\" a\\b\n"));
    }

    public function testInvalidRegexIsRejectedAtSetUp(): void
    {
        $this->expectException(\InvalidArgumentException::class);

        $this->db->onRegex('/unclosed(/', []);
    }
}
