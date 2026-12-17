# Traceability Matrix

**Owner:** Osama Rafat Saad · **Version:** 0.1 draft (17 Dec 2026) · **Sources:** SUT documentation section 4.2 (REQ-01 to REQ-14), `docs/test-design/test-case-catalogue.md`, `defects/defect-register.md`, PR #8 (component tests, Moustafa)

The matrix links every requirement to the test cases that check it, the result of our own runs and the defects found. "Own run" means a manual run in the Docker test environment on 17 Dec 2026. Automated component tests come from PR #8, which is approved but not merged yet. A requirement with no designed test is shown as a gap, not hidden.

## 1. Requirement to test case

| REQ | Feature | Requirement (short) | Designed test cases (catalogue) | Automated tests (PR #8) | Own run result | Defects |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-01 | F1 | Search matches name words, tag, model, optional description | TC-F1-EP-01 to 10 (10) | none | Not run | - |
| REQ-02 | F1 | Category limit, "no products" message, empty keyword | TC-F1-EP-01 to 10 (shared with REQ-01) | none | Not run | - |
| REQ-03 | F2 | Minimum quantity warning blocks checkout | TC-F3-BVA-01 to 06 (shared, planned) | TC-F2-CT-04, 05 | Not run | - |
| REQ-04 | F2 | Required option and pattern validation | none | none | Not run | **Gap: no case designed** |
| REQ-05 | F3 | Quantity change and removal recalculate totals | TC-F3-BVA-01 to 06 (shared, planned) | TC-F3-CT-01, 08; TC-F2-CT-07 | Cart totals seen in the DT runs | - |
| REQ-06 | F3, F5 | Quantity above stock blocks checkout | TC-F3-BVA-01 to 06 (shared, planned) | TC-F3-CT-02, 03, 06 | Not run | - |
| REQ-07 | F4 | Coupon validity (conditions a to g) | TC-F4-DT-01 to 14 (14); TC-F4-BVA-01 to 07 (planned) | TC-F4-CT-01 to 15 | 13 Pass, 1 Fail (TC-F4-DT-12) | **DEF-001** |
| REQ-08 | F4 | Coupon discount amount (percent, fixed, free shipping) | TC-F4-DT-01 to 14 (13 shared with REQ-07) | TC-F4-CT-16 to 19 | 13 Pass (discount amounts checked in 5 of them) | - |
| REQ-09 | F7 | Registration field rules | TC-F7-EP-01 to 06 (6); TC-F7-BVA-01 to 22 (16) | TC-F7-CT-01 to 03 | Not run | - |
| REQ-10 | F7 | Login lockout after 5 failures | none | none | Not run | **Gap: no case designed** |
| REQ-11 | F5 | Checkout conditions | none | none | Order placed once (cash on delivery, flat rate), no negative checkout cases | **Gap: no case designed** |
| REQ-12 | F5 | Order created Pending, cart emptied, stock reduced, coupon use recorded | TC-F6-ST-00 | none | Pass (stock 5 to 4, cart emptied; coupon use not checked) | - |
| REQ-13 | F6 | Order status workflow and history, restock on cancel | TC-F6-ST-01 to 23 (23) | none | 7 Pass, 14 Fail, 2 Not run (TC-F6-ST-22, 23) | **DEF-002** |
| REQ-14 | Catalog | Review author, text and rating limits | TC-CAT-BVA-01 to 16 (16) | none | Not run | - |

## 2. Coverage summary

| Measure | Value |
| --- | --- |
| Requirements | 14 |
| Requirements with at least one designed test case | 11 (REQ-01, 02, 03, 05, 06, 07, 08, 09, 12, 13, 14) |
| Requirements without any designed test case | 3 (REQ-04, 10, 11) |
| Requirements with at least one automated test (PR #8) | 6 (REQ-03, 05, 06, 07, 08, 09) |
| Requirements with an own run | 4 (REQ-07, 08, 12, 13) |
| Catalogue rows | 89: 21 Pass, 15 Fail, 53 Not run |
| Defects | 2 (DEF-001 Major, DEF-002 Major) |

## 3. Defect to requirement

| Defect | Requirement | Failed test cases | Automated reproduction |
| --- | --- | --- | --- |
| DEF-001 Coupon is rejected on its end date | REQ-07(b) | TC-F4-DT-12 | TC-F4-CT-15 (group `known-defect`, fails on purpose) |
| DEF-002 Any order status change is accepted | REQ-13 (RR-08) | TC-F6-ST-07 to 20 | none yet |

## 4. Gaps and next steps

1. REQ-04, REQ-10 and REQ-11 have no designed case. The owner of system and acceptance tests (BDD, Playwright) should confirm whether they are covered there; if not, the cases must be added before the final report.
2. REQ-01, 02, 09 and 14 have designed cases (Zeyad's EP and BVA) but no run yet. They need a run in the Docker environment or through the automated tests (REQ-09 has component tests).
3. TC-F6-ST-22 and TC-F6-ST-23 (cancel paths, coupon use removed) are not run; the coupon history was not checked in the state run.
4. Add the TDD, integration and white-box test IDs here when those pull requests are merged.
5. Update the "Own run result" column after the confirmation and regression runs on 18 Dec.
