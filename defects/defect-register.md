# Defect Register

**Owner:** Osama Rafat Saad · **Version:** 1.3 (20 Dec 2026) · **SUT:** OpenCart 4.1.0.4 (Docker test environment, PR #6)

Defect IDs `DEF-nnn`. Severity: Critical / Major / Minor / Trivial. Priority: High / Medium / Low. Status: New, Confirmed, Fixed, Closed, Accepted risk. Evidence comes from our own runs only (manual runs, or automated tests run by our CI). Severity scale: Critical = data loss, security breach or the feature unusable for most users; Major = a requirement broken for normal users, with a workaround or limited reach; Minor = a requirement broken only through an unusual path or with a small effect; Trivial = cosmetic.

## Changelog

| Version | Date | Change |
| --- | --- | --- |
| 0.1 draft | 17 Dec 2026 | DEF-001 and DEF-002 registered with manual evidence |
| 0.1 addendum | 18 Dec 2026 | DEF-001 confirmation and regression on the patched build recorded |
| 1.2 | 19 Dec 2026 | DEF-004 registered (free-shipping coupon leaves the fixed Eco Tax on the shipping for a UK address; test lead decision D8, found by the extra UK test of TC-F4-DT-18 in the run of the 17 cases, 19 Dec 2026); decisions D6 and D7 recorded in section 4 (TC-F4-DT-18 and TC-F5-EP-09 wording: both Pass, no defect); the earlier text "DEF-004 is not used" corrected |
| 1.3 | 20 Dec 2026 | Review round (Moustafa's post-merge review of PR #9): notes that still said "pending #8", "PR #11, pending merge" and "PR #12 (pending)" now say that the component test TC-F4-CT-15, the fix patch and the root cause analysis are on `main` (PR #17, PR #21); the DEF-003 evidence line no longer says that the manual reproduction is open (it was done on 19 Dec 2026, PR #31). No defect, status or severity changed |
| 1.1 | 19 Dec 2026 | Test lead decisions of 19 Dec 2026 recorded (section 4): DEF-002 status Confirmed -> Accepted risk (D1), severity and priority kept; stock on re-open (D3) and Complete -> Canceled (D4) decided; guest coupon per customer (D2) decided and tested (TC-F4-DT-20, accepted, no defect) |
| 1.0 | 18 Dec 2026 | DEF-003 added (found by TC-F2-EP-05, CI run 50365841970); SA-04 and SA-05 recorded as verified false positives; DEF-001 cart note reconciled (both runs and products stated); team decisions listed in section 4; SA-09 candidate updated with the TC-F3-BVA-01 result |

## 1. Register

| ID | Title | Requirement | Test case | Severity | Priority | Status | Found by | Date | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEF-001 | Coupon is rejected on its end date | REQ-07(b) (SA-07, RR-05) | TC-F4-DT-12; TC-F4-BVA-06 (automated, Fail (expected)); TC-F4-CT-15 (PHPUnit, group `known-defect`, on `main`) | Major | High | Confirmed | Osama | 17 Dec 2026 | [DEF-001-endstoday-rejected.png](evidence/DEF-001-endstoday-rejected.png); automated: `tests/system/test_epbva_coupon_dates.py` TC-F4-BVA-06, CI run 50365841970 |
| DEF-002 | The admin can move an order to any status; all 14 invalid transitions are accepted | REQ-13 (RR-08) | TC-F6-ST-07 to 20 | Major | Medium | Accepted risk (decided by the test lead, 19 Dec 2026, D1) | Osama | 17 Dec 2026 | [history page 1](evidence/DEF-002-order1-history-page1.png), [page 2](evidence/DEF-002-order1-history-page2.png), [page 3](evidence/DEF-002-order1-history-page3.png), [Complete to Shipped](evidence/DEF-002-complete-to-shipped-accepted.png) |
| DEF-003 | Add to cart accepts an option value that does not belong to the product | REQ-04 (exploratory case, finding F2-EP-05) | TC-F2-EP-05 (automated, Fail (expected)) | Minor | Medium | Confirmed (automated test 18 Dec 2026; manual reproduction 19 Dec 2026) | Zeyad (automated test) | 18 Dec 2026 | `tests/system/test_epbva_option.py::test_option_unknown_value_id_is_not_added[TC-F2-EP-05]` (strict xfail), GitHub Actions run 50365841970; draft: `docs/test-design/pending-defects-sa04-sa05.md` |
| DEF-004 | A free-shipping coupon leaves the fixed Eco Tax (2.00) on the shipping for a UK delivery address | REQ-08 | TC-F4-DT-18 (extra UK test in the same file; the case itself stays Pass, see section 4 D6) | Minor | Low-Medium | Confirmed (automated test run 19 Dec 2026, evidence `test-results/manual-17/` and the test `test_free_shipping_coupon_with_a_uk_address_removes_price_and_vat_but_not_eco_tax`); not fixed, no patch planned | Claude (AI assistant) for Zeyad (automated test); registered by Zeyad (test lead) | 19 Dec 2026 | `test-results/manual-17/group-1-coupon-fixed-shipping.txt`; `tests/system/test_manual17_coupon_fixed_shipping.py::test_free_shipping_coupon_with_a_uk_address_removes_price_and_vat_but_not_eco_tax`; draft: `docs/test-design/pending-defects-zeyad.md` |

## 2. Defect details

### DEF-001 – Coupon is rejected on its end date

| Field | Value |
| --- | --- |
| Requirement | REQ-07(b): the coupon is valid from the start date to the end date; the team decided on 6 Dec that the end date is **inclusive** (RR-05); static analysis finding SA-07 (`catalog/model/marketing/coupon.php:29`) |
| Test cases | TC-F4-DT-12 (rule R1, end date = today; failed on 17 Dec); TC-F4-BVA-06 (end day boundary in `ep-bva.md` v1.1; automated, Fail (expected) in CI run 50365841970 on 18 Dec 2026: `TESTENDSTODAY` rejected on its end date, strict xfail); TC-F4-CT-15 (automated reproduction, PHPUnit, group `known-defect`, on `main` since PR #17) |
| Environment | Docker test environment, OpenCart 4.1.0.4, Chromium, reset to baseline, 17 Dec 2026 about 19:40 (Cairo) |
| Test data | Coupon `TESTENDSTODAY` (10 %, ends 17/12/2026); product *CSC411 Plain Taxable Item* (sub-total 100.00); guest shopper |

**Steps to reproduce**

1. Open `http://localhost:8080/` and search `csc411`.
2. Add *CSC411 Plain Taxable Item* to the cart and open the Shopping Cart.
3. Open "Use Coupon Code", enter `TESTENDSTODAY` and press **Apply Coupon**.

**Expected result:** The coupon is accepted on its end date and the discount (-10.00) appears in the totals.

**Actual result:** The warning "Coupon is either invalid, expired or reached its usage limit!" appears and no discount is applied. In the same cart, `TEST10P` was accepted, so the cart and the coupon feature work. The screenshot was taken with `TEST10P` already applied (the totals show Coupon TEST10P -10.00 and Total 110.00), so the 100.00 sub-total is the cart before any coupon, and the 110.00 total already includes that earlier coupon; the warning is the answer to `TESTENDSTODAY`.

**Severity reasoning:** Major. A customer cannot use a valid coupon on its last day. There is no data loss and the feature works on other days.

**Notes:** Confirms the Docker README note (reproduced 15 Dec by the environment owner). The code appears to stop the coupon at 00:00 at the start of the end date (SA-07, RR-05). A fix patch exists (`patches/DEF-001-coupon-end-date.patch`, written in PR #11, on `main` since PR #17) and was confirmed by hand on 18 Dec (see the confirmation section below); the written root cause analysis is `defects/root-cause-analysis.md` (PR #12, on `main` since PR #17).

**Sub-total 100.00 versus 101.00 (reconciled, 18 Dec 2026):** three runs exist and they did not use the same cart, so the two sub-totals are not a contradiction. The discount is 10 % of the cart in each run.

| Run | Date | Build | Cart (product, sub-total) | Coupon | Result |
| --- | --- | --- | --- | --- | --- |
| Manual rejection (TC-F4-DT-12) | 17 Dec 2026 | Original OpenCart 4.1.0.4 | *CSC411 Plain Taxable Item* (product 1003), sub-total 100.00, guest | `TESTENDSTODAY` | Rejected: expected discount would be -10.00 |
| Automated (TC-F4-BVA-06) | 18 Dec 2026, CI run 50365841970 | Original OpenCart 4.1.0.4 | Product 1003 x 1, sub-total 100.00, guest | `TESTENDSTODAY` | Rejected (strict xfail holds): the same cart as the 17 Dec run, so the defect reproduces like for like |
| Manual confirmation (TC-F4-DT-12 on the patched build) | 18 Dec 2026 | Fix line from `patches/DEF-001-coupon-end-date.patch` applied by hand in the web container, then removed | *iPhone* (model `product 11`), sub-total 101.00, guest | `TESTENDSTODAY` | Accepted: discount -10.10 (10 % of 101.00) |

So 100.00 is the Plain Taxable Item cart and 101.00 is the iPhone cart; -10.00 and -10.10 are both 10 % of their cart. What is not recorded is a manual run of the patched build with product 1003 (it would show -10.00); the automated confirmation of the fix (TC-F4-CT-15 and the regression set) is in Moustafa's log. That one manual repeat is listed as a human run in the report.

### DEF-002 – Any order status change is accepted, including the 14 invalid ones

| Field | Value |
| --- | --- |
| Requirement | REQ-13 (order status changes, state model `docs/test-design/state-model.md`); requirements-review finding RR-08 |
| Test cases | TC-F6-ST-07 to TC-F6-ST-20 (all 14 invalid transitions) |
| Environment | Docker test environment, OpenCart 4.1.0.4, Chrome, 17 Dec 2026 about 20:55 to 21:05 (Cairo) |
| Test data | Order 1 placed by customer 1000 (cash on delivery, flat rate shipping); product *CSC411 Limited Stock Widget* (stock 5 before the order) |

**Steps to reproduce**

1. Log in to the admin (`http://localhost:8080/admin/`), open Sales > Orders > order 1 (View).
2. In "Add History" choose a status that the state model does not allow from the current status (for example the order is Complete and you choose Shipped).
3. Press **Add History**.

**Expected result:** The change is rejected with an error, the status stays as it was and no history row is added.

**Actual result:** The admin shows "Success: You have modified orders!" and a new history row appears. All 14 invalid transitions were accepted, one after the other on the same order (22 history rows at the end, see the evidence pictures).

| Case | From > to | Result |
| --- | --- | --- |
| TC-F6-ST-15 | Complete > Shipped | accepted |
| TC-F6-ST-11 | Shipped > Pending | accepted |
| TC-F6-ST-08 | Pending > Complete | accepted |
| TC-F6-ST-14 | Complete > Processing | accepted |
| TC-F6-ST-09 | Processing > Pending | accepted |
| TC-F6-ST-07 | Pending > Shipped | accepted |
| TC-F6-ST-12 | Shipped > Processing | accepted |
| TC-F6-ST-10 | Processing > Complete | accepted |
| TC-F6-ST-13 | Complete > Pending | accepted |
| TC-F6-ST-18 | Canceled > Processing | accepted, stock 5 > 4 |
| TC-F6-ST-19 | Canceled > Shipped | accepted, stock 5 > 4 |
| TC-F6-ST-20 | Canceled > Complete | accepted, stock 5 > 4 |
| TC-F6-ST-16 | Complete > Canceled | accepted, stock 4 > 5 (invalid by decision D4; the code accepts it) |
| TC-F6-ST-17 | Canceled > Pending | accepted, stock 5 > 4 |

**Stock check (product 1000, stock 5 before the order):** 4 after the order; 5 after Pending > Canceled (TC-F6-ST-04); 4 after Canceled > Processing; 5 after Processing > Canceled (TC-F6-ST-05); 4 after Canceled > Shipped; 5 after Shipped > Canceled (TC-F6-ST-06); 4 after Canceled > Complete; 5 after Complete > Canceled; 4 after Canceled > Pending. The valid cancellations restore the stock as required; re-opening a canceled order takes it again.

**Status: Accepted risk** (decided by the test lead on 19 Dec 2026, D1). Rationale: standard OpenCart design, admin-only action, no customer-facing exploit. Residual risk: an administrator can put an order in an illogical state, and the stock moves with it (see the stock check above). The defect is documented, not fixed; revisit if the shop ever exposes status changes to non-admins. Severity (Major) and priority (Medium) are kept as recorded.

**Severity reasoning:** Major. A staff member can put a completed or shipped order back to Pending, or re-open a canceled order, and the stock changes with it. No data is lost and it needs admin rights, so not Critical. Medium priority because the team may decide it is accepted behaviour (RR-08).

**Notes:** The seven valid transitions (TC-F6-ST-01 to 06 and the path TC-F6-ST-21) all passed. TC-F6-ST-16 (Complete > Canceled) stays invalid by decision D4 of 19 Dec 2026; that the shop accepts it is covered by this defect. The coupon use count was not checked in this run.

### DEF-003 - Add to cart accepts an option value that does not belong to the product

| Field | Value |
| --- | --- |
| Requirement | REQ-04: a product with a required option is not added until the option is chosen. The case TC-F2-EP-05 is exploratory: REQ-04 covers a missing option, not a wrong one, so the expected result "not added, error on the option" is derived from the rule's intent |
| Test case | TC-F2-EP-05 (HTTP only, the product page cannot send a foreign value id) |
| Environment | Docker test environment, OpenCart 4.1.0.4 (PHP 8.2.37), seeded baseline, fresh guest session, 18 Dec 2026 |
| Test data | Product 1002 *CSC411 Colour Option Shirt* (25.00), required option id 1000, values Red = 1000 and Blue = 1001; the request sends value id 6000, which belongs to no value of this product |

**Steps to reproduce**

1. Start a fresh guest session.
2. Send `POST index.php?route=checkout/cart.add&language=en-gb` with `product_id=1002&quantity=1&option[1000]=6000`.
3. Open the cart page.

**Expected result:** the product is not added and an error is shown for the option (as when the option is left out, TC-F2-EP-02: `{"error":{"option_1000":"Select required!"}}`).

**Actual result:** the answer is `{"success":"Success: You have added ..."}`. The cart shows *CSC411 Colour Option Shirt*, quantity 1, price 25.00, with **no option listed**, and `checkout/checkout` is **not** redirected back to the cart, so checkout is allowed.

**Severity reasoning:** Minor. The customer ends up with an order line that lacks the option the shop needs (colour), so the order cannot be fulfilled as ordered, which breaks REQ-04. But the product page only offers valid values, so it takes a hand-made HTTP request to get there; there is no data loss, no security effect and no wrong price. That puts it below DEF-001 (Major, reachable by any customer in normal use). Priority Medium: the rule is cheap to enforce. The draft by Zeyad proposed "Medium", which is not a level of this scale; the team can raise it to Major if it considers the missing option a fulfilment risk.

**Evidence:** `tests/system/test_epbva_option.py::test_option_unknown_value_id_is_not_added[TC-F2-EP-05]`, marked `xfail(strict=True)`: it passes as an expected failure in GitHub Actions run 50365841970 (18 Dec 2026) and turns into a failure the day the defect is fixed. Draft with the reproduction: `docs/test-design/pending-defects-sa04-sa05.md`. No screenshot from the automated test; the manual reproduction was done on 19 Dec 2026 (last section of this file, PR #31).

**Notes:** Found by Zeyad with the automated test, not by a manual run, so it stayed New until the manual repeat; the manual reproduction of 19 Dec 2026 (section at the end of this file) confirmed it, so the status is now Confirmed. The ID DEF-003 was first reserved for SA-04; both SA-04 and SA-05 are false positives (section 3), so the number DEF-004 was left free at that time; it is used since 19 Dec 2026 for the Eco Tax finding (DEF-004 below).

### DEF-004 - A free-shipping coupon leaves the fixed Eco Tax on the shipping for a UK address

| Field | Value |
| --- | --- |
| Requirement | REQ-08: a free-shipping coupon removes the shipping charge. Decision C-1 of the test lead (19 Dec 2026): the Eco Tax of 2.00 that the shop charges on the shipping counts as part of the shipping charge |
| Test case | TC-F4-DT-18 (the case itself passes on the Egypt address without tax, decision D6); the finding comes from the extra test of the same case with a UK address: `test_free_shipping_coupon_with_a_uk_address_removes_price_and_vat_but_not_eco_tax` in `tests/system/test_manual17_coupon_fixed_shipping.py` |
| Environment | Docker test environment (private compose project, port 8086), OpenCart 4.1.0.4, database reset to the seed baseline, 19 Dec 2026, run by Claude (AI assistant) for Zeyad (test lead) |
| Test data | Coupon `TESTFREESHIP` (free shipping, 0 % discount); product *CSC411 Plain Taxable Item* (product 1003, 100.00, taxable); guest shopper; flat rate shipping 5.00; cash on delivery; delivery and payment address in the United Kingdom (country 222, zone 3563 Lancashire), where the seeded tax rules are VAT (20%) and Eco Tax (-2.00), a fixed rate of 2.00 |

**Steps to reproduce**

1. Start a guest session, add *CSC411 Plain Taxable Item* (x 1) to the cart and apply the coupon `TESTFREESHIP` in the cart (it is accepted; the cart totals do not change until a shipping method is chosen).
2. Open the checkout as a guest with a delivery address and a payment address in the United Kingdom (any UK region, the run used Lancashire).
3. Choose "Flat Shipping Rate" (5.00) and "Cash On Delivery" and read the totals of the confirm step.
4. Repeat steps 1 to 3 in a new session without the coupon and compare the totals.

**Expected result:** the shipping charge is removed in full, so the order costs 8.00 less than without the coupon: the shipping price (5.00), its VAT (1.00) and its Eco Tax (2.00).

**Actual result:** the coupon removes the shipping price and its VAT but not the Eco Tax. Without the coupon: Sub-Total 100.00, Flat Shipping Rate 5.00, Eco Tax 4.00 (2.00 on the goods and 2.00 on the shipping), VAT 21.00, Total 130.00. With the coupon: Sub-Total 100.00, Flat Shipping Rate 5.00, Coupon (TESTFREESHIP) -5.00, Eco Tax 4.00, VAT 20.00, Total 124.00. The order is 6.00 cheaper, not 8.00, and the customer still pays 2.00 on a "free" shipping. Reproduces on every run. Cause as recorded in `docs/test-design/pending-defects-zeyad.md` (the source file is not in this repository and was not re-read here): `extension/opencart/catalog/model/total/coupon.php` reverses only tax rates of type `P` (percentage) for the shipping, not fixed ones (type `F`, like the Eco Tax rate in `docker/db/initdb/01-opencart-base.sql`).

**Severity reasoning:** Minor. A requirement is broken (REQ-08, the shipping is not fully free), but only with an address in a country where the shop applies a fixed tax rate to the shipping tax class, the amount is small (2.00 per order) and nothing else is affected. Priority Low-Medium (set by the test lead; the scale of this register has Low and Medium, so the value lies between them).

**Status: Confirmed** (automated test run of 19 Dec 2026, evidence `test-results/manual-17/group-1-coupon-fixed-shipping.txt` and the test named above; the test asserts the recorded actual saving of 6.00, so it passes today and would fail the day the behaviour changes). **Not fixed, no patch planned** (decision C-1 / D8 of the test lead, 19 Dec 2026). Linked: REQ-08 and TC-F4-DT-18; risk R-01 in `docs/planning/risk-register.md`.

**Notes:** Run by Claude (AI assistant) for Zeyad, not by a team member by hand. The test was kept as a normal passing test (not `xfail`) because it records the actual behaviour; the expected value of 8.00 is the requirement as decided in C-1. The earlier statement that DEF-004 stays unused (draft `docs/test-design/pending-defects-sa04-sa05.md`, register v1.1 note under DEF-003) is superseded: DEF-004 is this defect.

## 3. Candidates (not in the register unless reproduced by us)

| Source | Candidate | How to check |
| --- | --- | --- |
| SA-04, SA-05 | Silent `json_encode` failures found by PHPStan | **Verified false positive (fp-check), 18 Dec 2026. Not a defect, no DEF number.** `Request::clean()` (`system/library/request.php` line 117) runs `htmlspecialchars` without `ENT_SUBSTITUTE` on every GET, POST, cookie and server value, which returns an empty string for invalid UTF-8, so invalid bytes never reach `json_encode()`; the `$json` arrays hold only fixed language strings and tokens, and order custom fields and addresses come from cleaned session data or from the utf8mb4 database. Runtime evidence: raw `%FF%FE` in register, review and guest checkout answered HTTP 200 with the normal field errors, no empty body and no account created. Pinned by `tests/system/test_sa04_sa05_invalid_utf8.py` (both pass in run 50365841970). Residual: the `string\|false` typing gap is real but no input reaches it; hardening (`JSON_THROW_ON_ERROR`) is optional. Source: `docs/test-design/pending-defects-sa04-sa05.md` |
| SA-09, RR-04 | `Cart::update()` accepts any integer, including negative quantities, without validation | Run on 18 Dec 2026 (TC-F3-BVA-01, automated, Pass in run 50365841970): quantity -1 on the cart edit removes the line (treated as 0), no negative quantity or total, so the invariant holds. Not a defect for the edit path; the add-to-cart case EX-07 below stays open |
| EX-05 | Searching `%` lists the whole catalogue (wildcard meaning) | Observation, Minor; run TC-F1-EP-10 and decide with the test lead whether it is a defect |
| EX-07 | Add-to-cart request with quantity 0 or `abc` answers "Success" while adding nothing; `-1` lowered an existing line by one (hand-made HTTP request only) | Open question from `docs/exploratory/exploratory-session-01.md`; related to TC-F3-BVA-01; the requirement does not say what quantity is accepted |

Candidates move to the register only after a run of ours produces evidence.

## 4. Team decisions

| Decision | Question | Related |
| --- | --- | --- |
| D1. DEF-002 accepted risk | **Decided by the test lead, 19 Dec 2026: accepted risk.** Rationale: standard OpenCart design, admin-only action, no customer-facing exploit; residual risk documented; revisit if the shop ever exposes status changes to non-admins. Status Accepted risk, severity kept as recorded | DEF-002, TC-F6-ST-07 to 20 |
| D4. Complete to Canceled | **Decided by the test lead, 19 Dec 2026: stays invalid** per REQ-13 (Canceled only from Pending, Processing, Shipped). That OpenCart allows it is covered by DEF-002 (accepted risk). TC-F6-ST-16 expects "rejected" | TC-F6-ST-16 |
| D3. Stock on cancel and re-open | **Decided by the test lead, 19 Dec 2026: expected behaviour = the stock is subtracted again** when an order returns from Canceled to a processing status. The DEF-002 evidence (5 to 4) shows OpenCart does this, consistent with the decision | DEF-002; TC-F6-ST-17 to 20 |
| D2. Guest coupon per customer | **Decided by the test lead, 19 Dec 2026:** the per-customer limit does not apply to a guest (a guest has no uses); accepted. Case TC-F4-DT-20 run on 19 Dec 2026 (own Docker stack): the shop accepted the coupon and applied -10.00 on a sub-total of 100.00, so it matches the decision. **No defect.** Observation: a guest can reuse a "1 use per customer" coupon without limit; the shop only enforces it with "Customer Login" | TC-F4-DT-20, REQ-07(e) |
| D6. TC-F4-DT-18 wording (free shipping) | **Decided by the test lead, 19 Dec 2026:** the offsetting line "Coupon (TESTFREESHIP) -5.00" counts as removing the shipping charge: the shipping line is offset by the coupon line so the customer pays no shipping. TC-F4-DT-18 stays Pass; **no defect**. The expected result in the catalogue is reworded | TC-F4-DT-18, REQ-08 |
| D7. TC-F5-EP-09 wording (terms not accepted) | **Decided by the test lead, 19 Dec 2026:** a disabled Confirm button with no order created satisfies the requirement: Confirm stays disabled until the terms box is ticked; no order is created. TC-F5-EP-09 stays Pass; **no defect**. The missing message is a usability observation, not a defect; so is the cosmetic raw language key `error_order` returned by the cash-on-delivery confirmation when there is no order | TC-F5-EP-09, REQ-11 |
| D8. Eco Tax on a free shipping (C-1) | **Decided by the test lead, 19 Dec 2026:** the Eco Tax on the shipping counts as part of the shipping charge; registered as **DEF-004** (Minor, Low-Medium, Confirmed by the automated test run of 19 Dec 2026, not fixed, no patch planned) | DEF-004, TC-F4-DT-18, REQ-08 |
| DEF-003 severity | Minor (proposed here) or Major | DEF-003 |
| EX-05, EX-07 | Is `%` listing the whole catalogue, and add-to-cart with quantity 0 or `abc` answering "Success" while adding nothing, a defect or accepted? | EX-05, EX-07 (`docs/exploratory/exploratory-session-01.md`) |
| SA-04, SA-05 hardening | Add `JSON_THROW_ON_ERROR` as a cheap hardening change, or leave as is (not test-visible)? | section 3 |


## DEF-001 - confirmation and regression (18 Dec 2026)

Run by Osama on the Docker environment (OpenCart 4.1.0.4), database freshly reset with scripts\reset-db.ps1. The fix line from patches/DEF-001-coupon-end-date.patch was applied by hand to catalog/model/marketing/coupon.php in the running web container (docker cp, then apachectl graceful). The original file was put back afterwards, so OpenCart 4.1.0.4 is unchanged and the defect stays open in the SUT.

| Check | Result |
| --- | --- |
| TC-F4-DT-12: TESTENDSTODAY on its end date (guest, sub-total 101.00) | Pass: accepted, discount -10.10. Evidence: defects/evidence/DEF-001-confirmation-accepted.png |
| Regression: TESTEXPIRED, TESTFUTURE, TESTDISABLED | Pass: still rejected |
| Regression: TEST10P, TESTNODATES | Pass: still accepted |

Automated confirmation and regression (TC-F4-CT-15, ATDD cases, 80 PHPUnit tests) are in Moustafa's log test-results/confirmation/DEF-001-confirmation.txt.

## DEF-003 - manual reproduction (19 Dec 2026)

Run by Claude (AI assistant) for Osama on the Docker environment (OpenCart 4.1.0.4), fresh guest session, empty cart, from the built-in browser with same-origin HTTP requests (the product page cannot send a foreign value id).

| Step | Result |
| --- | --- |
| `POST index.php?route=checkout/cart.add&language=en-gb` with `product_id=1002`, `quantity=1`, `option[1000]=6000` (value 6000 belongs to no value of this product) | Reproduced: "Success: You have added CSC411 Colour Option Shirt to your shopping cart!" |
| Open the cart | The shirt is in the cart (25.00) although the option value is not one of its values |
| Control: the same request without the option | Error "Select required!"; nothing added |

Result: DEF-003 is reproduced by hand. Status is now Confirmed.
