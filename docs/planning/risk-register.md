# Risk Register

**Owner:** Zeyad Mohamed Salem · **Version:** 1.1 (8 Dec 2026)

Scales: Likelihood and Impact 1 (low) to 3 (high). **Priority = Likelihood × Impact** (7–9 High, 4–6 Medium, 1–3 Low).

## Product risks

| ID | Risk | Req. | L | I | Priority | Testing response |
| --- | --- | --- | --- | --- | --- | --- |
| R-01 | Coupon gives a wrong discount amount (percentage, fixed or shipping), so the shop loses money or overcharges | REQ-08 | 2 | 3 | 6 Medium | Component tests on each coupon type; integration test Cart + Coupon totals; system test checks the order total |
| R-02 | An invalid coupon is accepted (expired, over usage limit, below minimum total, wrong product) | REQ-07 | 3 | 3 | 9 High | Decision table covering every feasible rule; BVA on minimum total and on start/end dates; white-box coverage of `getCoupon()` |
| R-03 | A coupon can be used more times than allowed because usage is only recorded when the order is confirmed | REQ-07, REQ-12 | 2 | 3 | 6 Medium | Test two orders in a row with a "1 use per customer" coupon; check coupon history after Cancel |
| R-04 | Stock is oversold: order placed when stock is too low, or stock not restored after cancel | REQ-06, REQ-12, REQ-13 | 2 | 3 | 6 Medium | State transition tests that check product quantity after each status change; integration test Cart + stock |
| R-05 | Cart totals wrong after a quantity change or removal | REQ-05 | 2 | 3 | 6 Medium | BVA on quantity (0, 1, minimum−1, minimum, stock, stock+1); component tests on cart calculations |
| R-06 | Customer can check out below a product's minimum quantity | REQ-03, REQ-11 | 2 | 2 | 4 Medium | System test: add below minimum, try every checkout step |
| R-07 | Order status can move to an illogical state (e.g. Complete → Pending) and corrupt stock or reports | REQ-13 | 3 | 2 | 6 Medium | State transition tests including invalid transitions; review finding RR-08 |
| R-08 | Registration accepts invalid data or rejects valid data at the field limits | REQ-09 | 2 | 2 | 4 Medium | EP + BVA on names, e-mail, password |
| R-09 | Login lockout can be bypassed or locks out valid users for too long | REQ-10 | 2 | 2 | 4 Medium | System tests at 4, 5 and 6 failed attempts; check behaviour before and after 1 hour (time-travel by editing the DB timestamp) |
| R-10 | Search is slow or fails under concurrent users | REQ-01, NFR | 2 | 2 | 4 Medium | JMeter at 1, 10, 30 users; criteria set in advance |

## Project risks

| ID | Risk | L | I | Priority | Response |
| --- | --- | --- | --- | --- | --- |
| R-11 | OpenCart's registry and database coupling make component tests slow to write | 3 | 2 | 6 Medium | Moustafa builds shared test doubles for registry, DB, cart and customer by Tue 15 Dec; fall back to integration tests for one function if needed |
| R-12 | Environment differs between laptops or cannot be reset, giving unrepeatable results | 2 | 3 | 6 Medium | Docker only; seed snapshot reset before each run; versions pinned in README |
| R-13 | Short deadline (late December) and end-of-year holidays cut working time | 3 | 2 | 6 Medium | Deadline expected late December: start set-up before approval, finish all testing by 26 Dec, keep 27–30 Dec for reporting; confirm the exact date with the TA |
| R-14 | Performance numbers are noisy on student laptops | 2 | 2 | 4 Medium | Same machine, other apps closed, 3 runs per level, report spread as well as average |
| R-15 | Team size (4) exceeds the spec's 2–3 members, or the late joiner needs time to catch up | 1 | 2 | 2 Low | TA approved the four-member team (9 Dec); Osama's first tasks (decision table, state model) build on the finished requirements and do not block others |

## Review

The register is reviewed at each twice-weekly check-in. Risks are closed when their testing response has been executed and no related High defect is open.
