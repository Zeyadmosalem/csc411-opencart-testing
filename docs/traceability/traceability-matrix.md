# Traceability Matrix

**Owner:** Osama Rafat Saad · **Version:** 0.2 draft (18 Dec 2026, re-synced with `ep-bva.md` v1.1, PR #13) · **Sources:** SUT documentation section 4.2 (REQ-01 to REQ-14), `docs/test-design/test-case-catalogue.md`, `defects/defect-register.md`, PR #8 (component tests, Moustafa)

The matrix links every requirement to the test cases that check it, the result of our own runs and the defects found. "Own run" means a manual run in the Docker test environment on 17 Dec 2026. Automated component tests come from PR #8, which is approved but not merged yet; every item that depends on PR #8 or PR #11 (TDD and the DEF-001 fix) is marked **pending #8** or **pending #11** and is not counted as done. A requirement with no designed test is shown as a gap, not hidden. Designed cases added in v1.1 of `ep-bva.md` are specified but **not run yet**.

**Source of truth:** this `.md` file is the source of truth for `traceability-matrix.xlsx`. The `.xlsx` is not updated by this edit and must be regenerated from the `.md` by Osama.

## 1. Requirement to test case

| REQ | Feature | Requirement (short) | Designed test cases (catalogue) | Automated tests (pending #8) | Own run result | Defects |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-01 | F1 | Search matches name words, tag, model, optional description | TC-F1-EP-01 to 10 (10) | none | Not run | - |
| REQ-02 | F1 | Category limit, "no products" message, empty keyword | TC-F1-EP-01 to 10 (shared with REQ-01) | none | Not run | - |
| REQ-03 | F2 | Minimum quantity warning blocks checkout | TC-F3-BVA-01 to 07 (7, specified, shared; BVA-03 to 05 are the minimum boundary) | TC-F2-CT-04, 05 (pending #8) | Not run | - |
| REQ-04 | F2 | Required option and pattern validation | TC-F2-EP-01 to 06 (6, specified; EP-05 is exploratory, EP-06 is Blocked: needs a seeded product with a text option) | none | Not run | Gap closed in design (v1.1); not run |
| REQ-05 | F3 | Quantity change and removal recalculate totals | TC-F3-BVA-01 to 07 (7, specified, shared) | TC-F3-CT-01, 08; TC-F2-CT-07 (pending #8) | Cart totals seen in the DT runs | - |
| REQ-06 | F3, F5 | Quantity above stock blocks checkout | TC-F3-BVA-01 to 07 (7, specified, shared; BVA-06 and 07 are the stock boundary) | TC-F3-CT-02, 03, 06 (pending #8) | Not run | - |
| REQ-07 | F4 | Coupon validity (conditions a to g) | TC-F4-DT-01 to 14 (14); TC-F4-BVA-01 to 07 (7, specified; BVA-06 expected to FAIL) | TC-F4-CT-01 to 15 (pending #8) | DT: 13 Pass, 1 Fail (TC-F4-DT-12); BVA-01 to 07 not run | **DEF-001** |
| REQ-08 | F4 | Coupon discount amount (percent, fixed, free shipping). Note: fixed and free-shipping coupons are covered only by the component tests (TC-F4-CT-16 to 19, pending #8); no designed black-box case and no own run | TC-F4-DT-01 to 14 (13 shared with REQ-07) | TC-F4-CT-16 to 19 (pending #8) | 13 Pass (percentage discount only, amounts checked in 5 of them) | - |
| REQ-09 | F7 | Registration field rules | TC-F7-EP-01 to 06 (6); TC-F7-BVA-01 to 14 (14, specified); TC-F7-BVA-15 to 22 (8 IDs, **still planned**: password and e-mail length) | TC-F7-CT-01 to 03 (pending #8) | Not run | - |
| REQ-10 | F7 | Login lockout after 5 failures | TC-F7-BVA-23 to 28 (6); TC-F7-EP-07, 08 (2); all specified | none | Not run | Gap closed in design (v1.1); not run |
| REQ-11 | F5 | Checkout conditions | none (`ep-bva.md` v1.1 does not cover it) | none | Order placed once (cash on delivery, flat rate), no negative checkout cases | **Remaining gap: no case designed** |
| REQ-12 | F5 | Order created Pending, cart emptied, stock reduced, coupon use recorded | TC-F6-ST-00 | none | Pass (stock 5 to 4, cart emptied; coupon use not checked) | - |
| REQ-13 | F6 | Order status workflow and history, restock on cancel | TC-F6-ST-01 to 23 (23) | none | 7 Pass, 14 Fail, 2 Not run (TC-F6-ST-22, 23) | **DEF-002** |
| REQ-14 | Catalog | Review author, text and rating limits | TC-CAT-BVA-01 to 16 (16) | none | Not run | - |

## 2. Coverage summary

| Measure | Value |
| --- | --- |
| Requirements | 14 |
| Requirements with at least one designed test case | 13 (all except REQ-11) |
| Requirements without any designed test case | 1 (REQ-11) |
| Requirements with at least one automated test (pending #8) | 6 (REQ-03, 05, 06, 07, 08, 09); not counted as done until PR #8 is merged |
| Requirements with an own run | 4 (REQ-07, 08, 12, 13); REQ-04, 10 and the new REQ-03/05/06 cases are designed but not run |
| Catalogue rows | 114: 21 Pass, 15 Fail, 77 Not run, 1 Blocked (TC-F2-EP-06) |
| Catalogue IDs | 120 (two range rows stand for 8 planned IDs: TC-F7-BVA-15 to 22); 112 fully specified |
| Defects | 2 (DEF-001 Major, DEF-002 Major) |

## 3. Defect to requirement

| Defect | Requirement | Failed test cases | Automated reproduction |
| --- | --- | --- | --- |
| DEF-001 Coupon is rejected on its end date | REQ-07(b) | TC-F4-DT-12 | TC-F4-BVA-06 (expected FAIL, not run yet); TC-F4-CT-15 (group `known-defect`, fails on purpose; pending #8; fix and confirmation pending #11) |
| DEF-002 Any order status change is accepted | REQ-13 (RR-08) | TC-F6-ST-07 to 20 | none yet |

## 4. Gaps and next steps

1. REQ-04 and REQ-10 now have designed cases (TC-F2-EP-01 to 06, TC-F7-BVA-23 to 28, TC-F7-EP-07 to 08) but no run. TC-F2-EP-06 is Blocked until Moustafa seeds a product with a text option that has a pattern.
2. REQ-11 (checkout conditions) is the remaining gap: no designed case. The owner of system and acceptance tests (BDD, Playwright) should confirm whether it is covered there; if not, cases must be added before the final report.
3. REQ-09: TC-F7-BVA-15 to 22 (password and e-mail length) are still planned, not specified.
4. REQ-08: fixed and free-shipping coupons are covered only by component tests (pending #8); no black-box case or own run.
5. REQ-01, 02, 09 and 14 have designed cases (Zeyad's EP and BVA) but no run. They need a run in the Docker environment or through the automated tests.
6. TC-F6-ST-22 and TC-F6-ST-23 (cancel paths, coupon use removed) are not run; the coupon history was not checked in the state run.
7. Add the TDD, integration and white-box test IDs here when PR #10, #11 and #12 are merged; items that depend on #8 and #11 stay marked "pending" until then.
8. Update the "Own run result" column after the confirmation and regression runs on 18 Dec (DEF-001 confirmation is recorded in the defect register).
