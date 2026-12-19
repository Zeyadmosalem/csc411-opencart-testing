# Evidence of the run of the 17 unexecuted cases

Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead). Not run by Osama or Zeyad personally.

**Environment.** OpenCart 4.1.0.4 (the project's Docker stack: PHP 8.2 + Apache, MySQL 8.0.40), started as the private compose project `m17` on http://localhost:8086 (port 8080 was taken on the machine), database reset to the seed baseline with `scripts/reset-db.sh` before every file. Test variables as in CI: `OC_MIN_QTY_PRODUCT_ID=1001`, `OC_OUT_OF_STOCK_PRODUCT_ID=1004`, `OC_COUPON_VALID=TEST10P`, `OC_COUPON_EXPIRED=TESTEXPIRED`, admin password `admin123`.

**How.** Each case is an automated pytest test in `tests/system/` (the checkout, coupon and order steps are HTTP requests through `tests/support/checkout_http.py`; the order status changes use the admin page object, like `test_order_workflow_system.py`). The test name carries the case id in brackets, for example `[TC-F5-EP-07]`. The actual behaviour of OpenCart is the result; the expected result is the one in `docs/test-design/test-case-catalogue.md`, which was not changed.

| File | Content |
| --- | --- |
| `group-1-coupon-fixed-shipping.txt` | TC-F4-DT-15 to 19 (6 tests: DT-18 has a second test with a UK address): 6 passed |
| `group-2-checkout-conditions.txt` | TC-F5-EP-01 to 10: 10 passed |
| `group-3-cancel-paths.txt` | TC-F6-ST-22 and 23: 2 passed |
| `group-4-r03-coupon-reuse.txt` | Extra: the system case for risk R-03 (same coupon on two real orders): 1 passed |
| `raw-step-answers.txt` | The raw answer of every checkout request (register, shipping, payment, confirm, cash-on-delivery confirm) for the blocked and the valid cases; output of an exploration script, not part of the pass/fail run |
| `full-suite-system.txt` | The whole `tests/system` suite once, after the new tests were added (see the totals in the file) |

## Results

| Case | Expected (catalogue) | Actual | Status |
| --- | --- | --- | --- |
| TC-F4-DT-15 | Fixed coupon accepted, -20.00, sub-total unchanged | -20.00 on 100.00, Total 98.00 | Pass |
| TC-F4-DT-16 | One discount of -20.00 over two products | -20.00 on 150.00; VAT 17.33 shows the amount is spread in proportion | Pass |
| TC-F4-DT-17 | Discount never above the eligible sub-total, goods part never negative | Amount 150.00 on a 100.00 cart: -100.00, Total 2.00 (fixed Eco Tax) | Pass |
| TC-F4-DT-18 | Shipping line is offset by the coupon line so the customer pays no shipping (reworded after decision D6; first version: "no shipping charge in the totals (line absent or 0.00)") | Shipping line kept at 5.00 and offset by "Coupon (TESTFREESHIP) -5.00": total 105.00 to 100.00. Decided by the test lead on 19 Dec 2026 (D-1 / D6) | Pass |
| TC-F4-DT-19 | No discount on goods, sub-total and tax unchanged | No discount line; totals equal the cart without the coupon | Pass |
| TC-F5-EP-01 | Redirect to the empty-cart page, no order | 302 to the cart page ("empty"), all steps redirect, no order row | Pass |
| TC-F5-EP-02 | Every step blocked (minimum quantity) | Product 1001 x 2: every step redirects to the cart, no order row | Pass |
| TC-F5-EP-03 | Every step blocked (above stock) | Product 1000 x 6: same | Pass |
| TC-F5-EP-04 | Every step blocked (out of stock) | Product 1004 x 1: same | Pass |
| TC-F5-EP-05 | Field errors on the payment address | Errors on address, city, postcode and region; next steps refused; setting found absent (off), restored | Pass |
| TC-F5-EP-06 | Field errors on the shipping address | Errors on address, city, postcode and region; next steps refused | Pass |
| TC-F5-EP-07 | Error asking for a shipping method | "Shipping method required!"; confirm refused | Pass |
| TC-F5-EP-08 | Error asking for a payment method | "Payment method required!"; confirm refused | Pass |
| TC-F5-EP-09 | Confirm stays disabled until the terms box is ticked; no order is created (reworded after decision D7; first version: "error naming the terms; no order") | No message: Confirm button stays disabled, no order row; ticking enables it. Decided by the test lead on 19 Dec 2026 (D-2 / D7) | Pass |
| TC-F5-EP-10 | Checkout proceeds, order Pending | Order placed, status Pending, cart emptied | Pass |
| TC-F6-ST-22 | Stock restored, coupon history removed | Stock 5, 4, 4, 5; coupon rows 0, 1, 1, 0 (before order, placed, Processing, Canceled) | Pass |
| TC-F6-ST-23 | Stock restored, coupon use not counted | Same; coupon used up after the order, accepted again after Canceled | Pass |

Points raised by the run, all decided by the test lead on 19 Dec 2026 (also in `docs/test-design/pending-defects-zeyad.md` and `defects/defect-register.md` v1.2): D-1 (free-shipping line wording) accepted, Pass, no defect; D-2 (no terms message) accepted, Pass, no defect, a usability observation; C-1 (fixed Eco Tax stays on the shipping after a free-shipping coupon with a UK address) registered as DEF-004 (Minor, not fixed). The raw output files in this folder are from the run itself and were not edited. The run changes no pass or fail count: no case is marked Fail and no test is `xfail` (the UK test records the actual saving of 6.00 and passes).

Settings that two cases change for the run and restore: "Payment Address Required" (`config_checkout_payment_address`, found absent) in TC-F5-EP-05; "Checkout Terms" (`config_checkout_id`, found 0) in TC-F5-EP-09 and 10; coupon values (`TESTFIXED20` amount, `TESTNODATES` "Uses Per Coupon") in TC-F4-DT-17 and TC-F6-ST-23. Every file starts from a fresh database reset.
