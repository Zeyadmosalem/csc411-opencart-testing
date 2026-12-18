# Test Case Catalogue

**Owner:** Osama Rafat Saad · **Version:** 0.2 draft (18 Dec 2026, re-synced with `ep-bva.md` v1.1, PR #13) · **Sources:** `ep-bva.md` (Zeyad), `decision-table.md` and `state-model.md` (Osama)

One row per test case ID, except that two rows (`TC-F7-BVA-15..20` and `TC-F7-BVA-21..22`) stand for several planned IDs. **Rows** counts lines of the table; **IDs** counts individual test cases (a range row counts once as a row and as its number of IDs). Status: Not run, Pass, Fail, Blocked. A failed case links to its defect in `defects/defect-register.md`. Automated tests use the ID in their name (Section 5 of the team brief).

**Source of truth:** this `.md` file is the source of truth for `test-case-catalogue.xlsx`. The `.xlsx` is not updated by this edit and must be regenerated from the `.md` by Osama.

Not run yet means no execution of ours exists. Two cases carry a note in the expected result: TC-F4-BVA-06 is expected to FAIL (DEF-001, known), and TC-F2-EP-06 is Blocked (no seeded product has a text option with a pattern).

## Summary

| Technique | Rows |
| --- | --- |
| EP | 24 |
| BVA | 52 |
| Decision table | 14 |
| State transition | 24 |

| Feature | Rows |
| --- | --- |
| F1 | 10 |
| F2 | 6 |
| F3 | 7 |
| F4 | 21 |
| F6 | 24 |
| F7 | 30 |
| Catalog | 16 |

| Status | Rows |
| --- | --- |
| Not run | 77 |
| Pass | 21 |
| Fail | 15 |
| Blocked | 1 |

Total rows: 114. Total IDs: 120 (the 114 rows plus 6 more, because `TC-F7-BVA-15..20` stands for 6 IDs and `TC-F7-BVA-21..22` for 2). 112 IDs are fully specified and 8 are still planned (password and e-mail length). Run results exist for 36 rows (21 Pass, 15 Fail), all from the decision table and state model runs of 17 Dec; none of the cases added in this version has been run.

## Catalogue

| ID | Feature | Requirement | Technique | Test | Expected result | Priority | Status | Defect |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-F1-EP-01 | F1 | REQ-01/02 | EP | Search: iphone | iPhone is listed | Medium | Not run | - |
| TC-F1-EP-02 | F1 | REQ-01/02 | EP | Search: macbook air | MacBook Air listed; MacBook and MacBook Pro not listed | Medium | Not run | - |
| TC-F1-EP-03 | F1 | REQ-01/02 | EP | Search: screen, descriptions ticked | Samsung SyncMaster 941BW listed | Medium | Not run | - |
| TC-F1-EP-04 | F1 | REQ-01/02 | EP | Search: product 11 | iPhone listed (model match) | Medium | Not run | - |
| TC-F1-EP-05 | F1 | REQ-01/02 | EP | Search: IPHONE | iPhone listed (case-insensitive) | Medium | Not run | - |
| TC-F1-EP-06 | F1 | REQ-01/02 | EP | Search: zzqx | No-products message | Medium | Not run | - |
| TC-F1-EP-07 | F1 | REQ-01/02 | EP | Search: macbook banana | No-products message (AND mode) | Medium | Not run | - |
| TC-F1-EP-08 | F1 | REQ-01/02 | EP | Search: screen, descriptions not ticked | Samsung SyncMaster 941BW not listed | Medium | Not run | - |
| TC-F1-EP-09 | F1 | REQ-01/02 | EP | Search: whitespace only | No search, no list, no error | Medium | Not run | - |
| TC-F1-EP-10 | F1 | REQ-01/02 | EP | Search: ' OR 1=1 -- | No-products message, no DB error, input escaped | Medium | Not run | - |
| TC-F7-EP-01 | F7 | REQ-09 | EP | Registration e-mail: new.user01@example.com | Account created | Medium | Not run | - |
| TC-F7-EP-02 | F7 | REQ-09 | EP | Registration e-mail: seeded e-mail | Already-registered warning; no account | Medium | Not run | - |
| TC-F7-EP-03 | F7 | REQ-09 | EP | Registration e-mail: new.user.example.com | E-mail error; no account | Medium | Not run | - |
| TC-F7-EP-04 | F7 | REQ-09 | EP | Registration e-mail: newuser@ | E-mail error; no account | Medium | Not run | - |
| TC-F7-EP-05 | F7 | REQ-09 | EP | Registration e-mail: empty | E-mail error; no account | Medium | Not run | - |
| TC-F7-EP-06 | F7 | REQ-09 | EP | Registration e-mail: 97 characters | E-mail error; no account | Medium | Not run | - |
| TC-F7-BVA-01 | F7 | REQ-09 | BVA | First-name length 0 (min-1) | First-name error | Medium | Not run | - |
| TC-F7-BVA-02 | F7 | REQ-09 | BVA | First-name length 1 (min) | Account created | Medium | Not run | - |
| TC-F7-BVA-03 | F7 | REQ-09 | BVA | First-name length 2 (min+1) | Account created | Medium | Not run | - |
| TC-F7-BVA-04 | F7 | REQ-09 | BVA | First-name length 31 (max-1) | Account created | Medium | Not run | - |
| TC-F7-BVA-05 | F7 | REQ-09 | BVA | First-name length 32 (max) | Account created | Medium | Not run | - |
| TC-F7-BVA-06 | F7 | REQ-09 | BVA | First-name length 33 (max+1) | First-name error | Medium | Not run | - |
| TC-F7-BVA-07 | F7 | REQ-09 | BVA | First-name length 0 after trimming (spaces) | First-name error | Medium | Not run | - |
| TC-F7-BVA-08 | F7 | REQ-09 | BVA | First-name length 32 multibyte characters | Account created (characters counted) | Medium | Not run | - |
| TC-F7-BVA-09 | F7 | REQ-09 | BVA | Last-name length 0 (min-1) | Error for 0, 33 and blank; account created otherwise | Medium | Not run | - |
| TC-F7-BVA-10 | F7 | REQ-09 | BVA | Last-name length 1 (min) | Error for 0, 33 and blank; account created otherwise | Medium | Not run | - |
| TC-F7-BVA-11 | F7 | REQ-09 | BVA | Last-name length 2 (min+1) | Error for 0, 33 and blank; account created otherwise | Medium | Not run | - |
| TC-F7-BVA-12 | F7 | REQ-09 | BVA | Last-name length 32 (max) | Error for 0, 33 and blank; account created otherwise | Medium | Not run | - |
| TC-F7-BVA-13 | F7 | REQ-09 | BVA | Last-name length 33 (max+1) | Error for 0, 33 and blank; account created otherwise | Medium | Not run | - |
| TC-F7-BVA-14 | F7 | REQ-09 | BVA | Last-name length 0 after trimming | Error for 0, 33 and blank; account created otherwise | Medium | Not run | - |
| TC-CAT-BVA-01 | Catalog | REQ-14 | BVA | Review text length 24 (min-1) | Text error; review not saved | Low | Not run | - |
| TC-CAT-BVA-02 | Catalog | REQ-14 | BVA | Review text length 25 (min) | Thank-you message | Low | Not run | - |
| TC-CAT-BVA-03 | Catalog | REQ-14 | BVA | Review text length 26 (min+1) | Accepted | Low | Not run | - |
| TC-CAT-BVA-04 | Catalog | REQ-14 | BVA | Review text length 999 (max-1) | Accepted | Low | Not run | - |
| TC-CAT-BVA-05 | Catalog | REQ-14 | BVA | Review text length 1000 (max) | Accepted | Low | Not run | - |
| TC-CAT-BVA-06 | Catalog | REQ-14 | BVA | Review text length 1001 (max+1) | Text error; review not saved | Low | Not run | - |
| TC-CAT-BVA-07 | Catalog | REQ-14 | BVA | Review author length 2 | Error below 3 and above 25; accepted otherwise | Low | Not run | - |
| TC-CAT-BVA-08 | Catalog | REQ-14 | BVA | Review author length 3 | Error below 3 and above 25; accepted otherwise | Low | Not run | - |
| TC-CAT-BVA-09 | Catalog | REQ-14 | BVA | Review author length 4 | Error below 3 and above 25; accepted otherwise | Low | Not run | - |
| TC-CAT-BVA-10 | Catalog | REQ-14 | BVA | Review author length 24 | Error below 3 and above 25; accepted otherwise | Low | Not run | - |
| TC-CAT-BVA-11 | Catalog | REQ-14 | BVA | Review author length 25 | Error below 3 and above 25; accepted otherwise | Low | Not run | - |
| TC-CAT-BVA-12 | Catalog | REQ-14 | BVA | Review author length 26 | Error below 3 and above 25; accepted otherwise | Low | Not run | - |
| TC-CAT-BVA-13 | Catalog | REQ-14 | BVA | Review rating 0 (sent in the HTTP request) | Rejected for 0 and 6; accepted for 1 and 5 | Low | Not run | - |
| TC-CAT-BVA-14 | Catalog | REQ-14 | BVA | Review rating 1 (sent in the HTTP request) | Rejected for 0 and 6; accepted for 1 and 5 | Low | Not run | - |
| TC-CAT-BVA-15 | Catalog | REQ-14 | BVA | Review rating 5 (sent in the HTTP request) | Rejected for 0 and 6; accepted for 1 and 5 | Low | Not run | - |
| TC-CAT-BVA-16 | Catalog | REQ-14 | BVA | Review rating 6 (sent in the HTTP request) | Rejected for 0 and 6; accepted for 1 and 5 | Low | Not run | - |
| TC-F7-BVA-15..20 | F7 | REQ-09 | BVA (planned) | Password length 5, 6, 7, 39, 40, 41 | Error for 5 and 41; accepted otherwise | Medium | Not run | - |
| TC-F7-BVA-21..22 | F7 | REQ-09 | BVA (planned) | E-mail length 96 and 97 | Accepted at 96; error at 97 | Medium | Not run | - |
| TC-F7-BVA-23 | F7 | REQ-10 | BVA | Lockout: 4 failed logins (limit - 1), then the correct password (customer 1002) | Login succeeds; account page shown | High | Not run | - |
| TC-F7-BVA-24 | F7 | REQ-10 | BVA | Lockout: 5 failed logins (limit), then the correct password | Login refused with a warning; not signed in | High | Not run | - |
| TC-F7-BVA-25 | F7 | REQ-10 | BVA | Lockout: 6 failed logins (limit + 1), then the correct password | Login refused with a warning; not signed in | High | Not run | - |
| TC-F7-BVA-26 | F7 | REQ-10 | BVA | Lockout: 5 failures, last failure set to 59 minutes ago, then the correct password | Refused | High | Not run | - |
| TC-F7-BVA-27 | F7 | REQ-10 | BVA | Lockout: 5 failures, last failure set to 60 minutes ago, then the correct password | Allowed per the code reading (RR-10); the instant is not settled by the requirement, so a different result is an ambiguity to report | High | Not run | - |
| TC-F7-BVA-28 | F7 | REQ-10 | BVA | Lockout: 5 failures, last failure set to 61 minutes ago, then the correct password | Login succeeds | High | Not run | - |
| TC-F7-EP-07 | F7 | REQ-10 | EP | Lockout counter cleared: 4 wrong, 1 correct, 4 wrong, then the correct password | Final login succeeds (counter restarted at the success) | High | Not run | - |
| TC-F7-EP-08 | F7 | REQ-10 | EP | Lockout is per e-mail: lock customer 1002, then log in as customer 1000 with the correct password | Customer 1000 logs in normally | High | Not run | - |
| TC-F2-EP-01 | F2 | REQ-04 | EP | Product 1002 (CSC411 Colour Option Shirt), required option left at "--- Please Select ---", Add to Cart | Not added; field-level error names the option; cart count unchanged | Medium | Not run | - |
| TC-F2-EP-02 | F2 | REQ-04 | EP | Add request for product 1002 with no option parameter (HTTP only) | Not added; option error for the required option; cart unchanged | Medium | Not run | - |
| TC-F2-EP-03 | F2 | REQ-04 | EP | Product 1002, choose Red, Add to Cart | Added; cart line shows option Red; 25.00 | Medium | Not run | - |
| TC-F2-EP-04 | F2 | REQ-04 | EP | Product 1002, choose Blue, Add to Cart | Added; cart line shows option Blue | Medium | Not run | - |
| TC-F2-EP-05 | F2 | REQ-04 | EP | Add request with an option value id that does not belong to product 1002 (HTTP only, exploratory) | Expected: not added. Behaviour not documented in the repo (beyond REQ-04): record the actual result, raise a finding if it is added | Medium | Not run | - |
| TC-F2-EP-06 | F2 | REQ-04 | EP | Text option with a validation pattern: one matching and one non-matching value | Matching added; non-matching not added with an error on that option | Medium | Blocked: needs seeded product | - |
| TC-F3-BVA-01 | F3 | REQ-03/05/06 | BVA | Below 0: product 1001 (CSC411 Minimum Three Pack) in cart, set quantity -1 (sent directly in the HTTP request if the form blocks it) | No negative quantity or negative line total, sub-total does not drop; line rejected unchanged or treated as 0 and removed. Actual behaviour unknown (RR-04, SA-09); record what happens | High | Not run | - |
| TC-F3-BVA-02 | F3 | REQ-03/05/06 | BVA | Zero: product 1001 in cart, set quantity 0 | Line removed; totals recalculated; if it was the only line, redirect to the empty-cart page | High | Not run | - |
| TC-F3-BVA-03 | F3 | REQ-03/05/06 | BVA | Minimum - 1: product 1001, quantity 2 | Line stays with the minimum-quantity warning; line total 20.00; every checkout step blocked while below 3 | High | Not run | - |
| TC-F3-BVA-04 | F3 | REQ-03/05/06 | BVA | Minimum: product 1001, quantity 3 | No warning; line total 30.00; checkout can proceed | High | Not run | - |
| TC-F3-BVA-05 | F3 | REQ-03/05/06 | BVA | Minimum + 1: product 1001, quantity 4 | No warning; line total 40.00; sub-total 40.00 | High | Not run | - |
| TC-F3-BVA-06 | F3 | REQ-06 | BVA | Stock + 1: product 1000 (CSC411 Limited Stock Widget, stock 5), quantity 6 | Line flagged out of stock; every checkout step blocked while "Stock Checkout" is off | High | Not run | - |
| TC-F3-BVA-07 | F3 | REQ-06 | BVA | Stock: product 1000, quantity 5 | Not flagged; checkout can proceed; line total 250.00 | High | Not run | - |
| TC-F4-BVA-01 | F4 | REQ-07c | BVA | Just below: cart product 1003 x 1 (sub-total 100.00), minimum total of TESTMIN100 set to 100.01 by SQL; apply TESTMIN100 | Rejected (generic invalid/expired message, RR-07); no discount line | High | Not run | - |
| TC-F4-BVA-02 | F4 | REQ-07c | BVA | Exactly on: sub-total 100.00, minimum 100.00 (as seeded); apply TESTMIN100 | Accepted; discount -10.00 (equality passes, "greater than or equal") | High | Not run | - |
| TC-F4-BVA-03 | F4 | REQ-07c | BVA | Just above: sub-total 100.00, minimum set to 99.99 by SQL; apply TESTMIN100 | Accepted; discount -10.00 | High | Not run | - |
| TC-F4-BVA-04 | F4 | REQ-07b | BVA | Day before start: product 1003 x 1, coupon TESTFUTURE (starts tomorrow) | Rejected | High | Not run | - |
| TC-F4-BVA-05 | F4 | REQ-07b | BVA | Start day: product 1003 x 1, coupon TESTSTARTSTODAY | Accepted; discount -10.00 | High | Not run | - |
| TC-F4-BVA-06 | F4 | REQ-07b | BVA | End day: product 1003 x 1, coupon TESTENDSTODAY | Required: accepted, discount -10.00. Expected to FAIL until DEF-001 is fixed (rejected when reproduced, SA-07) | High | Not run | DEF-001 |
| TC-F4-BVA-07 | F4 | REQ-07b | BVA | Day after end: product 1003 x 1, coupon TESTEXPIRED (ended yesterday) | Rejected | High | Not run | - |
| TC-F4-DT-01 | F4 | REQ-07/08 | Decision table | Rule R1: None (base coupon, logged in, eligible product) [Coupon TEST10P, logged in as customer 1000, cart 175.00 (3 products)] | Accepted; 10% of 175.00 = 17.50 off | High | Pass | - |
| TC-F4-DT-02 | F4 | REQ-07/08 | Decision table | Rule R1: No dates, min total 0, limits 0, no login rule, no restriction; guest [Coupon TESTNODATES, guest, cart 50.00] | Accepted; 5.00 off (10% of 50.00) | High | Pass | - |
| TC-F4-DT-03 | F4 | REQ-07/08 | Decision table | Rule R2: Code does not exist [Code NOSUCHCODE] | Rejected | High | Pass | - |
| TC-F4-DT-04 | F4 | REQ-07/08 | Decision table | Rule R2: Coupon status disabled [Coupon TESTDISABLED] | Rejected | High | Pass | - |
| TC-F4-DT-05 | F4 | REQ-07/08 | Decision table | Rule R3: Start date tomorrow [Coupon TESTFUTURE] | Rejected | High | Pass | - |
| TC-F4-DT-06 | F4 | REQ-07/08 | Decision table | Rule R3: End date yesterday [Coupon TESTEXPIRED] | Rejected | High | Pass | - |
| TC-F4-DT-07 | F4 | REQ-07/08 | Decision table | Rule R4: Sub-total below the minimum total [Coupon TESTMIN100, cart sub-total 50.00 vs minimum 100.00; this is not the 99.99 boundary, which is TC-F4-BVA-01] | Rejected | High | Pass | - |
| TC-F4-DT-08 | F4 | REQ-07/08 | Decision table | Rule R5: Uses per coupon reached by other customers [Coupon TESTUSEDUP] | Rejected | High | Pass | - |
| TC-F4-DT-09 | F4 | REQ-07/08 | Decision table | Rule R6: This customer already used the coupon (limit 1) [Coupon TESTONCEPERCUST, customer 1000] | Rejected | High | Pass | - |
| TC-F4-DT-10 | F4 | REQ-07/08 | Decision table | Rule R7: Login required; guest shopper [Coupon TESTLOGIN, guest] | Rejected | High | Pass | - |
| TC-F4-DT-11 | F4 | REQ-07/08 | Decision table | Rule R8: No eligible product in cart [Coupon TESTPRODUCT, cart has only a non-eligible product] | Rejected | High | Pass | - |
| TC-F4-DT-12 | F4 | REQ-07b | Decision table | Rule R1: End date = today | Accepted (end date inclusive) | High | Fail | DEF-001 |
| TC-F4-DT-13 | F4 | REQ-07/08 | Decision table | Rule R1: Restricted to a category; cart has a product of its subcategory [Coupon TESTCATEGORY, cart has the category product (Colour Option Shirt, Red)] | Accepted; 2.50 off (10% of the 25.00 shirt only) | High | Pass | - |
| TC-F4-DT-14 | F4 | REQ-07/08 | Decision table | Rule R1: Eligible and non-eligible products in cart [Coupon TESTPRODUCT, cart has the eligible Plain item and the non-eligible Widget] | Accepted; only the eligible product discounted (10.00, not 15.00) | High | Pass | - |
| TC-F6-ST-00 | F6 | REQ-12 | State transition | Place an order (start -> Pending) [Done as customer 1000, order 1: stock 5 -> 4, cart emptied, status Pending; coupon history not checked] | Order Pending; stock reduced; coupon use recorded; cart emptied | High | Pass | - |
| TC-F6-ST-01 | F6 | REQ-13 | State transition | Valid: Pending -> Processing | Accepted; history row added; restock/coupon removal only when leaving the processing group | High | Pass | - |
| TC-F6-ST-02 | F6 | REQ-13 | State transition | Valid: Processing -> Shipped | Accepted; history row added; restock/coupon removal only when leaving the processing group | High | Pass | - |
| TC-F6-ST-03 | F6 | REQ-13 | State transition | Valid: Shipped -> Complete | Accepted; history row added; restock/coupon removal only when leaving the processing group | High | Pass | - |
| TC-F6-ST-04 | F6 | REQ-13 | State transition | Valid: Pending -> Canceled | Accepted; history row added; restock/coupon removal only when leaving the processing group | High | Pass | - |
| TC-F6-ST-05 | F6 | REQ-13 | State transition | Valid: Processing -> Canceled | Accepted; history row added; restock/coupon removal only when leaving the processing group | High | Pass | - |
| TC-F6-ST-06 | F6 | REQ-13 | State transition | Valid: Shipped -> Canceled | Accepted; history row added; restock/coupon removal only when leaving the processing group | High | Pass | - |
| TC-F6-ST-07 | F6 | REQ-13 | State transition | Invalid: Pending -> Shipped | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-08 | F6 | REQ-13 | State transition | Invalid: Pending -> Complete | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-09 | F6 | REQ-13 | State transition | Invalid: Processing -> Pending | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-10 | F6 | REQ-13 | State transition | Invalid: Processing -> Complete | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-11 | F6 | REQ-13 | State transition | Invalid: Shipped -> Pending | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-12 | F6 | REQ-13 | State transition | Invalid: Shipped -> Processing | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-13 | F6 | REQ-13 | State transition | Invalid: Complete -> Pending | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-14 | F6 | REQ-13 | State transition | Invalid: Complete -> Processing | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-15 | F6 | REQ-13 | State transition | Invalid: Complete -> Shipped | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-16 | F6 | REQ-13 | State transition | Invalid: Complete -> Canceled | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-17 | F6 | REQ-13 | State transition | Invalid: Canceled -> Pending | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-18 | F6 | REQ-13 | State transition | Invalid: Canceled -> Processing | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-19 | F6 | REQ-13 | State transition | Invalid: Canceled -> Shipped | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-20 | F6 | REQ-13 | State transition | Invalid: Canceled -> Complete | Rejected; status unchanged (code accepts it today, RR-08) | High | Fail | DEF-002 |
| TC-F6-ST-21 | F6 | REQ-13 | State transition (path) | Path Pending -> Processing -> Shipped -> Complete | Three history rows in order | High | Pass | - |
| TC-F6-ST-22 | F6 | REQ-13 | State transition (path) | Path Pending -> Processing -> Canceled | Stock restored; coupon history removed | High | Not run | - |
| TC-F6-ST-23 | F6 | REQ-13 | State transition (path) | Path Shipped -> Canceled on a coupon order | Stock restored; coupon use not counted | High | Not run | - |
