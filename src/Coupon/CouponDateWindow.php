<?php
declare(strict_types=1);

namespace CSC411\Coupon;

use DateTimeImmutable;

final class CouponDateWindow
{
    /** OpenCart stores an empty coupon date as a zero DATE. */
    public const NO_LIMIT = '0000-00-00';

    public static function contains(string $dateStart, string $dateEnd, DateTimeImmutable $now): bool
    {
        $today = $now->format('Y-m-d');

        if ($dateStart !== self::NO_LIMIT && $today < $dateStart) {
            return false;
        }

        return !self::isAfter($today, $dateEnd);
    }

    /** True when $day comes after $limit; a missing limit is never passed. Dates are Y-m-d. */
    private static function isAfter(string $day, string $limit): bool
    {
        return $limit !== self::NO_LIMIT && $day > $limit;
    }
}
