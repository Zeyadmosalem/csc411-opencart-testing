# PHP tests (PHPUnit)

**Owner:** Moustafa · PHPUnit 11.5 · PHP 8.2+

## Set-up (once)

```bash
git clone --branch 4.1.0.4 --depth 1 https://github.com/opencart/opencart.git sut   # system under test
composer install                                                                    # PHPUnit into vendor/
```

`sut/` and `vendor/` are git-ignored. `tests/bootstrap.php` loads OpenCart's classes from `sut/upload` with OpenCart's own autoloader, the same way `system/framework.php` does, but it does not start the application or connect to a database.

## Run

| Command | Runs |
| --- | --- |
| `vendor/bin/phpunit` | every suite |
| `composer test:doubles` | the test doubles' own checks (`tests/doubles/Selftest`) |
| `composer test:component` | component tests (`tests/component`): one OpenCart class, every collaborator a double, no database |
| `composer test:integration` | integration tests (`tests/integration`): real classes against the Docker database (start it first, see `docker/README.md`) |

Test files end in `Test.php`. Put the test-case ID at the start of each test's `#[TestDox(...)]`, e.g. `TC-F4-CT-07 (DT-07, R4; BVA-01): subtotal 99.99 below the minimum 100.00 is rejected`, so `--testdox` output traces straight to the design.

## Shared test doubles (`tests/doubles`, risk R-11)

OpenCart classes get their collaborators from a `Registry` (`$this->db`, `$this->cart`, `$this->customer`, ...). `CatalogFixture` builds a **real** `Registry` with every collaborator replaced by a double, so the class under test runs unchanged and nothing touches MySQL.

| Double | Replaces | Kind | What it gives the test |
| --- | --- | --- | --- |
| `FakeDb` | `System\Library\DB` | fake + spy | canned rows per table / text / regex (last rule wins); same result shape as the mysqli adaptor; records every SQL string |
| `Rows` | – | builder | full rows for `oc_coupon`, `oc_cart` and the product query, with valid defaults |
| `FakeCart` | `Library\Cart\Cart` | fake + spy | product lines with every key the real `getProducts()` returns; same subtotal, tax and total arithmetic |
| `FakeCustomer` | `Library\Cart\Customer` | stub + spy | `guest()` / `loggedIn(id, group)`; `login()` succeeds only for credentials you accept |
| `FakeTax` | `Library\Cart\Tax` | fake | rates per tax class (P = percent, F = fixed), same arithmetic as the real class |
| `FakeLoader` | `System\Engine\Loader` | fake + spy | `load->model('x/y')` puts the object you provided under `model_x_y`; fails loudly if you provided none |
| `StubModel` | any loaded model | stub + spy | fixed answers or closures per method; records calls; unknown methods throw |
| `FakeSession`, `FakeWeight`, `FakeLanguage` | `Library\Session`, `Library\Cart\Weight`, `Library\Language` | fake / stub | in-memory session data; weight conversion; language strings (unknown keys return the key) |

### Example: a component test of `Coupon::getCoupon()`

```php
$f = CatalogFixture::create();
$f->db->onTable('coupon', [Rows::coupon(['code' => 'TESTMIN100', 'total' => 100])]);
$f->cart->withProduct(1003, price: 99.99);                       // subtotal just below the minimum
$coupon = $f->model(Coupon::class, 'marketing/coupon');           // the real OpenCart model

self::assertSame([], $coupon->getCoupon('TESTMIN100'));
```

- Log a customer in with `$f->loginAs(1000)`, then build the model again.
- A coupon restricted to categories loads `catalog/product`: give it with `$f->load->provide('catalog/product', new StubModel([...]))`.
- Coupon history counts: `$f->db->onRegex('/COUNT.*coupon_history/', [['total' => 3]])`. Unmatched `COUNT(*)` queries return 0, as MySQL does.

### Example: the real `Cart` on `FakeDb` (white-box of `Cart::getProducts()`)

```php
$f = CatalogFixture::create();
$f->db->onTable('cart', [Rows::cart(1001, quantity: 2)]);
$f->db->onTable('product_to_store', [Rows::product(1001, ['minimum' => 3])]);
$cart = $f->useRealCart();                                         // register rows first: the constructor reads them

self::assertFalse($cart->getProducts()[1]['minimum_status']);
```

`tests/doubles/Selftest/DoublesDriveRealOpenCartTest.php` has both of these working end to end.

### Rules

- Use `FakeCart` when the cart is a collaborator; use the real `Cart` (`useRealCart()`) when the cart is under test.
- Do not edit a double to make one test pass. If a double behaves differently from OpenCart, fix it and add a self-test that shows the OpenCart behaviour.
- Dates in rows come from `Rows::day($offset)` (UTC), so tests do not break as the calendar moves.
