# Defect Register

**Owner:** Osama Rafat Saad · **Version:** 0.1 draft (17 Dec 2026) · **SUT:** OpenCart 4.1.0.4 (Docker test environment, PR #6)

Defect IDs `DEF-nnn`. Severity: Critical / Major / Minor / Trivial. Priority: High / Medium / Low. Status: New, Confirmed, Fixed, Closed, Accepted risk. Evidence comes from our own runs only.

## 1. Register

| ID | Title | Requirement | Test case | Severity | Priority | Status | Found by | Date | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DEF-001 | Coupon is rejected on its end date | REQ-07(b) | TC-F4-DT-12 | Major | High | Confirmed | Osama | 17 Dec 2026 | [DEF-001-endstoday-rejected.png](evidence/DEF-001-endstoday-rejected.png) |

## 2. Defect details

### DEF-001 – Coupon is rejected on its end date

| Field | Value |
| --- | --- |
| Requirement | REQ-07(b): the coupon is valid from the start date to the end date; the team decided on 6 Dec that the end date is **inclusive** (RR-05) |
| Test case | TC-F4-DT-12 (rule R1, end date = today) |
| Environment | Docker test environment, OpenCart 4.1.0.4, Chromium, reset to baseline, 17 Dec 2026 about 19:40 (Cairo) |
| Test data | Coupon `TESTENDSTODAY` (10 %, ends 17/12/2026); product *CSC411 Plain Taxable Item* (sub-total 100.00); guest shopper |

**Steps to reproduce**

1. Open `http://localhost:8080/` and search `csc411`.
2. Add *CSC411 Plain Taxable Item* to the cart and open the Shopping Cart.
3. Open "Use Coupon Code", enter `TESTENDSTODAY` and press **Apply Coupon**.

**Expected result:** The coupon is accepted on its end date and the discount (-10.00) appears in the totals.

**Actual result:** The warning "Coupon is either invalid, expired or reached its usage limit!" appears and no discount is applied. In the same cart, `TEST10P` was accepted, so the cart and the coupon feature work.

**Severity reasoning:** Major. A customer cannot use a valid coupon on its last day. There is no data loss and the feature works on other days.

**Notes:** Confirms the Docker README note (reproduced 15 Dec by the environment owner). The code appears to stop the coupon at 00:00 at the start of the end date (RR-05). Root cause analysis is planned (step 21).

## 3. Candidates to verify (not yet reproduced by us, so not in the register)

| Source | Candidate | How to check |
| --- | --- | --- |
| RR-08 | The admin can set any order status (for example Complete → Pending) | Run the invalid-transition cases TC-F6-ST-07 onwards |
| SA-04, SA-05 | Silent `json_encode` failures found by PHPStan | Needs a component test (Moustafa) |

Candidates move to the register only after a run of ours produces evidence.
