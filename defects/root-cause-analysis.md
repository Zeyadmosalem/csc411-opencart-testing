# Root cause analysis

**Owner:** Moustafa · **Spec:** part F, root causes of up to three serious defects · **SUT:** OpenCart 4.1.0.4 · **Method:** reproduce with an automated test, trace the code path, ask "why" until the cause is in the code or the requirements, propose a fix, confirm it.

Both Major defects found so far are analysed. The defect register (owner Osama) keeps one row per defect; this file holds the investigation behind the "root cause" of each.

## DEF-001 – a coupon is rejected on its own end date

| | |
| --- | --- |
| Requirement | REQ-07(b): valid from the start date to the end date; team decision 6 Dec: the end date is **inclusive** (review finding RR-05) |
| Found by | Osama, manual decision-table case TC-F4-DT-12 (17 Dec); first noticed while seeding (`TESTENDSTODAY`, 15 Dec) |
| Automated reproduction | Component test TC-F4-CT-15 (`known-defect` group); ATDD case TC-F4-ATDD-01 over HTTP |
| Location | `catalog/model/marketing/coupon.php`, line 29, in `Coupon::getCoupon()` |

**Why does the shop reject a coupon on its last day?**

1. *Why is the coupon rejected?* `getCoupon()` returns an empty array, so the cart shows "Coupon is either invalid, expired or reached its usage limit!".
2. *Why does `getCoupon()` reject it?* Its first condition fails: `strtotime($coupon_info['date_end']) > strtotime(date('Y-m-d H:i:s'))`.
3. *Why is that false on the end date?* `date_end` is a MySQL `DATE` (`2026-12-18`). `strtotime('2026-12-18')` is **00:00:00 at the start** of that day, while "now" is some time later the same day. So "end > now" is false from the first second of the end date.
4. *Why does the code compare that way?* It treats the end date as a **moment** (a timestamp) instead of a **calendar day**. The start date has the mirror-image problem (`start < now`), which only happens to be harmless: 00:00 on the start day is before any moment of that day.

**Root cause:** a type mismatch in the date check. A date-only value is compared as a timestamp, which makes the end date exclusive. The requirement (and what a shop owner means by "End date: 18 Dec") is an inclusive calendar day. Category: logic / data type.

**Why the tests did not catch it earlier:** `getCoupon()` had **100 % statement and branch coverage** from the black-box tests before any fix (`coverage/README.md`). Every branch of the date check ran, but no other component test than TC-F4-CT-15 (kept out of that run as a known defect) used the one value where the branch goes the wrong way, which is the end day itself. Testing the boundary value found it, not coverage: the end date was first noticed while seeding, then confirmed by the manual case TC-F4-DT-12; TC-F4-BVA-06 now checks the same boundary automatically.

**Fix:** compare calendar days. `src/Coupon/CouponDateWindow.php` was written test-first (four red-green-refactor cycles, `tests/tdd/`) to state the rule: not before the start day, not after the end day, `0000-00-00` = no limit. `patches/DEF-001-coupon-end-date.patch` applies the same rule to OpenCart:

```php
// before
($coupon_info['date_end'] == '0000-00-00' || strtotime($coupon_info['date_end']) > strtotime(date('Y-m-d H:i:s')))
// after
($coupon_info['date_end'] == '0000-00-00' || $coupon_info['date_end'] >= date('Y-m-d'))
```

**Confirmation and regression** (`scripts/confirm-def-001.sh`, log `test-results/confirmation/DEF-001-confirmation.txt`): with the patch, TC-F4-CT-15 passes. Over HTTP, ATDD-01 (last day) and ATDD-02 (first day) are accepted, ATDD-03 (day after the end) is rejected and ATDD-04 (no dates) is accepted. All 80 PHPUnit tests still pass (at fc1f40a), and the other coupon rules (future, disabled, used up, login, minimum total) give the same answers as before. The released 4.1.0.4 is unchanged, so the defect stays open in the SUT. The patch is the proposed fix.

## DEF-002 – the admin can move an order to any status

| | |
| --- | --- |
| Requirement | REQ-13 and the team's state model (`docs/test-design/state-model.md`): Pending → Processing → Shipped → Complete; Canceled from Pending, Processing or Shipped; Complete and Canceled are final. Review finding RR-08 |
| Found by | Osama, manual state-transition cases TC-F6-ST-07 … 20 (all 14 invalid transitions accepted, 17 Dec) |
| Automated reproduction | Integration test TC-F6-IT-08 (`known-defect` group): Canceled → Processing is accepted |
| Location | `catalog/controller/api/order.php`, `addHistory()` (lines 679–711), and `catalog/model/checkout/order.php`, `addHistory()` (lines 789–1012) |

1. *Why is a forbidden change saved?* The admin order page sends the new status to the catalog API `api/order.addHistory`, which checks only that the **order exists** (`if (!$order_info)`) and then calls the model.
2. *Why does the model accept it?* `Order::addHistory()` has no list of allowed transitions. It compares the old and new status only against two configurable **status groups**, `config_processing_status` and `config_complete_status`, to decide side effects: take stock, restock, record or remove coupon use. Then it always writes the new status and a history row.
3. *Why is there no list?* In OpenCart an order status is a free label that shop owners create in the admin (14 statuses in the base install, e.g. Refunded, Voided). Allowed transitions were never part of the product; the requirement only listed a "normal flow" (RR-08).
4. *Why does it matter?* The side effects follow the groups, not the meaning. Canceled → Processing moves the order back into the processing group, so the stock is **taken again** (5 → 4 in Osama's run). Complete → Pending re-opens a finished order. Reports and stock can be corrupted by one wrong click.

**Root cause:** a missing rule, in both the requirements and the code. There is no state-transition table, and the only checks are status-group membership for side effects. Category: requirement gap (design).

**Proposed fix:** add an allowed-transition table, e.g. a setting `config_order_status_transition` keyed by status id. Check it in `api/order.addHistory()` before calling the model, and return `error_status` for a forbidden change. Keep an `override` for administrators, as OpenCart already does for fraud checks. TC-F6-IT-08 and TC-F6-ST-07 … 20 are the confirmation tests. The test lead recorded DEF-002 as an **accepted risk** (R-07, decision D1) on 19 Dec 2026, so this fix is a proposal only.

## Investigated and not a defect

**SA-08** (static analysis): in `getCoupon()` the inner `continue` lists a product twice when it is in two eligible categories. White-box test TC-F4-WB-02 shows the shopper is still discounted once (12.00, not 24.00), because the order total checks eligibility with `in_array()`. It is a code smell, not a defect, so it is not in the register.
