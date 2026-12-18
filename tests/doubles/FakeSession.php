<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\Session. Kind: fake.
 * Holds `data` in memory; no cookie, no storage, no database.
 */
final class FakeSession
{
    /** @var array<string, mixed> */
    public array $data;

    /** @param array<string, mixed> $data */
    public function __construct(private string $id = 'csc411-test-session', array $data = [])
    {
        $this->data = $data;
    }

    public function getId(): string
    {
        return $this->id;
    }

    public function start(string $session_id = ''): string
    {
        if ($session_id !== '') {
            $this->id = $session_id;
        }

        return $this->id;
    }

    public function close(): void
    {
    }

    public function destroy(): void
    {
        $this->data = [];
    }

    public function gc(): void
    {
    }
}
