<?php
declare(strict_types=1);

namespace CSC411\Tests\Doubles;

use Opencart\System\Engine\Registry;

/**
 * Fake for \Opencart\System\Engine\Loader (`$this->load`). Kind: fake + spy.
 *
 * The real loader finds a model file, builds it and stores a proxy in the registry as
 * `model_<route with / as _>`. This one stores the object you gave it for that route, so
 * the code under test gets your stub. Loading a route you did not give fails loudly.
 *
 *   $fixture->load->provide('catalog/product', new StubModel([...]));
 *   // code under test: $this->load->model('catalog/product');
 *   //                  $this->model_catalog_product->getProduct(...)  -> your stub
 */
final class FakeLoader
{
    /** @var array<string, object> */
    private array $models = [];

    /** @var list<string> */
    private array $loaded = [];

    /** @var array<string, array<string, string>> */
    private array $languages = [];

    public function __construct(private Registry $registry)
    {
    }

    public function provide(string $route, object $model): self
    {
        $this->models[$route] = $model;

        return $this;
    }

    /** @param array<string, string> $strings */
    public function provideLanguage(string $route, array $strings): self
    {
        $this->languages[$route] = $strings;

        return $this;
    }

    public static function keyFor(string $route): string
    {
        $route = (string)preg_replace('/[^a-zA-Z0-9_\/]/', '', $route);

        return 'model_' . str_replace('/', '_', $route);
    }

    // ----- Same interface as the real Loader (the parts models and libraries use) -----

    public function model(string $route): void
    {
        $this->loaded[] = $route;

        if (!isset($this->models[$route])) {
            throw new \LogicException("FakeLoader: the code loaded model '$route' but the test did not provide it. Use provide('$route', ...).");
        }

        $this->registry->set(self::keyFor($route), $this->models[$route]);
    }

    /**
     * Like the real loader: the strings provided for $route are stored in the registry's
     * language object, as `<prefix>_<key>` when a prefix is given.
     *
     * @return array<string, string>
     */
    public function language(string $route, string $prefix = '', string $code = ''): array
    {
        $strings = $this->languages[$route] ?? [];
        $output = [];

        foreach ($strings as $key => $value) {
            $output[$prefix !== '' ? $prefix . '_' . $key : $key] = $value;
        }

        $language = $this->registry->get('language');

        if ($language !== null) {
            foreach ($output as $key => $value) {
                $language->set($key, $value);
            }
        }

        return $output;
    }

    public function helper(string $route): void
    {
        require_once DIR_SYSTEM . 'helper/' . basename($route) . '.php';
    }

    /** @param array<string, mixed> $data */
    public function view(string $route, array $data = [], string $code = ''): string
    {
        return '';
    }

    // ----- Spy -------------------------------------------------------------------------

    /** @return list<string> every model route loaded, in order */
    public function loadedModels(): array
    {
        return $this->loaded;
    }
}
