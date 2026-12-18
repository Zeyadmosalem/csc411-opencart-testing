<?php
declare(strict_types=1);

namespace CSC411\Coupon;

use DateTimeImmutable;
use InvalidArgumentException;

/**
 * The coupon date rule of REQ-07(b) as the team decided it (6 Dec, review finding RR-05):
 * a coupon is valid on every calendar day from its start date to its end date, BOTH
 * included, at any time of day. OpenCart stores a missing date as '0000-00-00' (no limit).
 *
 * OpenCart 4.1.0.4 compares the end date as a moment (strtotime(date_end) > now), so a
 * coupon stops at 00:00 at the START of its end date (defect DEF-001). This class compares
 * calendar days instead; patches/DEF-001-coupon-end-date.patch applies the same rule to
 * OpenCart's Coupon::getCoupon().
 */
final class CouponDateWindow
{
    /** OpenCart stores an empty coupon date as a zero DATE. */
    public const NO_LIMIT = '0000-00-00';

    /**
     * @param string $dateStart Y-m-d, or NO_LIMIT
     * @param string $dateEnd   Y-m-d, or NO_LIMIT
     *
     * @throws InvalidArgumentException when a date is not NO_LIMIT or a real Y-m-d date
     */
    public static function contains(string $dateStart, string $dateEnd, DateTimeImmutable $now): bool
    {
        self::assertDate($dateStart);
        self::assertDate($dateEnd);

        $today = $now->format('Y-m-d');

        return !self::isBefore($today, $dateStart) && !self::isAfter($today, $dateEnd);
    }

    /**
     * Days are compared as Y-m-d text, which is only correct for real, zero-padded dates
     * ('2026-1-5' > '2026-12-18' as text), so anything else is refused.
     */
    private static function assertDate(string $date): void
    {
        if ($date === '') {
            throw new InvalidArgumentException('Coupon date is empty; use ' . self::NO_LIMIT . ' for no limit');
        }

        if ($date === self::NO_LIMIT) {
            return;
        }

        $parsed = DateTimeImmutable::createFromFormat('!Y-m-d', $date);

        if ($parsed === false || $parsed->format('Y-m-d') !== $date) {
            throw new InvalidArgumentException("Coupon date '$date' is not a Y-m-d calendar date");
        }
    }

    /** True when $day comes before $limit; a missing limit is never passed. Dates are Y-m-d. */
    private static function isBefore(string $day, string $limit): bool
    {
        return $limit !== self::NO_LIMIT && $day < $limit;
    }

    /** True when $day comes after $limit; a missing limit is never passed. Dates are Y-m-d. */
    private static function isAfter(string $day, string $limit): bool
    {
        return $limit !== self::NO_LIMIT && $day > $limit;
    }
}
