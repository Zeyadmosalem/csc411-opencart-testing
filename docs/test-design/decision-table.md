# Decision Table – Coupon Validity

**Designer:** Osama Rafat Saad · **Version:** 1.4 (19 Dec 2026) · **Basis:** Requirements v1.1, REQ-07 and REQ-08 (black-box: expected results come from the requirements, not from the code)

Test case ID format: `TC-F4-DT-<nn>`. Every row in section 5 becomes one parameterized automated case.

![Decision table](decision-table.png)

Diagram file is added by the test-catalogue branch.

---

## 1. Conditions and actions

| ID | Condition (REQ-07) | True (T) when | Always true when |
| --- | --- | --- | --- |
| C1 | (a) Code exists and is enabled | The code is found and its status is Enabled | – |
| C2 | (b) Date is valid | start date ≤ today ≤ end date (end date **inclusive**, team decision 6 Dec) | The date is empty (no limit) |
| C3 | (c) Minimum total reached | cart subtotal ≥ coupon minimum total | Minimum total is 0 |
| C4 | (d) Coupon uses left | total uses < "Uses Per Coupon" | Limit is 0 (unlimited) |
| C5 | (e) Customer uses left | this customer's uses < "Uses Per Customer" | Limit is 0 (unlimited) |
| C6 | (f) Login rule met | The customer is logged in | "Customer Login" is not required |
| C7 | (g) Eligible product in cart | The cart holds at least one product from the coupon's products or categories (including subcategories) | The coupon has no product or category restriction |

| ID | Action |
| --- | --- |
| A1 | Coupon accepted; discount shown in the cart totals (REQ-08) |
| A2 | Coupon rejected with an error; cart totals unchanged |

## 2. Collapsed decision table

T = true, F = false, – = does not matter. Seven conditions give 2^7 = 128 full rules (appendix). One false condition is enough to reject, so they collapse to 8.

| | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **C1 Exists and enabled** | T | F | T | T | T | T | T | T |
| **C2 Date valid** | T | – | F | T | T | T | T | T |
| **C3 Minimum total reached** | T | – | – | F | T | T | T | T |
| **C4 Coupon uses left** | T | – | – | – | F | T | T | T |
| **C5 Customer uses left** | T | – | – | – | – | F | T | T |
| **C6 Login rule met** | T | – | – | – | – | – | F | T |
| **C7 Eligible product** | T | – | – | – | – | – | – | F |
| **A1 Accept** | X | | | | | | | |
| **A2 Reject** | | X | X | X | X | X | X | X |
| *Full rules covered* | 1 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |

**Check:** 1 + 64 + 32 + 16 + 8 + 4 + 2 + 1 = 128, so every full rule is covered exactly once.

**Impossible combinations:** C5 = F with C6 = F cannot happen. C6 = F means the shopper is a guest, and a guest has no customer account whose uses can reach the limit. This removes 32 of the 128 full rules, leaving 96 feasible. They are marked in the appendix.

## 3. How the rules are tested

In each rejection test **only one condition is false and all the others are true**. If two were false, the coupon could be rejected for the wrong reason and hide a defect in the condition being tested.

## 4. Test data

Mapping of each DT case to the seeded coupon and cart used in the run. Source: `docs/test-design/test-case-catalogue.md` on `osama/test-catalogue-defects` (rows TC-F4-DT-01 to 14). "–" means the catalogue does not record the cart for that case.

| DT case | Seeded coupon | Cart | Expected discount |
| --- | --- | --- | --- |
| TC-F4-DT-01 | TEST10P | 175.00 (3 products) | 17.50 (10 % of 175.00) |
| TC-F4-DT-02 | TESTNODATES (guest) | 50.00 | 5.00 (10 % of 50.00) |
| TC-F4-DT-03 | NOSUCHCODE (code not seeded) | – | None (rejected) |
| TC-F4-DT-04 | TESTDISABLED | – | None (rejected) |
| TC-F4-DT-05 | TESTFUTURE | – | None (rejected) |
| TC-F4-DT-06 | TESTEXPIRED | – | None (rejected) |
| TC-F4-DT-07 | TESTMIN100 | 50.00 | None (rejected; sub-total below 100.00) |
| TC-F4-DT-08 | TESTUSEDUP | – | None (rejected) |
| TC-F4-DT-09 | TESTONCEPERCUST (customer 1000) | – | None (rejected) |
| TC-F4-DT-10 | TESTLOGIN (guest) | – | None (rejected) |
| TC-F4-DT-11 | TESTPRODUCT | Non-eligible product only | None (rejected) |
| TC-F4-DT-12 | End date = today | – | Accepted (end date inclusive); run result: rejected (DEF-001) |
| TC-F4-DT-13 | TESTCATEGORY | 25.00 (Colour Option Shirt, Red) | 2.50 (10 % of 25.00) |
| TC-F4-DT-14 | TESTPRODUCT | Eligible Plain item + non-eligible Widget | 10.00 (eligible item only), not 15.00 |
| TC-F4-DT-20 | TESTONCEPERCUST (**guest**) | Product 1003 x 1, sub-total 100.00 | 10.00 (10 % of 100.00); accepted, a guest has no uses (test lead decision D2, 19 Dec 2026) |

