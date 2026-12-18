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
| `composer test:tdd` | the code written test-first (`tests/tdd`, `src/`) |
| `scripts/run-all.sh` (Windows: `powershell -ExecutionPolicy Bypass -File scripts\run-all.ps1`) | everything above in the `tests` container, in order, with logs in `test-results/` (see the main README) |
| `scripts/coverage.sh initial` / `final` | white-box coverage with Xdebug (see `coverage/README.md`) |
| `vendor/bin/phpunit --testdox` | same, listing every test by its test-case ID |
| `vendor/bin/phpunit --group known-defect` | only the tests that reproduce a logged defect; these fail on purpose and are left out of the normal run |

Test files end in `Test.php`. Put the test-case ID at the start of each test's `#[TestDox(...)]`, e.g. `TC-F4-CT-07 (DT-07, R4; BVA-01): subtotal 99.99 below the minimum 100.00 is rejected`, so `--testdox` output traces straight to the design.

## Component tests (`tests/component`)

| File | Class under test | Requirement | Test-case IDs | Cases |
| --- | --- | --- | --- | --- |
| `Coupon/CouponValidityTest.php` | `Coupon::getCoupon()` | REQ-07 | TC-F4-CT-01 … 15 and 20 (one per decision-table rule, plus BVA boundaries) | 16 (1 known defect) |
| `Coupon/CouponDiscountTest.php` | `Total\Coupon::getTotal()` | REQ-08 | TC-F4-CT-16 … 19 (CT-18: a fixed discount is capped at the eligible products, RR-15) | 4 |
| `Cart/CartProductsTest.php` | `Cart::getProducts()`, `getSubTotal()`, `hasStock()`, `hasMinimum()` | REQ-03, REQ-05, REQ-06 | TC-F2-CT-01, 02 (minimum quantity); TC-F3-CT-01 … 06 (totals, stock, option price, unavailable product) | 8 |
| `Validation/ValidationHelpersTest.php` | `oc_validate_length()`, `oc_validate_email()` | REQ-09 | TC-F7-CT-01 … 03 (the first-name and e-mail EP/BVA values only) | 3 test methods, 15 runs |

The coupon tests use the base coupon and base situation of the decision table (`docs/test-design/decision-table.md`, section 4) and make exactly one condition false per rejection test.

**Known defect:** TC-F4-CT-15 (end date = today) fails because the coupon is read as ending at 00:00 on its end date, against the team's decision that the end date is inclusive (RR-05). This is DEF-001. The fix, written test-first (`src/Coupon/CouponDateWindow.php`, `tests/tdd/`), is `patches/DEF-001-coupon-end-date.patch`; `scripts/confirm-def-001.sh` applies it, runs the confirmation and regression tests, and restores the unfixed release (log: `test-results/confirmation/DEF-001-confirmation.txt`).

## White-box gap tests (group `white-box`)

`Cart/CartWhiteBoxTest.php` (TC-F3-WB-01 … 11) and `Coupon/CouponWhiteBoxTest.php` (TC-F4-WB-01, 02) were written **from the code**, after the initial coverage of `Cart::getProducts()` and `Coupon::getCoupon()` showed which lines, branches and paths the black-box tests never ran. They live in the component suite but carry `#[Group('white-box')]`, so `scripts/coverage.sh initial` can leave them out and measure the black-box coverage on its own. Results and the remaining gaps: `coverage/README.md`.

## Test-first code (`tests/tdd`, `src/`)

`CouponDateWindow` (`src/Coupon/`) is the coupon date rule of REQ-07(b) with an inclusive end date, written by TDD in four red-green-refactor cycles (one commit per step, each message quotes the PHPUnit result). Its acceptance cases were written first: `tests/acceptance/features/coupon_dates.feature` (TC-F4-ATDD-01 … 04). Tests: TC-F4-TDD-01 … 06. The same rule fixes DEF-001 through `patches/DEF-001-coupon-end-date.patch`.

## Integration tests (`tests/integration`)

Real OpenCart classes working together on the **real Docker database** (start it first: `docker compose up -d --wait`). `IntegrationTestCase` wires the storefront the way `system/framework.php` and `startup/setting.php` do: real `Config` (settings read from `oc_setting`), `Event`, `Factory`, `Loader`, `Cache`, `DB`, `Request`, `Customer`, `Tax`, `Weight` and `Cart`. Only the HTTP session storage is an in-memory `FakeSession`, because it is not one of the modules under test.

Integration test-case IDs (`TC-Fn-IT-nn`) are numbered globally across all files, not per file or per feature, so the numbers are not consecutive within one file.

Every test runs inside a database **transaction that is rolled back** in `tearDown()`, so the seed data (`docker/db/initdb/02-seed.sql`) is identical for every test and nothing has to be reset afterwards. Connection: `CSC411_DB_HOST` (default `127.0.0.1`) and `CSC411_DB_PORT` (default `3307`).

| File | Modules | Requirement | Test-case IDs |
| --- | --- | --- | --- |
| `CatalogCartIntegrationTest.php` | Catalog ↔ Cart | REQ-03, REQ-05, REQ-06 | TC-F2-IT-01 (cart shows catalogue name, model, price, total), TC-F3-IT-02 (stock, minimum and status flags from the catalogue) |
| `CartCouponIntegrationTest.php` | Cart ↔ Coupons | REQ-07(e), (f), (g) | TC-F4-IT-03 (product-restricted coupon follows the cart), TC-F4-IT-04 (usage history and login from the database), TC-F4-IT-07 (category coupon includes subcategories through `oc_category_path`, which the component test TC-F4-CT-13 cannot reach) |
| `CartOrderIntegrationTest.php` | Cart ↔ Order ↔ stock ↔ Coupons | REQ-12, REQ-13 | TC-F5-IT-05 (order placed: Pending, stock 5 → 4, coupon use recorded), TC-F6-IT-06 (order cancelled: restock, coupon use removed), TC-F6-IT-08 (`known-defect`: a forbidden change Canceled → Processing is accepted, DEF-002) |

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
