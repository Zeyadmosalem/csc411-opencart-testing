# Pending defect candidates from Abdelrahman's tests

Raised: 18 Dec 2026. Not in Osama's register (`defects/`); Osama decides whether to register any of these.

## Result of running his 25 system tests, 2 HTTP integration tests and 3 BDD scenarios

All 25 + 2 + 3 pass (plus 2 smoke tests) against OpenCart 4.1.0.4 after the test-code fixes listed in
`tests/results/abdelrahman-functional-summary.txt`. **No SUT defect was found by these tests.** Every failure in the
first run was a stale selector, wrong route or wrong test premise in the test code itself.

## Observations (not defects; recorded for Osama and Moustafa to confirm)

| # | Observation | Evidence | Verdict |
| --- | --- | --- | --- |
| O-1 | Adding product 1001 (minimum 3) with quantity 1 from the product page puts 3 in the cart (line total 30.00) with no warning. The "Minimum order amount is 3!" warning appears only after the cart quantity is lowered to 2. | Probed on the running stack 18 Dec 2026 | Consistent with TC-F3-BVA-03 (adding below the minimum is allowed, the line is flagged); REQ-03 wording should say that the product page raises the quantity. |
| O-2 | Guest checkout defaults to "Register Account" and demands a password; the guest option must be chosen explicitly. | Checkout page form (radio `input-register` checked, `input-guest`) | Default behaviour of OpenCart 4.1.0.4; no defect. |
| O-3 | Header search input has no `#search` wrapper in this theme build. | Home page HTML | Cosmetic for automation only; no defect. |

## Skipped or not covered by his tests

Coupon, order-workflow and checkout tests use no TC-IDs because `docs/test-design/ep-bva.md` has no matching cases
(Osama's decision-table and state-model cases are not on main yet). Map them when those documents merge.