Run results on the test-catalogue branch: TC-F4-DT-01 to 11 and 13 to 14 pass; TC-F4-DT-12 fails (DEF-001). TC-F4-DT-20 is automated (`tests/system/test_dt_guest_coupon.py`) and passes on the run of 19 Dec 2026 (see section 6).

## 5. Test cases

Each case uses the seeded coupon and cart listed in section 4; the change column describes the condition under test.

| ID | Rule | Change from base | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F4-DT-01 | R1 | None (TEST10P, logged in as customer 1000, cart 175.00) | Accepted; discount 17.50 | All conditions true with every limit set |
| TC-F4-DT-02 | R1 | No dates, minimum total 0, both limits 0, login not required, no restriction; **guest** shopper (TESTNODATES, cart 50.00) | Accepted; discount 5.00 | Empty date and 0 limit mean "no limit" |
| TC-F4-DT-03 | R2 | Enter a code that does not exist | Rejected with error | C1 false: unknown code |
| TC-F4-DT-04 | R2 | Coupon status = Disabled | Rejected with error | C1 false: disabled |
| TC-F4-DT-05 | R3 | Start date = tomorrow | Rejected with error | C2 false: not started (equivalent to TC-F4-BVA-04) |
| TC-F4-DT-06 | R3 | End date = yesterday | Rejected with error | C2 false: expired (equivalent to TC-F4-BVA-07) |
| TC-F4-DT-07 | R4 | Sub-total 50.00 against minimum 100.00 (TESTMIN100) | Rejected with error | C3 false. Not the 99.99 boundary, which is TC-F4-BVA-01 |
| TC-F4-DT-08 | R5 | Uses per coupon already reached by **other** customers (TESTUSEDUP) | Rejected with error | C4 false, C5 still true |
| TC-F4-DT-09 | R6 | This customer (1000) has already used the coupon, limit 1 (TESTONCEPERCUST) | Rejected with error | C5 false, C4 still true |
| TC-F4-DT-10 | R7 | Shopper is a guest (TESTLOGIN) | Rejected with error | C6 false |
| TC-F4-DT-11 | R8 | Cart holds only a non-eligible product (TESTPRODUCT) | Rejected with error | C7 false |
| TC-F4-DT-12 | R1 | End date = **today** | Accepted (discount: see section 4) | End date is inclusive (equivalent to TC-F4-BVA-06). Run result: fails, DEF-001 (see RR-05) |
| TC-F4-DT-13 | R1 | Restriction = category only (TESTCATEGORY); cart = Colour Option Shirt, Red (25.00) | Accepted; discount 2.50 | Subcategories count (REQ-07g) |
| TC-F4-DT-14 | R1 | TESTPRODUCT; cart = eligible Plain item + non-eligible Widget | Accepted; discount 10.00 (eligible item only), not 15.00 | One eligible product is enough; only it is discounted (REQ-08) |
| TC-F4-DT-20 | R1 | **Guest** shopper on a per-customer coupon: TESTONCEPERCUST (1 use per customer, login not required, customer 1000 has used it once); cart = product 1003 x 1 (100.00) | Accepted; discount 10.00 (10 % of 100.00) | C5 is true for a guest: REQ-07(e) counts the uses of "the customer" and a guest has no account, so no uses. Decision D2 of the test lead, 19 Dec 2026. Actual result of the run of 19 Dec 2026 equals this oracle |

Cases marked "equivalent to" are executed once and traced to both IDs.

## 6. Open questions and known risks

