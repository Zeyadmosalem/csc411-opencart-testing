<?php
declare(strict_types=1);

namespace CSC411\Tests\Component\Validation;

use PHPUnit\Framework\Attributes\CoversFunction;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\Attributes\TestDox;
use PHPUnit\Framework\TestCase;

/**
 * Component tests of the validation helpers the registration form uses (REQ-09),
 * system/helper/validation.php. Values are Zeyad's EP/BVA cases (docs/test-design/ep-bva.md),
 * checked here at the helper level; the system tests check the same values through the form.
 */
#[CoversFunction('oc_validate_length')]
#[CoversFunction('oc_validate_email')]
final class ValidationHelpersTest extends TestCase
{
    /** @return array<string, array{string, bool}> */
    public static function firstNameLengths(): array
    {
        return [
            'TC-F7-BVA-01 length 0'             => ['', false],
            'TC-F7-BVA-02 length 1 (min)'       => ['A', true],
            'TC-F7-BVA-03 length 2'             => ['Al', true],
            'TC-F7-BVA-04 length 31'            => [str_repeat('a', 31), true],
            'TC-F7-BVA-05 length 32 (max)'      => [str_repeat('a', 32), true],
            'TC-F7-BVA-06 length 33'            => [str_repeat('a', 33), false],
            'TC-F7-BVA-07 spaces only'          => ['   ', false],
            'TC-F7-BVA-08 32 multibyte letters' => [str_repeat('ز', 32), true],
        ];
    }

    #[DataProvider('firstNameLengths')]
    #[TestDox('TC-F7-CT-01 (REQ-09): oc_validate_length(name, 1, 32) – the first-name limits register.php uses – trims and counts characters: $_dataName')]
    public function testFirstNameLength(string $name, bool $valid): void
    {
        self::assertSame($valid, oc_validate_length($name, 1, 32));
    }

    #[TestDox('TC-F7-CT-02 (REQ-09): leading and trailing spaces are not counted')]
    public function testSurroundingSpacesAreNotCounted(): void
    {
        self::assertTrue(oc_validate_length('  ' . str_repeat('a', 32) . '  ', 1, 32));
    }

    /** @return array<string, array{string, bool}> */
    public static function emails(): array
    {
        // Exact-length addresses with a legal shape: local part 'user' (local parts may not
        // exceed 64) and a domain of two labels (each at most 63): user@<60 a>.<n b>.com
        $sized = static fn (int $length): string =>
            'user@' . str_repeat('a', 60) . '.' . str_repeat('b', $length - strlen('user@') - 61 - strlen('.com')) . '.com';

        return [
            'TC-F7-EP-01 valid'              => ['new.user01@example.com', true],
            'TC-F7-EP-03 no @'               => ['new.user.example.com', false],
            'TC-F7-EP-04 no domain'          => ['newuser@', false],
            'TC-F7-EP-05 empty'              => ['', false],
            'TC-F7-BVA-21 length 96 (max)'   => [$sized(96), true],
            'TC-F7-BVA-22 length 97'         => [$sized(97), false],
        ];
    }

    #[DataProvider('emails')]
    #[TestDox('TC-F7-CT-03 (REQ-09): e-mail must be valid and at most 96 characters: $_dataName')]
    public function testEmail(string $email, bool $valid): void
    {
        self::assertSame($valid, oc_validate_email($email));
    }
}
