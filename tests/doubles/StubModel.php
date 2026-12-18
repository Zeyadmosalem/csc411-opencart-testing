<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

/**
 * Stand-in for any OpenCart model a class under test loads (e.g. catalog/product).
 * Kind: stub + spy. Give each method a fixed value or a closure; every call is recorded.
 * Calling a method that was not given throws, so a test never passes by accident.
 *
 *   $products = new StubModel([
 *       'getTotalCategoriesByCategoryId' => fn (int $productId, int $categoryId) =>
 *           ($productId === 1002 && $categoryId === 28) ? 1 : 0,
 *   ]);
 */
final class StubModel
{
    /** @var list<array{method: string, args: array<int, mixed>}> */
    private array $calls = [];

    /** @param array<string, mixed> $methods method name => return value or \Closure */
    public function __construct(private array $methods = [])
    {
    }

    public function will(string $method, mixed $returnOrClosure): self
    {
        $this->methods[$method] = $returnOrClosure;

        return $this;
    }

    /** @param array<int, mixed> $args */
    public function __call(string $method, array $args): mixed
    {
        if (!array_key_exists($method, $this->methods)) {
            throw new \LogicException("StubModel: no answer given for $method(). Add it with will('$method', ...).");
        }

        $this->calls[] = ['method' => $method, 'args' => $args];
        $answer = $this->methods[$method];

        return $answer instanceof \Closure ? $answer(...$args) : $answer;
    }

    /** @return list<array<int, mixed>> the argument lists of every call to $method */
    public function callsTo(string $method): array
    {
        $found = [];

        foreach ($this->calls as $call) {
            if ($call['method'] === $method) {
                $found[] = $call['args'];
            }
        }

        return $found;
    }
}