| Item | Detail | Action |
| --- | --- | --- |
| RR-05 | The code stops the coupon at 00:00 at the start of its end date | If TC-F4-DT-12 fails when run, log a defect with evidence |
| Guest and "Uses Per Customer" | REQ-07(e) does not say what happens when a **guest** uses a coupon that has a customer limit but does not require login | **Decided by the test lead on 19 Dec 2026 (D2):** the per-customer limit does not apply to a guest (a guest has no uses), so the coupon is accepted. Case TC-F4-DT-20 added and automated. Actual behaviour of OpenCart 4.1.0.4 (run of 19 Dec 2026, own Docker stack): accepted, discount -10.00 on a sub-total of 100.00, so the shop matches the decision. Not a defect. Observation: because a guest cannot be identified, the limit "1 use per customer" cannot stop a guest from using the code again; a shop that needs the limit must set "Customer Login" (TESTLOGIN, TC-F4-DT-10). Residual risk accepted with D2 |
| REQ-08 amounts, free shipping (TC-F4-DT-15 to 19) | Run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead), private Docker stack, evidence `test-results/manual-17/`. Fixed coupon: -20.00 on 100.00; one amount of -20.00 spread over two products (150.00 sub-total); capped at the eligible sub-total when the amount is larger (-100.00; the requirement does not state the cap). Free shipping: the shipping line stays at 5.00 and an offsetting coupon line of -5.00 removes the charge; the expected result of TC-F4-DT-18 reads "the shipping line is offset by the coupon line so the customer pays no shipping" | **Decided by the test lead on 19 Dec 2026 (D6):** the offsetting line counts as removing the shipping charge; TC-F4-DT-18 stays Pass, no defect. With a UK address the fixed Eco Tax on the shipping (2.00) stays after the coupon: registered as **DEF-004** (decision C-1 / D8; Minor, not fixed), `defects/defect-register.md` v1.2 |

## Coverage summary

| Item | Covered |
| --- | --- |
| Collapsed rules | 8 of 8 |
| Conditions tested as the only false condition | 7 of 7 |
| Test cases | 15 (6 accepted, 9 rejected); TC-F4-DT-15 to 19 (REQ-08 amounts) are in the catalogue and were run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead): 5 Pass (section 6) |

## Changelog

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 10 Dec 2026 | First draft: conditions, collapsed table, test cases, invented test data |
| 1.0 | 18 Dec 2026 | Section 4 replaced by a mapping of each DT case to the seeded coupon and cart from the test catalogue run; image link added; "same check" wording changed to "equivalent to"; open guest / "Uses Per Customer" question left open |
| 1.1 | 18 Dec 2026 | Section 5 aligned with section 4 (seeded coupons, carts and discounts from the run) |
| 1.2 | 19 Dec 2026 | Test lead decision D2 (19 Dec 2026): guest on a per-customer coupon is accepted; TC-F4-DT-20 added to sections 4 and 5, automated and run, open question in section 6 closed |
| 1.3 | 19 Dec 2026 | TC-F4-DT-15 to 19 (REQ-08 amounts) run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead): 5 Pass; section 6 records the actual results and a wording decision (free-shipping line) |
| 1.4 | 19 Dec 2026 | Test lead decisions of 19 Dec 2026: the free-shipping line wording of TC-F4-DT-18 is decided (D6, offsetting coupon line accepted, Pass, no defect); the Eco Tax on the shipping is registered as DEF-004 (D8) |

## Appendix – Full decision table (128 rules)

