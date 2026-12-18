# White-box coverage – before and after

**Owner:** Moustafa · **Spec:** part C, white-box testing of two business-logic functions · **Tool:** PHPUnit 11.5 + Xdebug 3.4 (statement, branch and path coverage), run in the `tests` container

| Function | File (OpenCart 4.1.0.4) | Requirement | Why this function |
| --- | --- | --- | --- |
| `Coupon::getCoupon()` | `catalog/model/marketing/coupon.php`, lines 24–94 | REQ-07 | All seven coupon-validity conditions of the decision table are decided here |
| `Cart::getProducts()` | `system/library/cart/cart.php`, lines 75–308 | REQ-03, REQ-05, REQ-06 | Builds every cart line: price, options, stock, minimum, discounts; every cart total uses it |

## How it was measured

```bash
scripts/coverage.sh initial   # black-box component tests only (group "white-box" excluded)
scripts/coverage.sh final     # all component tests, including the white-box gap tests
```

Order, as the spec requires: the black-box tables (EP/BVA, decision table) were designed first and automated as component tests; then the initial coverage was measured; then the gaps were read from the report and closed with tests written from the code (group `white-box`); then the final coverage was measured. Each folder holds `html/` (open `html/index.html`), `summary.txt` (the two functions, with the lines and branches never run), `coverage.txt`, `junit.xml` and `phpunit.txt`.

## Results

| Function | Measure | Initial (42 black-box tests) | Final (63 tests) |
| --- | --- | --- | --- |
| `Coupon::getCoupon()` | statements | 34 / 34 = **100 %** | 34 / 34 = **100 %** |
| | branches | 44 / 44 = **100 %** | 44 / 44 = **100 %** |
| `Cart::getProducts()` | statements | 76 / 140 = **54.3 %** | 140 / 140 = **100 %** |
| | branches | 64 / 135 = **47.4 %** | 135 / 135 = **100 %** |

## Gaps found and the tests that close them

| Gap in the initial report (`Cart::getProducts()`) | Lines | Test added |
| --- | --- | --- |
| Variant product: options from the variant data, read from the master product | 97–111 | TC-F3-WB-01 |
| Radio option; "-" price, points and weight prefixes; option value out of stock | 117–147 | TC-F3-WB-02 |
| Checkbox option with several ticked values, "+" and "-" prefixes | 150–178 | TC-F3-WB-03, TC-F3-WB-10 (value with 1 left for 2) |
| Text, textarea, file, date, datetime and time options; unknown option type | 183–198 | TC-F3-WB-04 (6 cases), TC-F3-WB-09 |
| Subscription product priced by its plan, with and without a trial | 216–226 | TC-F3-WB-05 (2 cases) |
| Quantity discounts of type F, P and S | 229–243 | TC-F3-WB-06 (3 cases) |
| Reward points, product points, downloads | 256–287 | TC-F3-WB-07 |
| Override stored on the cart row | 291–300 | TC-F3-WB-08 |
| Cart row stored with an empty option field | 93 | TC-F3-WB-11 |

`Coupon::getCoupon()` had no line or branch gap. Two **paths** through its eligible-product loop were never combined by the black-box cases, so two path tests were added: TC-F4-WB-01 (a product on the coupon's product list skips the category checks) and TC-F4-WB-02 (a product in two eligible categories). TC-F4-WB-02 confirms static-analysis finding SA-08 – the inner `continue` lists the product twice – and shows it is harmless: the discount is still 12.00, not 24.00, because the order total checks eligibility with `in_array()`.

## What is still not covered, and why

- **Paths.** Xdebug lists at most 4 096 paths per function. Both functions have loops over cart lines, options and categories, so the number of paths is far larger and most listed paths are infeasible (e.g. a checkbox option that is also a radio option). The path figure (≈ 0 %) is therefore reported but not used as a target.
- **Equivalent conditions.** Some conditions cannot be told apart by any test with day-level dates: `strtotime(date_start) < now` and `<= now` give the same result for a DATE column (a mutation test confirmed it survives), so no test can "kill" that difference.
- **Other functions in the same files** (e.g. `Cart::add()`, `Coupon::addHistory()`) are outside the two white-box targets; they are exercised by the integration tests instead.

## 100 % coverage does not prove correctness

`Coupon::getCoupon()` had 100 % statement and branch coverage **before** any white-box test, and it still contains defect **DEF-001**: a coupon is rejected on its own end date. Every line and every branch of the date check runs, but the check itself (`strtotime(date_end) > now`) is wrong for a DATE column. Coverage shows that code was *run*; only a test with the right expected result (TC-F4-CT-15, TC-F4-ATDD-01) shows that it is *right*. The fix and its confirmation are in `patches/` and `test-results/confirmation/`.
