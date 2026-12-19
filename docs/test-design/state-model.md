# State Transition Model – Order Status

**Designer:** Osama Rafat Saad · **Version:** 1.2 (19 Dec 2026) · **Basis:** Requirements v1.1, REQ-12 and REQ-13, and RR-08 (the code accepts any status change, so the team defines the valid transitions)

Test case ID format: `TC-F6-ST-<nn>`.

![State model](state-model-diagram.png)

Diagram file is added by the test-catalogue branch.

---

## 1. States and events

| State | Meaning | Processing group | Complete group |
| --- | --- | --- | --- |
| Pending | Order created by checkout (REQ-12) | Yes | No |
| Processing | Administrator started handling it | Yes | No |
| Shipped | Sent to the customer | Yes | Yes |
| Complete | Finished | Yes | Yes |
| Canceled | Stopped by the administrator | No | No |

Start state: **Pending**. Final states: **Complete** and **Canceled** (no valid exit; the test lead confirmed on 19 Dec 2026 that Complete -> Canceled is not a valid exit, decision D4). Event: the administrator saves a new status with a comment and notify flag. Status **Reversed** is out of scope for this model.

## 2. Valid transitions (REQ-13)

| # | From | To |
| --- | --- | --- |
| 1 | Pending | Processing |
| 2 | Processing | Shipped |
| 3 | Shipped | Complete |
| 4 | Pending | Canceled |
| 5 | Processing | Canceled |
| 6 | Shipped | Canceled |

## 3. Transition matrix

Of the 5 × 5 = 25 pairs, 5 are the same state (not a change), 6 are valid and 14 are invalid.

| From \ To | Pending | Processing | Shipped | Complete | Canceled |
| --- | --- | --- | --- | --- | --- |
| **Pending** | – | Valid | Invalid | Invalid | Valid |
| **Processing** | Invalid | – | Valid | Invalid | Valid |
| **Shipped** | Invalid | Invalid | – | Valid | Valid |
| **Complete** | Invalid | Invalid | Invalid | – | Invalid |
| **Canceled** | Invalid | Invalid | Invalid | Invalid | – |

The 5 same-state pairs (for example Pending → Pending) are not tested as changes. REQ-13 does not define them, and OpenCart adds a history row when a status is saved again with the same value, so they are not state transitions in this model.

## 4. Observable results

| Event | Expected result |
| --- | --- |
| Order is placed | Status Pending, success page, cart emptied, stock reduced, coupon use recorded (REQ-12) |
| Any valid change | New row in the order history (date, status, comment, notify flag) shown to the customer (REQ-13) |
| Move out of the processing group (to Canceled) | Products restocked and coupon history removed (REQ-13) |
| Move back into the processing group from Canceled (not a valid transition; if the shop accepts it) | Stock subtracted again (decision D3, 19 Dec 2026). Evidence from DEF-002: stock 5 to 4 on Canceled -> Pending, Processing, Shipped and Complete, so OpenCart 4.1.0.4 behaves as decided |
| Move inside the processing group | No stock or coupon change |

## 5. Test cases (0-switch: every transition once)

| ID | Transition | Type | Expected result |
| --- | --- | --- | --- |
| TC-F6-ST-00 | (start) → Pending | Start | Order created as Pending; stock reduced; coupon use recorded; cart emptied |
| TC-F6-ST-01 | Pending → Processing | Valid | Accepted; history row added (date, status, comment, notify); customer sees it; No stock or coupon change |
| TC-F6-ST-02 | Processing → Shipped | Valid | Accepted; history row added (date, status, comment, notify); customer sees it; No stock or coupon change |
| TC-F6-ST-03 | Shipped → Complete | Valid | Accepted; history row added (date, status, comment, notify); customer sees it; No stock or coupon change |
| TC-F6-ST-04 | Pending → Canceled | Valid | Accepted; history row added (date, status, comment, notify); customer sees it; Stock restored; coupon history removed (REQ-13) |
| TC-F6-ST-05 | Processing → Canceled | Valid | Accepted; history row added (date, status, comment, notify); customer sees it; Stock restored; coupon history removed (REQ-13) |
| TC-F6-ST-06 | Shipped → Canceled | Valid | Accepted; history row added (date, status, comment, notify); customer sees it; Stock restored; coupon history removed (REQ-13) |
| TC-F6-ST-07 | Pending → Shipped | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-08 | Pending → Complete | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-09 | Processing → Pending | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-10 | Processing → Complete | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-11 | Shipped → Pending | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-12 | Shipped → Processing | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-13 | Complete → Pending | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-14 | Complete → Processing | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-15 | Complete → Shipped | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: No stock or coupon change |
| TC-F6-ST-16 | Complete → Canceled | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: Stock restored; coupon history removed (REQ-13). Complete -> Canceled is invalid by decision D4 (19 Dec 2026): the fact that the code allows it is covered by DEF-002 (accepted risk) |
| TC-F6-ST-17 | Canceled → Pending | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: **Stock subtracted again (expected, decision D3, 19 Dec 2026; observed 5 to 4: consistent)**; coupon use recorded again (not defined, risk) |
| TC-F6-ST-18 | Canceled → Processing | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: **Stock subtracted again (expected, decision D3, 19 Dec 2026; observed 5 to 4: consistent)**; coupon use recorded again (not defined, risk) |
| TC-F6-ST-19 | Canceled → Shipped | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: **Stock subtracted again (expected, decision D3, 19 Dec 2026; observed 5 to 4: consistent)**; coupon use recorded again (not defined, risk) |
| TC-F6-ST-20 | Canceled → Complete | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: **Stock subtracted again (expected, decision D3, 19 Dec 2026; observed 5 to 4: consistent)**; coupon use recorded again (not defined, risk) |