| # | C1 | C2 | C3 | C4 | C5 | C6 | C7 | Result | Collapsed rule | Feasible |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | T | T | T | T | T | T | T | Accept | R1 | Yes |
| 2 | T | T | T | T | T | T | F | Reject | R8 | Yes |
| 3 | T | T | T | T | T | F | T | Reject | R7 | Yes |
| 4 | T | T | T | T | T | F | F | Reject | R7 | Yes |
| 5 | T | T | T | T | F | T | T | Reject | R6 | Yes |
| 6 | T | T | T | T | F | T | F | Reject | R6 | Yes |
| 7 | T | T | T | T | F | F | T | Reject | R6 | No |
| 8 | T | T | T | T | F | F | F | Reject | R6 | No |
| 9 | T | T | T | F | T | T | T | Reject | R5 | Yes |
| 10 | T | T | T | F | T | T | F | Reject | R5 | Yes |
| 11 | T | T | T | F | T | F | T | Reject | R5 | Yes |
| 12 | T | T | T | F | T | F | F | Reject | R5 | Yes |
| 13 | T | T | T | F | F | T | T | Reject | R5 | Yes |
| 14 | T | T | T | F | F | T | F | Reject | R5 | Yes |
| 15 | T | T | T | F | F | F | T | Reject | R5 | No |
| 16 | T | T | T | F | F | F | F | Reject | R5 | No |
| 17 | T | T | F | T | T | T | T | Reject | R4 | Yes |
| 18 | T | T | F | T | T | T | F | Reject | R4 | Yes |
| 19 | T | T | F | T | T | F | T | Reject | R4 | Yes |
| 20 | T | T | F | T | T | F | F | Reject | R4 | Yes |
| 21 | T | T | F | T | F | T | T | Reject | R4 | Yes |
| 22 | T | T | F | T | F | T | F | Reject | R4 | Yes |
| 23 | T | T | F | T | F | F | T | Reject | R4 | No |
| 24 | T | T | F | T | F | F | F | Reject | R4 | No |
| 25 | T | T | F | F | T | T | T | Reject | R4 | Yes |
| 26 | T | T | F | F | T | T | F | Reject | R4 | Yes |
| 27 | T | T | F | F | T | F | T | Reject | R4 | Yes |
| 28 | T | T | F | F | T | F | F | Reject | R4 | Yes |
| 29 | T | T | F | F | F | T | T | Reject | R4 | Yes |
| 30 | T | T | F | F | F | T | F | Reject | R4 | Yes |
| 31 | T | T | F | F | F | F | T | Reject | R4 | No |
| 32 | T | T | F | F | F | F | F | Reject | R4 | No |
| 33 | T | F | T | T | T | T | T | Reject | R3 | Yes |
| 34 | T | F | T | T | T | T | F | Reject | R3 | Yes |
| 35 | T | F | T | T | T | F | T | Reject | R3 | Yes |
| 36 | T | F | T | T | T | F | F | Reject | R3 | Yes |
| 37 | T | F | T | T | F | T | T | Reject | R3 | Yes |
| 38 | T | F | T | T | F | T | F | Reject | R3 | Yes |
| 39 | T | F | T | T | F | F | T | Reject | R3 | No |
| 40 | T | F | T | T | F | F | F | Reject | R3 | No |
| 41 | T | F | T | F | T | T | T | Reject | R3 | Yes |
| 42 | T | F | T | F | T | T | F | Reject | R3 | Yes |
| 43 | T | F | T | F | T | F | T | Reject | R3 | Yes |
| 44 | T | F | T | F | T | F | F | Reject | R3 | Yes |
| 45 | T | F | T | F | F | T | T | Reject | R3 | Yes |
| 46 | T | F | T | F | F | T | F | Reject | R3 | Yes |
| 47 | T | F | T | F | F | F | T | Reject | R3 | No |
| 48 | T | F | T | F | F | F | F | Reject | R3 | No |
| 49 | T | F | F | T | T | T | T | Reject | R3 | Yes |
| 50 | T | F | F | T | T | T | F | Reject | R3 | Yes |
| 51 | T | F | F | T | T | F | T | Reject | R3 | Yes |
| 52 | T | F | F | T | T | F | F | Reject | R3 | Yes |
| 53 | T | F | F | T | F | T | T | Reject | R3 | Yes |
| 54 | T | F | F | T | F | T | F | Reject | R3 | Yes |
| 55 | T | F | F | T | F | F | T | Reject | R3 | No |
| 56 | T | F | F | T | F | F | F | Reject | R3 | No |
| 57 | T | F | F | F | T | T | T | Reject | R3 | Yes |
| 58 | T | F | F | F | T | T | F | Reject | R3 | Yes |
| 59 | T | F | F | F | T | F | T | Reject | R3 | Yes |
| 60 | T | F | F | F | T | F | F | Reject | R3 | Yes |
| 61 | T | F | F | F | F | T | T | Reject | R3 | Yes |
| 62 | T | F | F | F | F | T | F | Reject | R3 | Yes |
| 63 | T | F | F | F | F | F | T | Reject | R3 | No |
| 64 | T | F | F | F | F | F | F | Reject | R3 | No |
| 65 | F | T | T | T | T | T | T | Reject | R2 | Yes |
| 66 | F | T | T | T | T | T | F | Reject | R2 | Yes |
| 67 | F | T | T | T | T | F | T | Reject | R2 | Yes |
| 68 | F | T | T | T | T | F | F | Reject | R2 | Yes |
| 69 | F | T | T | T | F | T | T | Reject | R2 | Yes |
| 70 | F | T | T | T | F | T | F | Reject | R2 | Yes |
| 71 | F | T | T | T | F | F | T | Reject | R2 | No |
| 72 | F | T | T | T | F | F | F | Reject | R2 | No |
| 73 | F | T | T | F | T | T | T | Reject | R2 | Yes |
| 74 | F | T | T | F | T | T | F | Reject | R2 | Yes |
| 75 | F | T | T | F | T | F | T | Reject | R2 | Yes |
| 76 | F | T | T | F | T | F | F | Reject | R2 | Yes |
| 77 | F | T | T | F | F | T | T | Reject | R2 | Yes |
| 78 | F | T | T | F | F | T | F | Reject | R2 | Yes |
| 79 | F | T | T | F | F | F | T | Reject | R2 | No |
| 80 | F | T | T | F | F | F | F | Reject | R2 | No |
| 81 | F | T | F | T | T | T | T | Reject | R2 | Yes |
| 82 | F | T | F | T | T | T | F | Reject | R2 | Yes |
| 83 | F | T | F | T | T | F | T | Reject | R2 | Yes |
| 84 | F | T | F | T | T | F | F | Reject | R2 | Yes |
| 85 | F | T | F | T | F | T | T | Reject | R2 | Yes |
| 86 | F | T | F | T | F | T | F | Reject | R2 | Yes |
| 87 | F | T | F | T | F | F | T | Reject | R2 | No |
| 88 | F | T | F | T | F | F | F | Reject | R2 | No |
| 89 | F | T | F | F | T | T | T | Reject | R2 | Yes |
| 90 | F | T | F | F | T | T | F | Reject | R2 | Yes |
| 91 | F | T | F | F | T | F | T | Reject | R2 | Yes |
| 92 | F | T | F | F | T | F | F | Reject | R2 | Yes |
| 93 | F | T | F | F | F | T | T | Reject | R2 | Yes |
| 94 | F | T | F | F | F | T | F | Reject | R2 | Yes |
| 95 | F | T | F | F | F | F | T | Reject | R2 | No |
| 96 | F | T | F | F | F | F | F | Reject | R2 | No |
| 97 | F | F | T | T | T | T | T | Reject | R2 | Yes |
| 98 | F | F | T | T | T | T | F | Reject | R2 | Yes |
| 99 | F | F | T | T | T | F | T | Reject | R2 | Yes |
| 100 | F | F | T | T | T | F | F | Reject | R2 | Yes |
| 101 | F | F | T | T | F | T | T | Reject | R2 | Yes |
| 102 | F | F | T | T | F | T | F | Reject | R2 | Yes |
| 103 | F | F | T | T | F | F | T | Reject | R2 | No |
| 104 | F | F | T | T | F | F | F | Reject | R2 | No |
| 105 | F | F | T | F | T | T | T | Reject | R2 | Yes |
| 106 | F | F | T | F | T | T | F | Reject | R2 | Yes |
| 107 | F | F | T | F | T | F | T | Reject | R2 | Yes |
| 108 | F | F | T | F | T | F | F | Reject | R2 | Yes |
| 109 | F | F | T | F | F | T | T | Reject | R2 | Yes |
| 110 | F | F | T | F | F | T | F | Reject | R2 | Yes |
| 111 | F | F | T | F | F | F | T | Reject | R2 | No |
| 112 | F | F | T | F | F | F | F | Reject | R2 | No |
| 113 | F | F | F | T | T | T | T | Reject | R2 | Yes |
| 114 | F | F | F | T | T | T | F | Reject | R2 | Yes |
| 115 | F | F | F | T | T | F | T | Reject | R2 | Yes |
| 116 | F | F | F | T | T | F | F | Reject | R2 | Yes |
| 117 | F | F | F | T | F | T | T | Reject | R2 | Yes |
| 118 | F | F | F | T | F | T | F | Reject | R2 | Yes |
| 119 | F | F | F | T | F | F | T | Reject | R2 | No |
| 120 | F | F | F | T | F | F | F | Reject | R2 | No |
| 121 | F | F | F | F | T | T | T | Reject | R2 | Yes |
| 122 | F | F | F | F | T | T | F | Reject | R2 | Yes |
| 123 | F | F | F | F | T | F | T | Reject | R2 | Yes |
| 124 | F | F | F | F | T | F | F | Reject | R2 | Yes |
| 125 | F | F | F | F | F | T | T | Reject | R2 | Yes |
| 126 | F | F | F | F | F | T | F | Reject | R2 | Yes |
| 127 | F | F | F | F | F | F | T | Reject | R2 | No |
| 128 | F | F | F | F | F | F | F | Reject | R2 | No |
