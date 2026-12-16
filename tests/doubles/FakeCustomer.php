<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Fake for \Opencart\System\Library\Cart\Customer. Kind: stub + spy.
 *
 * The real class reads the customer row from the database in its constructor; this one
 * is told who is logged in. Same public methods and return types as the real class.
 *
 *   FakeCustomer::guest()
 *   FakeCustomer::loggedIn(1000)                         // customer 1000, group 1
 *   FakeCustomer::loggedIn(1000, groupId: 2, email: 'x@example.com')
 *   $customer->acceptLogin('test@example.com', 'Test@1234', 1000);  // for login() tests
 */
final class FakeCustomer
{
    private int $customerId = 0;
    private string $firstname = '';
    private string $lastname = '';
    private int $customerGroupId = 1;
    private string $email = '';
    private string $telephone = '';
    private bool $newsletter = false;
    private bool $safe = false;
    private bool $commenter = false;
    private int $addressId = 0;
    private float $balance = 0.0;
    private float $rewardPoints = 0.0;

    /** @var array<string, array{password: string, customer_id: int}> */
    private array $credentials = [];

    /** @var list<array{email: string, override: bool, result: bool}> */
    private array $loginAttempts = [];

    public static function guest(): self
    {
        return new self();
    }

    public static function loggedIn(
        int $customerId,
        int $groupId = 1,
        string $email = 'test.customer@example.com',
        string $firstname = 'Test',
        string $lastname = 'Customer',
        int $addressId = 0,
        float $balance = 0.0,
        float $rewardPoints = 0.0,
    ): self {
        if ($customerId <= 0) {
            throw new \InvalidArgumentException('FakeCustomer: a logged-in customer needs an id above 0');
        }

        $customer = new self();
        $customer->customerId = $customerId;
        $customer->customerGroupId = $groupId;
        $customer->email = $email;
        $customer->firstname = $firstname;
        $customer->lastname = $lastname;
        $customer->addressId = $addressId;
        $customer->balance = $balance;
        $customer->rewardPoints = $rewardPoints;

        return $customer;
    }

    /** Lets login($email, $password) succeed and become this customer id. */
    public function acceptLogin(string $email, string $password, int $customerId): self
    {
        $this->credentials[strtolower($email)] = ['password' => $password, 'customer_id' => $customerId];

        return $this;
    }

    // ----- Same interface as the real Customer --------------------------------------------

    public function login(string $email, string $password, bool $override = false): bool
    {
        $entry = $this->credentials[strtolower($email)] ?? null;
        $ok = $entry !== null && ($override || $entry['password'] === $password);

        if ($ok) {
            $this->customerId = $entry['customer_id'];
            $this->email = $email;
        }

        $this->loginAttempts[] = ['email' => $email, 'override' => $override, 'result' => $ok];

        return $ok;
    }

    public function logout(): void
    {
        $this->customerId = 0;
        $this->firstname = '';
        $this->lastname = '';
        $this->customerGroupId = 0;
        $this->email = '';
        $this->telephone = '';
        $this->newsletter = false;
        $this->safe = false;
        $this->commenter = false;
    }

    public function isLogged(): bool
    {
        return $this->customerId > 0;
    }

    public function getId(): int
    {
        return $this->customerId;
    }

    public function getFirstName(): string
    {
        return $this->firstname;
    }

    public function getLastName(): string
    {
        return $this->lastname;
    }

    public function getGroupId(): int
    {
        return $this->customerGroupId;
    }

    public function getEmail(): string
    {
        return $this->email;
    }

    public function getTelephone(): string
    {
        return $this->telephone;
    }

    public function getNewsletter(): bool
    {
        return $this->newsletter;
    }

    public function isSafe(): bool
    {
        return $this->safe;
    }

    public function isCommenter(): bool
    {
        return $this->commenter;
    }

    public function getAddressId(): int
    {
        return $this->addressId;
    }

    public function getBalance(): float
    {
        return $this->balance;
    }

    public function getRewardPoints(): float
    {
        return $this->rewardPoints;
    }

    // ----- Spy -------------------------------------------------------------------------

    /** @return list<array{email: string, override: bool, result: bool}> */
    public function loginAttempts(): array
    {
        return $this->loginAttempts;
    }
}
