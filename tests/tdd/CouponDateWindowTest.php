<?php
declare(strict_types=1);

namespace CSC411\Tests\Tdd;

use CSC411\Coupon\CouponDateWindow;
use DateTimeImmutable;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\Attributes\TestDox;
use PHPUnit\Framework\TestCase;

/**
 * TDD of the coupon date rule (REQ-07(b), RR-05, DEF-001): a coupon is valid on every day
 * from its start date to its end date, both included; '0000-00-00' means "no limit".
 * Acceptance cases: tests/acceptance/features/coupon_dates.feature (TC-F4-ATDD-01..04).
 */
#[CoversClass(CouponDateWindow::class)]
final class CouponDateWindowTest extends TestCase
{
    private const NO_DATE = '0000-00-00';

    #[TestDox('TC-F4-TDD-01: a coupon with no start and no end date is valid on any day')]
    public function testNoDatesIsAlwaysValid(): void
    {
        $now = new DateTimeImmutable('2026-12-18 10:00:00');

        self::assertTrue(CouponDateWindow::contains(self::NO_DATE, self::NO_DATE, $now));
    }
}
