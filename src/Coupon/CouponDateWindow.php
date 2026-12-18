<?php
declare(strict_types=1);

namespace CSC411\Coupon;

use DateTimeImmutable;

final class CouponDateWindow
{
    public static function contains(string $dateStart, string $dateEnd, DateTimeImmutable $now): bool
    {
        if ($dateEnd !== '0000-00-00' && $now->format('Y-m-d') > $dateEnd) {
            return false;
        }

        return true;
    }
}