## 6. Selected paths

| ID | Path | Expected result |
| --- | --- | --- |
| TC-F6-ST-21 | Pending → Processing → Shipped → Complete | All three changes accepted; three history rows in order; stock unchanged after the order |
| TC-F6-ST-22 | Pending → Processing → Canceled | Both accepted; stock restored and coupon history removed at the cancel. **Run 19 Dec 2026 (Pass):** order of product 1000 with coupon TESTNODATES; stock 5 to 4 and 1 coupon history row at placement, unchanged at Processing, stock 5 and 0 coupon history rows at Canceled |
| TC-F6-ST-23 | Pending, Processing, Shipped, Canceled on a coupon order | All three changes accepted; stock restored at the cancel; coupon use not counted any more. **Run 19 Dec 2026 (Pass):** "Uses Per Coupon" set to 1; the coupon is used up after the order, unchanged at Processing and Shipped; at Canceled stock back to 5, 0 coupon rows, a new shopper can use the coupon again |

The two paths were run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead) (`tests/system/test_manual17_cancel_paths.py`, evidence `test-results/manual-17/group-3-cancel-paths.txt`). The results confirm the expectation; no expectation changed.

## 7. Decisions of the test lead (19 Dec 2026)

Decided by the test lead on 19 Dec 2026. These replace the open questions of version 1.0.

| Item | Decision | Effect on the cases |
| --- | --- | --- |
| D1. RR-08 / DEF-002 | The code allows every change. **Accepted risk.** Rationale: standard OpenCart design, admin-only action, no customer-facing exploit; the residual risk is documented. Revisit if the shop ever exposes status changes to non-admins | TC-F6-ST-07 to 20 keep their expected result (rejected) and their result (the code accepts); DEF-002 is registered as Accepted risk, severity kept (Major) |
| D3. Stock on cancel, then un-cancel | **Expected:** the stock is subtracted again when an order returns from Canceled to a processing status (otherwise the stock would be wrong). DEF-002 evidence: stock 5 to 4 on Canceled -> Pending, Processing, Shipped and Complete, so OpenCart does exactly this and the behaviour is consistent with the decision | TC-F6-ST-17 to 20: if the change is accepted, stock is subtracted again (expected, observed 5 to 4). TC-F6-ST-04 to 06: stock restored at the cancel |
| D4. Complete -> Canceled | **Stays invalid** per REQ-13 (Canceled only from Pending, Processing, Shipped). That OpenCart allows it is covered by DEF-002 (accepted risk) | TC-F6-ST-16: expected result "rejected"; the code accepts it (stock 4 to 5); not a separate defect |

## Coverage summary

| Item | Covered |
| --- | --- |
| States | 5 of 5 |
| Valid transitions | 6 of 6 |
| Invalid transitions | 14 of 14 |
| Test cases | 24 (1 start, 6 valid, 14 invalid, 3 paths) |

## Changelog

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 10 Dec 2026 | First draft |
| 1.0 | 18 Dec 2026 | Review fixes: same-state pairs excluded with reason, "Selected paths" rename, Reversed out of scope, diagram link. Open questions in section 7 remain team decisions. |
| 1.1 | 19 Dec 2026 | Section 7 replaced by the test lead decisions D1, D3, D4 (19 Dec 2026); stock-on-re-open expectation added to section 4 and TC-F6-ST-17 to 20; TC-F6-ST-16 notes D4 |
| 1.2 | 19 Dec 2026 | TC-F6-ST-22 and 23 run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead): both Pass, results added to section 6; no expectation changed |
