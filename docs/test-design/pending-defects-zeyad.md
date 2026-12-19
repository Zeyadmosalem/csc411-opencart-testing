# Pending defect candidates and decisions from the run of the 17 cases

Raised: 19 Dec 2026. Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead). Not in the defect register (`defects/defect-register.md`): no DEF number is assigned here. The test lead decides whether to register any of these and how to rule on the wording questions.

## Result

All 17 cases that had no run (TC-F4-DT-15 to 19, TC-F5-EP-01 to 10, TC-F6-ST-22 and 23) were executed against OpenCart 4.1.0.4 and all 17 pass; the extra test for risk R-03 passes too. **No requirement is contradicted.** Evidence: `test-results/manual-17/`. Two cases (TC-F4-DT-18 and TC-F5-EP-09) pass on the requirement but not on the literal wording of the expected result; they are listed below as decisions, and the expected results in the catalogue were not changed.

## Candidate defect

| # | Candidate | Requirement | Evidence | Suggested severity | What is needed |
| --- | --- | --- | --- | --- | --- |
| C-1 | **Free-shipping coupon leaves the fixed tax on the shipping.** With a UK delivery address the flat shipping of 5.00 carries VAT 1.00 and an Eco Tax of 2.00. Coupon TESTFREESHIP removes the price (5.00) and the VAT (1.00) but not the Eco Tax: the order is 6.00 cheaper, not 8.00, and the customer still pays 2.00 on a "free" shipping (total 124.00 with the coupon, 130.00 without). Cause: `extension/opencart/catalog/model/total/coupon.php` reverses only tax rates of type `P` (percentage) for the shipping, not fixed ones | REQ-08 ("a free-shipping coupon removes the shipping charge") | `test-results/manual-17/group-1-coupon-fixed-shipping.txt` (test `test_free_shipping_coupon_with_a_uk_address_removes_price_and_vat_but_not_eco_tax`, which asserts the recorded actual saving of 6.00); reproduces on every run | Minor (small amount, standard OpenCart tax setup; depends on the store having a fixed tax rate on the shipping tax class) | Decide whether the Eco Tax on shipping counts as part of "the shipping charge". If yes, register it and change the test to expect a saving of 8.00 as `xfail(strict=True)` |

## Decisions needed (wording of an expected result)

| # | Case | Expected result in the catalogue | Actual behaviour | Why it is not a failure of the requirement | Decision |
| --- | --- | --- | --- | --- | --- |
| D-1 | TC-F4-DT-18 | "no shipping charge in the totals (line absent or 0.00)" | The shipping line stays at 5.00 and OpenCart adds a line "Coupon (TESTFREESHIP) -5.00"; the total is 5.00 lower (Egypt address, no tax: 105.00 to 100.00) | REQ-08 says the coupon "removes the shipping charge"; the charge is removed in effect. The catalogue lists two presentations (line absent or 0.00) and OpenCart uses a third | Accept the offsetting line as meeting REQ-08, or change the expected result wording (the catalogue was left as it is) |
| D-2 | TC-F5-EP-09 | "Error naming the terms; no order created" | No message. With a terms page set and the box not ticked, the Confirm button is rendered disabled; the cash-on-delivery confirmation answers an error, no order row is added; ticking the box enables the button | REQ-11 asks only that checkout proceeds when the terms are accepted; it says nothing about a message | Accept the silent disabled button, or log a usability finding. In addition, a raw language key (`error_order`) is returned by the cash-on-delivery confirmation request when there is no order (the browser cannot send it while the button is disabled): cosmetic |

## Observations (not defects)

| # | Observation | Evidence |
| --- | --- | --- |
| O-1 | TC-F4-DT-15 alone cannot tell a fixed amount from a percentage: 20.00 is also 20 % of 100.00. TC-F4-DT-16 (150.00 sub-total, discount 20.00 in total) and TC-F4-DT-17 do | group-1 |
| O-2 | TC-F4-DT-17: the requirement says "never below zero" but not where the discount stops. Actual: the discount is capped at the eligible sub-total (150.00 amount on a 100.00 cart gives -100.00); the order total is then 2.00 because the fixed Eco Tax of 2.00 is not reduced | group-1 |
| O-3 | A free-shipping coupon has no visible effect until a shipping method is chosen (cart totals before and after the coupon are equal, TC-F4-DT-19) | group-1 |
| O-4 | The confirm step creates an order row with status 0 ("missing order") as soon as all conditions are met, before the payment is confirmed; blocked checkouts leave `oc_order` untouched. The "no order created" checks count all rows for that reason | group-2, `tests/system/test_manual17_checkout_conditions.py` |
| O-5 | The seeded database has no "Payment Address Required" setting (off) and no checkout terms page (0): TC-F5-EP-05 and 09 switch them on for the run and restore the found values | group-2 |
