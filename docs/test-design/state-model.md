# State Transition Model – Order Status

**Designer:** Osama Rafat Saad · **Version:** 1.0 (18 Dec 2026) · **Basis:** Requirements v1.1, REQ-12 and REQ-13, and RR-08 (the code accepts any status change, so the team defines the valid transitions)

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

Start state: **Pending**. Final states: **Complete** and **Canceled** (no valid exit). Event: the administrator saves a new status with a comment and notify flag. Status **Reversed** is out of scope for this model.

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
| TC-F6-ST-16 | Complete → Canceled | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: Stock restored; coupon history removed (REQ-13) |
| TC-F6-ST-17 | Canceled → Pending | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: Stock reduced again; coupon use recorded again (not defined, risk) |
| TC-F6-ST-18 | Canceled → Processing | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: Stock reduced again; coupon use recorded again (not defined, risk) |
| TC-F6-ST-19 | Canceled → Shipped | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: Stock reduced again; coupon use recorded again (not defined, risk) |
| TC-F6-ST-20 | Canceled → Complete | Invalid | Rejected, status unchanged, no history row. Code accepts it today (RR-08): log a defect or accepted risk. Side effect if accepted: Stock reduced again; coupon use recorded again (not defined, risk) |

## 6. Selected paths

| ID | Path | Expected result |
| --- | --- | --- |
| TC-F6-ST-21 | Pending → Processing → Shipped → Complete | All three changes accepted; three history rows in order; stock unchanged after the order |
| TC-F6-ST-22 | Pending → Processing → Canceled | Both accepted; stock restored and coupon history removed at the cancel |
| TC-F6-ST-23 | Pending, Processing, Shipped, Canceled on a coupon order | All three changes accepted; stock restored at the cancel; coupon use not counted any more |

## 7. Open questions

| Item | Detail | Action |
| --- | --- | --- |
| RR-08 | The code allows every change, so all 14 invalid cases will probably fail | Team discussion: one defect for the missing rule or one per transition |
| Canceled → processing states | If accepted, stock may be reduced a second time (see matrix results) | Check when running the Canceled → … cases (TC-F6-ST-17 to 20) and note the stock before and after |
| Complete → Canceled | Not valid in our model; the real shop may allow refunds | Confirm with the test lead |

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
