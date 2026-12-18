# Defect Register

**Owner:** Osama Rafat Saad · **Version:** 0.1 draft (17 Dec 2026) · **SUT:** OpenCart 4.1.0.4 (Docker test environment, PR #6)

Defect IDs `DEF-nnn`. Severity: Critical / Major / Minor / Trivial. Priority: High / Medium / Low. Status: New, Confirmed, Fixed, Closed, Accepted risk. Evidence comes from our own runs only.

## 1. Register

| ID | Title | Requirement | Test case | Severity | Priority | Status | Found by | Date | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEF-001 | Coupon is rejected on its end date | REQ-07(b) (SA-07, RR-05) | TC-F4-DT-12; TC-F4-BVA-06 (expected FAIL, not run yet); TC-F4-CT-15 (pending #8) | Major | High | Confirmed | Osama | 17 Dec 2026 | [DEF-001-endstoday-rejected.png](evidence/DEF-001-endstoday-rejected.png) |
| DEF-002 | The admin can move an order to any status; all 14 invalid transitions are accepted | REQ-13 (RR-08) | TC-F6-ST-07 to 20 | Major | Medium | Confirmed | Osama | 17 Dec 2026 | [history page 1](evidence/DEF-002-order1-history-page1.png), [page 2](evidence/DEF-002-order1-history-page2.png), [page 3](evidence/DEF-002-order1-history-page3.png), [Complete to Shipped](evidence/DEF-002-complete-to-shipped-accepted.png) |

## 2. Defect details

### DEF-001 – Coupon is rejected on its end date

| Field | Value |
| --- | --- |
| Requirement | REQ-07(b): the coupon is valid from the start date to the end date; the team decided on 6 Dec that the end date is **inclusive** (RR-05); static analysis finding SA-07 (`catalog/model/marketing/coupon.php:29`) |
| Test cases | TC-F4-DT-12 (rule R1, end date = today; failed on 17 Dec); TC-F4-BVA-06 (end day boundary in `ep-bva.md` v1.1, expected to FAIL, not run yet); TC-F4-CT-15 (automated reproduction, group `known-defect`, pending #8) |
| Environment | Docker test environment, OpenCart 4.1.0.4, Chromium, reset to baseline, 17 Dec 2026 about 19:40 (Cairo) |
| Test data | Coupon `TESTENDSTODAY` (10 %, ends 17/12/2026); product *CSC411 Plain Taxable Item* (sub-total 100.00); guest shopper |

**Steps to reproduce**

1. Open `http://localhost:8080/` and search `csc411`.
2. Add *CSC411 Plain Taxable Item* to the cart and open the Shopping Cart.
3. Open "Use Coupon Code", enter `TESTENDSTODAY` and press **Apply Coupon**.

**Expected result:** The coupon is accepted on its end date and the discount (-10.00) appears in the totals.

**Actual result:** The warning "Coupon is either invalid, expired or reached its usage limit!" appears and no discount is applied. In the same cart, `TEST10P` was accepted, so the cart and the coupon feature work. The screenshot was taken with `TEST10P` already applied (the totals show Coupon TEST10P -10.00 and Total 110.00), so the 100.00 sub-total is the cart before any coupon, and the 110.00 total already includes that earlier coupon; the warning is the answer to `TESTENDSTODAY`.

**Severity reasoning:** Major. A customer cannot use a valid coupon on its last day. There is no data loss and the feature works on other days.

**Notes:** Confirms the Docker README note (reproduced 15 Dec by the environment owner). The code appears to stop the coupon at 00:00 at the start of the end date (SA-07, RR-05). A fix patch exists (`patches/DEF-001-coupon-end-date.patch`, PR #11, pending merge) and was confirmed by hand on 18 Dec (see the confirmation section below); the written root cause analysis is part of PR #12 (pending).

**Sub-total 100.00 versus 101.00:** the rejection run (17 Dec) used *CSC411 Plain Taxable Item* (sub-total 100.00). The confirmation screenshot of 18 Dec shows a different cart: *iPhone* (model `product 11`), sub-total 101.00, discount -10.10. So the two runs did not use the same product, which explains the different amounts. The confirmation therefore shows the fix works for a coupon ending today, but it is not a like-for-like repeat of the rejected cart; to be reconciled by Osama (repeat with *CSC411 Plain Taxable Item*, or state the product in the confirmation table).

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
| TC-F6-ST-16 | Complete > Canceled | accepted, stock 4 > 5 (open question: refunds may make this valid) |
| TC-F6-ST-17 | Canceled > Pending | accepted, stock 5 > 4 |

**Stock check (product 1000, stock 5 before the order):** 4 after the order; 5 after Pending > Canceled (TC-F6-ST-04); 4 after Canceled > Processing; 5 after Processing > Canceled (TC-F6-ST-05); 4 after Canceled > Shipped; 5 after Shipped > Canceled (TC-F6-ST-06); 4 after Canceled > Complete; 5 after Complete > Canceled; 4 after Canceled > Pending. The valid cancellations restore the stock as required; re-opening a canceled order takes it again.

**Severity reasoning:** Major. A staff member can put a completed or shipped order back to Pending, or re-open a canceled order, and the stock changes with it. No data is lost and it needs admin rights, so not Critical. Medium priority because the team may decide it is accepted behaviour (RR-08).

**Notes:** The seven valid transitions (TC-F6-ST-01 to 06 and the path TC-F6-ST-21) all passed. TC-F6-ST-16 depends on the open question to Zeyad (Complete > Canceled for refunds). The coupon use count was not checked in this run.

## 3. Candidates to verify (not yet reproduced by us, so not in the register)

| Source | Candidate | How to check |
| --- | --- | --- |
| SA-04, SA-05 | Silent `json_encode` failures found by PHPStan | Needs a component test (Moustafa) |
| SA-09, RR-04 | `Cart::update()` accepts any integer, including negative quantities, without validation | Run TC-F3-BVA-01 (quantity -1 on product 1001); record what the cart does |
| EX-05 | Searching `%` lists the whole catalogue (wildcard meaning) | Observation, Minor; run TC-F1-EP-10 and decide with the test lead whether it is a defect |
| EX-07 | Add-to-cart request with quantity 0 or `abc` answers "Success" while adding nothing; `-1` lowered an existing line by one (hand-made HTTP request only) | Open question from `docs/exploratory/exploratory-session-01.md`; related to TC-F3-BVA-01; the requirement does not say what quantity is accepted |

Candidates move to the register only after a run of ours produces evidence. The decisions listed as open in the exploratory report and in DEF-002 (accepted risk, guest coupon per customer, stock on cancel) are not taken here; they are for the team.

## DEF-001 - confirmation and regression (18 Dec 2026)

Run by Osama on the Docker environment (OpenCart 4.1.0.4), database freshly reset with scripts\reset-db.ps1. The fix line from patches/DEF-001-coupon-end-date.patch was applied by hand to catalog/model/marketing/coupon.php in the running web container (docker cp, then apachectl graceful). The original file was put back afterwards, so OpenCart 4.1.0.4 is unchanged and the defect stays open in the SUT.

| Check | Result |
| --- | --- |
| TC-F4-DT-12: TESTENDSTODAY on its end date (guest, sub-total 101.00) | Pass: accepted, discount -10.10. Evidence: defects/evidence/DEF-001-confirmation-accepted.png |
| Regression: TESTEXPIRED, TESTFUTURE, TESTDISABLED | Pass: still rejected |
| Regression: TEST10P, TESTNODATES | Pass: still accepted |

Automated confirmation and regression (TC-F4-CT-15, ATDD cases, 80 PHPUnit tests) are in Moustafa's log test-results/confirmation/DEF-001-confirmation.txt.
