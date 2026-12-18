# Equivalence Partitioning and Boundary Value Analysis

**Designer:** Zeyad Mohamed Salem · **Version:** 1.1 (18 Dec 2026) · **Basis:** Requirements v1.1 (black-box: expected results come from the requirements, not from the code)

Test data comes from the OpenCart 4.1.0.4 sample catalogue (e.g. *iPhone*, model `product 11`; *MacBook*, *MacBook Air*, *MacBook Pro*; *Samsung SyncMaster 941BW*, whose description contains "screen" but whose name does not; *Apple Cinema 30"*, minimum quantity 2). Confirm each item in the seeded environment before execution.

Test case ID format: `TC-<feature>-<EP|BVA>-<nn>`. Every row below becomes one parameterized automated case.

---

## 1. EP – Search keyword (REQ-01, REQ-02)

### Partitions

| Partition | Class | Description | Representative value |
| --- | --- | --- | --- |
| EP1-V1 | Valid | One word contained in a product name | `iphone` |
| EP1-V2 | Valid | Several words, all contained in the same product name | `macbook air` |
| EP1-V3 | Valid | Word contained only in a description, "search in descriptions" ticked | `screen` + ☑ |
| EP1-V4 | Valid | Keyword equal to a product's model code | `product 11` |
| EP1-V5 | Valid | Different letter case from the stored name | `IPHONE` |
| EP1-I1 | Invalid (no match) | Words that match no product | `zzqx` |
| EP1-I2 | Invalid (no match) | Several words, not all in the same name (AND mode) | `macbook banana` |
| EP1-I3 | Invalid (no match) | Word only in a description, box **not** ticked | `screen` + ☐ |
| EP1-I4 | Invalid (empty) | Empty or whitespace-only keyword | `""`, `"   "` |
| EP1-I5 | Invalid (special) | Characters with SQL/HTML meaning | `' OR 1=1 --`, `<script>` |

### Test cases

| ID | Partition | Input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F1-EP-01 | EP1-V1 | `iphone` | *iPhone* is listed | Single-word name match |
| TC-F1-EP-02 | EP1-V2 | `macbook air` | *MacBook Air* listed; *MacBook* and *MacBook Pro* not listed | All words must match (AND) |
| TC-F1-EP-03 | EP1-V3 | `screen`, descriptions ☑ | *Samsung SyncMaster 941BW* listed | Description search on |
| TC-F1-EP-04 | EP1-V4 | `product 11` | *iPhone* listed | Exact model match |
| TC-F1-EP-05 | EP1-V5 | `IPHONE` | *iPhone* listed | Search is case-insensitive |
| TC-F1-EP-06 | EP1-I1 | `zzqx` | "There is no product that matches the search criteria." | No match |
| TC-F1-EP-07 | EP1-I2 | `macbook banana` | No products message | AND mode: one word unmatched |
| TC-F1-EP-08 | EP1-I3 | `screen`, descriptions ☐ | *Samsung SyncMaster 941BW* **not** listed | Description search off |
| TC-F1-EP-09 | EP1-I4 | `"   "` | No search performed, no product list, no error | Empty keyword (REQ-02) |
| TC-F1-EP-10 | EP1-I5 | `' OR 1=1 --` | No products message, no database error, input shown escaped | Input treated as text |

---

## 2. EP – Registration e-mail (REQ-09)

| Partition | Class | Description | Representative value |
| --- | --- | --- | --- |
| EP2-V1 | Valid | Well-formed, not yet registered, ≤ 96 chars | `new.user01@example.com` |
| EP2-I1 | Invalid | Well-formed but already registered | e-mail of a seeded customer |
| EP2-I2 | Invalid | Missing `@` | `new.user.example.com` |
| EP2-I3 | Invalid | Missing domain part | `newuser@` |
| EP2-I4 | Invalid | Empty | `""` |
| EP2-I5 | Invalid | Longer than 96 characters | 97-character address |

| ID | Partition | Input | Expected result |
| --- | --- | --- | --- |
| TC-F7-EP-01 | EP2-V1 | `new.user01@example.com` (all other fields valid) | Account created; "Your Account Has Been Created" page |
| TC-F7-EP-02 | EP2-I1 | seeded e-mail | Warning "E-Mail Address is already registered"; no account |
| TC-F7-EP-03 | EP2-I2 | `new.user.example.com` | E-mail field error; no account |
| TC-F7-EP-04 | EP2-I3 | `newuser@` | E-mail field error; no account |
| TC-F7-EP-05 | EP2-I4 | empty | E-mail field error; no account |
| TC-F7-EP-06 | EP2-I5 | 97 characters | E-mail field error; no account |

---

## 3. BVA – Registration first name length (REQ-09: 1–32 characters, spaces at the ends not counted)

| ID | Length | Input | Expected result |
| --- | --- | --- | --- |
| TC-F7-BVA-01 | 0 (min − 1) | `""` | First-name error; no account |
| TC-F7-BVA-02 | 1 (min) | `A` | Account created |
| TC-F7-BVA-03 | 2 (min + 1) | `Al` | Account created |
| TC-F7-BVA-04 | 31 (max − 1) | 31 × `a` | Account created |
| TC-F7-BVA-05 | 32 (max) | 32 × `a` | Account created |
| TC-F7-BVA-06 | 33 (max + 1) | 33 × `a` | First-name error; no account |
| TC-F7-BVA-07 | 0 after trimming | `"   "` | First-name error; no account |
| TC-F7-BVA-08 | 32 multibyte | 32 × `ز` | Account created (characters, not bytes, are counted) |

The same six boundaries are run for **last name** (TC-F7-BVA-09 … 14) by parameterization.

## 4. BVA – Review text length (REQ-14: 25–1000 characters)

Author `Tester` and rating 5 stay valid; only the text changes.

| ID | Length | Expected result |
| --- | --- | --- |
| TC-CAT-BVA-01 | 24 (min − 1) | Text error; review not saved |
| TC-CAT-BVA-02 | 25 (min) | "Thank you for your review" message |
| TC-CAT-BVA-03 | 26 (min + 1) | Accepted |
| TC-CAT-BVA-04 | 999 (max − 1) | Accepted |
| TC-CAT-BVA-05 | 1000 (max) | Accepted |
| TC-CAT-BVA-06 | 1001 (max + 1) | Text error; review not saved |

Extra bounded inputs in REQ-14, same technique: author 2/3/4/24/25/26 characters (TC-CAT-BVA-07 … 12); rating 0/1/5/6 sent directly in the HTTP request, since the form only offers 1–5 (TC-CAT-BVA-13 … 16).

## 5. BVA – Cart quantity (REQ-03, REQ-05, REQ-06; covers RR-04 and SA-09)

**Change from v1.0:** the v1.0 plan used *Apple Cinema 30"* (minimum 2). That product carries many required options in the sample data (assumed, not checked here), which would mix REQ-04 into a quantity test, and its stock is not documented. The seeded products in `docker/README.md` have known values, so v1.1 uses them: product **1001** *CSC411 Minimum Three Pack* (10.00, stock 100, **minimum 3**) for the minimum boundary and product **1000** *CSC411 Limited Stock Widget* (50.00, **stock 5**) for the stock boundary. Customer is a guest or 1000. Quantity is changed on the cart page (edit), except where stated.

| ID | Boundary | Input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F3-BVA-01 | Below 0 | Product 1001 in cart, set quantity to `-1` (cart update, sent directly in the HTTP request if the form blocks it) | The cart is never left with a negative quantity or a negative line total, and the subtotal does not drop. Accepted outcomes: input rejected with the line unchanged, or the line treated as 0 and removed. **Actual behaviour unknown**: the source stores the value as given (RR-04, SA-09), so this may be a defect; record what happens | RR-04 leaves "rejected or treated as 0" open; the oracle is the invariant (no negative totals) |
| TC-F3-BVA-02 | 0 | Product 1001 in cart, set quantity to `0` | Line is removed; all totals recalculated without it; if it was the only line, the cart redirects to the empty-cart page | REQ-05 (0 removes the line) |
| TC-F3-BVA-03 | Minimum − 1 (2) | Product 1001, quantity `2` | Line stays in the cart (adding below minimum is allowed) with the minimum-quantity warning on that line; line total 20.00; every checkout step is blocked while it is below 3 | REQ-03 (v1.1; RR-01) |
| TC-F3-BVA-04 | Minimum (3) | Product 1001, quantity `3` | No minimum warning; line total 30.00; checkout can proceed | REQ-03 |
| TC-F3-BVA-05 | Minimum + 1 (4) | Product 1001, quantity `4` | No warning; line total 40.00; subtotal 40.00 | REQ-03, REQ-05 (recalculation) |
| TC-F3-BVA-06 | Stock + 1 (6) | Product 1000, quantity `6` (stock 5) | Line flagged as out of stock; every checkout step blocked while "Stock Checkout" is off (default) | REQ-06; docker/README.md confirms 6 flags the line |
| TC-F3-BVA-07 | Stock (5) | Product 1000, quantity `5` | Not flagged; checkout can proceed; line total 250.00. New in v1.1 | Upper valid boundary, pair of -06 |

Not repeated: quantity 1 (min of REQ-03's "≥ 1") is covered by the add-to-cart tests of F2, and *Apple Cinema 30"* is not used in v1.1.

## 6. BVA – Coupon minimum total (REQ-07c; shared with Osama's decision table)

Coupon `TESTMIN100` (10 %, minimum total 100.00). REQ-07c compares the **subtotal before tax, shipping and other discounts** (RR-06), so the cart is product **1003** *CSC411 Plain Taxable Item* x 1: subtotal 100.00 although the shop shows 122.00 with tax. The seed has no products priced 99.99 or 100.01, so the boundary is moved to the other side of the comparison: the cart stays at 100.00 and the coupon's minimum total is set by an SQL update before each run (reset the DB afterwards). The inequality tested (subtotal ≥ minimum) is the same.

| ID | Boundary (subtotal − minimum) | Input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F4-BVA-01 | Just below (−0.01): subtotal 100.00, minimum set to 100.01 | Apply `TESTMIN100` | Rejected (generic "invalid, expired or reached its usage limit" message, RR-07); no discount line | REQ-07c; equals subtotal 99.99 vs minimum 100.00 |
| TC-F4-BVA-02 | Exactly on (0): subtotal 100.00, minimum 100.00 (as seeded) | Apply `TESTMIN100` | Accepted; discount −10.00 | REQ-07c uses "≥", so equality passes |
| TC-F4-BVA-03 | Just above (+0.01): subtotal 100.00, minimum set to 99.99 | Apply `TESTMIN100` | Accepted; discount −10.00 | REQ-07c |

Data gap: if the team prefers real prices 99.99 and 100.01, two products must be added to `02-seed.sql`. Whether the code compares the minimum with `>=` or `>` is not documented in the repo; case -02 checks it.

## 7. BVA – Coupon start and end dates (REQ-07b; defect DEF-001 = RR-05 / SA-07)

REQ-07b: accepted when today is on or after the start date and **on or before the end date** (end date inclusive, team decision 6 Dec 2026). The seed sets dates relative to the day of the reset (UTC), so each coupon sits exactly on one boundary. Cart: product 1003 x 1 (no minimum total on these coupons). Run on the same UTC day as the reset, and not in the last minutes before midnight UTC.

| ID | Boundary | Coupon / input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F4-BVA-04 | Day before start | `TESTFUTURE` (starts tomorrow) | Rejected | REQ-07b; today is start − 1 day |
| TC-F4-BVA-05 | Start day | `TESTSTARTSTODAY` (starts today) | Accepted; discount −10.00 (docker/README.md: accepted) | REQ-07b "on or after the start date" |
| TC-F4-BVA-06 | End day | `TESTENDSTODAY` (ends today) | **Required result: accepted, discount −10.00.** Known actual result: rejected (reproduced 15 Dec 2026), so this case is **expected to FAIL** until the defect is fixed | REQ-07b end date inclusive; cause per SA-07: `strtotime(date_end) > now` expires the coupon at 00:00 of its end date |
| TC-F4-BVA-07 | Day after end | `TESTEXPIRED` (ended yesterday) | Rejected | REQ-07b; today is end + 1 day |

Optional companion (not numbered): `TESTNODATES` (empty dates) is accepted, covering "empty date means no limit". It belongs to Osama's decision table.

Note on numbering: the v1.0 table and RR-05 place the date cases at TC-F4-BVA-04 ... 07 and the minimum-total cases at 01 ... 03; v1.1 keeps those IDs.

## 8. EP – Required options on add to cart (REQ-04, feature F2)

Closes the traceability gap for REQ-04. Product **1002** *CSC411 Colour Option Shirt* (25.00) has a required "Select" option with values Red and Blue. After each case, check the cart item count and the cart contents.

| Partition | Class | Description |
| --- | --- | --- |
| EP3-V1 | Valid | Required option chosen with an offered value (Red, Blue) |
| EP3-I1 | Invalid | Required option left at the empty "--- Please Select ---" choice |
| EP3-I2 | Invalid | Required option missing from the request altogether (direct HTTP) |
| EP3-I3 | Invalid | Option value that is not one of the offered values (direct HTTP) |
| EP3-V2 / I4 | Valid / Invalid | Text option with a validation pattern: matching / not matching |

| ID | Partition | Input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F2-EP-01 | EP3-I1 | Product 1002, option left at "--- Please Select ---", click Add to Cart | Not added; a field-level error names the missing option (the option's name); cart count unchanged | REQ-04 |
| TC-F2-EP-02 | EP3-I2 | Add request for product 1002 with no `option` parameter | Not added; the response reports the option error for the required option; cart unchanged | REQ-04; the UI cannot send this, so HTTP only |
| TC-F2-EP-03 | EP3-V1 | Product 1002, choose Red, Add to Cart | Added; success message; cart shows the line with the option "Red"; 25.00 | REQ-04 |
| TC-F2-EP-04 | EP3-V1 | Product 1002, choose Blue, Add to Cart | Added; cart line shows "Blue" | Second valid value, so both options work |
| TC-F2-EP-05 | EP3-I3 | Add request with an option value id that does not belong to the product | **Behaviour not documented in the repo**: REQ-04 only covers a missing option. Expected from the requirement: not added. Record the actual result and raise a finding if the item is added | Robustness check beyond the requirement wording; marked exploratory |
| TC-F2-EP-06 | EP3-V2 / I4 | Text option with a validation pattern: a matching and a non-matching value | Matching value: added. Non-matching: not added, error on that option. **Blocked: no seeded product has a text option with a pattern**, so this needs a seed addition (Moustafa) before it can run | REQ-04, second sentence |

## 9. EP and BVA – Login lockout (REQ-10, feature F7)

Closes the traceability gap for REQ-10 (R-09: tests at 4, 5 and 6 failed attempts and before/after 1 hour). Rule: after 5 failed logins (`config_login_attempts` = 5) for an e-mail address, further logins for that address are refused for 1 hour after the last failed attempt, even with the right password; a successful login before the limit clears the counter.

Setup: customer **1002** `lockout.customer@example.com` (password `Test@1234`) is reserved for these cases. Reset the DB (or clear that e-mail's rows in the login-attempt table) before each case so a lockout never carries over. A wrong attempt means a valid e-mail with a wrong password. The exact lockout message is **not recorded in the repo**; the oracle is "login refused, not signed in, a warning is shown", not the wording. Time shifts are done by editing the last-failure timestamp in the database (R-09); check the table and column names in the seeded database first.

| ID | Boundary | Input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F7-BVA-23 | 4 failures (limit − 1) | 4 wrong attempts, then the correct password | Login succeeds; account page shown | Below the limit the right password works |
| TC-F7-BVA-24 | 5 failures (limit) | 5 wrong attempts, then the correct password | Login refused with a warning; not signed in | REQ-10: "after 5 failed logins ... even with the right password" |
| TC-F7-BVA-25 | 6 failures (limit + 1) | 6 wrong attempts, then the correct password | Login refused with a warning; not signed in | Still locked above the limit |
| TC-F7-BVA-26 | 59 min after the last failure | 5 failures, set last failure to 59 minutes ago, then the correct password | Refused | REQ-10: refused for 1 hour |
| TC-F7-BVA-27 | Exactly 60 min | 5 failures, set last failure to 60 minutes ago, then the correct password | Allowed, by the code reading "locked while last failure < 1 hour ago" (RR-10). The request arrives a moment after the shift, so the true gap is slightly over 1 hour. Requirement wording ("for 1 hour after") does not settle the instant itself, so treat a different result as an ambiguity to report, not as a defect straight away | Boundary of the 1-hour rule |
| TC-F7-BVA-28 | 61 min | 5 failures, set last failure to 61 minutes ago, then the correct password | Login succeeds | REQ-10: lock ends after 1 hour |
| TC-F7-EP-07 | Counter cleared | 4 wrong, 1 correct (success), then 4 wrong, then the correct password | Final login succeeds (the counter restarted at the success, so 4 is below the limit); a total of 8 failures does not lock | REQ-10 last sentence |
| TC-F7-EP-08 | Lock is per e-mail | Lock 1002 with 5 failures, then log in as 1000 `test.customer@example.com` with the correct password | Customer 1000 logs in normally | REQ-10 "for an e-mail address" |

## 10. Additional BVA (still planned if time allows)

| ID range | Input | Boundaries | Requirement | Note |
| --- | --- | --- | --- | --- |
| TC-F7-BVA-15 ... 20 | Password length | 5, 6, 7, 39, 40, 41 | REQ-09 | Default minimum 6 |
| TC-F7-BVA-21 ... 22 | E-mail length | 96, 97 | REQ-09 | Overlaps EP2-I5 |

## Coverage summary

| Technique | Inputs | Partitions / boundaries | Test cases |
| --- | --- | --- | --- |
| EP | 4 (search keyword, registration e-mail, required option, login lockout) | 10 + 6 + 5 partitions, plus counter-clear and per-e-mail lock | 24 (16 from v1.0 + 6 REQ-04 + 2 REQ-10) |
| BVA, v1.0 scope | 2 required (first name, review text) + 2 extra (last name, author) + rating | 6 values each + special cases | 30 (corrected from 26, see changelog) |
| BVA, specified in v1.1 | cart quantity, coupon minimum total, coupon dates, failed-login count and lockout time | 7 + 3 + 4 + 6 | 20 (7 cart quantity, 3 minimum total, 4 dates, 6 lockout) |
| BVA, still planned | password, e-mail length | 8 values | 8 |
| **Total** | | | **82** (74 fully specified, 8 planned) |

Requirement coverage by this file: REQ-01, 02 (EP), REQ-03, 05, 06 (BVA quantity), REQ-04 (EP), REQ-07b/c (BVA), REQ-09 (EP, BVA), REQ-10 (EP, BVA), REQ-14 (BVA). Not covered here (other techniques): REQ-07 decision table, REQ-08, REQ-11 to REQ-13.

Execution notes: expected FAIL on purpose: TC-F4-BVA-06 (known defect). Open or unverified: TC-F3-BVA-01 (actual behaviour unknown), TC-F2-EP-05 (not in the requirements), TC-F7-BVA-27 (instant not defined). Blocked: TC-F2-EP-06 (needs seed data).

## Changelog

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 6 Dec 2026 | First version: EP for search and e-mail, BVA for names and review fields, planned list of extra BVA |
| 1.1 | 18 Dec 2026 | Moved TC-F3-BVA-01 ... 06 (cart quantity) and TC-F4-BVA-01 ... 07 (coupon minimum total and start/end dates, incl. defect DEF-001 = RR-05 / SA-07) from planned to fully specified. Cart quantity now uses seeded products 1001 (minimum 3) and 1000 (stock 5) instead of *Apple Cinema 30"*, with values -1, 0, 2, 3, 4 and 6 in place of -1, 0, 1, 2, 3, stock+1; added TC-F3-BVA-07 (quantity = stock). Added TC-F2-EP-01 ... 06 closing the REQ-04 gap and TC-F7-BVA-23 ... 28, TC-F7-EP-07 ... 08 closing the REQ-10 gap. Corrected the v1.0 BVA count (26 to 30). Summary and counts updated; password and e-mail-length BVA remain planned |
