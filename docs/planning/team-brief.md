# Team brief – where things are and what each workstream starts from

**Owner:** Zeyad Mohamed Salem (test lead) · **Date:** 9 Dec 2026 · **For:** every member, written first for Osama (joined 8 Dec)

Read this first, then the documents it links. It should take about 30 minutes.

## 1. The project in five lines

- We test **OpenCart 4.1.0.4** (PHP/MySQL shop) as an independent test team; the SUT is approved and pinned to that version.
- Scope: 7 features F1–F7 (search, add to cart, update cart, coupons, checkout, order status, registration/login) and 14 numbered requirements REQ-01…REQ-14 in [`requirements.md`](requirements.md) (v1.1, checked against the code).
- The plan is in [`test-plan.md`](test-plan.md); team risks and product risks in [`risk-register.md`](risk-register.md).
- Submission is **Sunday 20 Dec 2026**, fixed by the test lead on 19 Dec 2026 (it replaces the earlier assumption of Sat 26 Dec for the end of testing and Wed 30 Dec for submission). All testing and the report must be finished before then.
- Every member designs tests, automates tests, logs defects and writes a one-page reflection.

## 2. Who does what

| Member | Workstream | First hand-off you owe | Needed by |
| --- | --- | --- | --- |
| Zeyad | Test lead, static analysis, EP/BVA design and automation, CI, completion report | Frozen EP/BVA tables to Moustafa and Osama | Wed 16 Dec |
| Moustafa | Docker environment and reset, PHPUnit and test doubles, component/integration tests, white-box coverage, TDD, one-command suite, root cause analysis | Running OpenCart in Docker plus reset script | Sat 12 Dec |
| Abdelrahman | Playwright framework, system and acceptance tests, ATDD/BDD, HTTP integration tests, performance testing | Playwright fixtures and page objects to Zeyad | Mon 14 Dec |
| Osama | Decision table, state model, test case catalogue, defect register, confirmation/regression, exploratory testing, traceability | Decision table and state model to Abdelrahman | Wed 16 Dec |

## 3. Already done (read before you design anything)

| Document | What it gives you |
| --- | --- |
| [`requirements.md`](requirements.md) | The rules to test, with the code location of each |
| [`../static-analysis/requirements-review.md`](../static-analysis/requirements-review.md) | 15 review findings; RR-05 and RR-08 shape the decision table and the state model |
| [`../static-analysis/phpstan-triage.md`](../static-analysis/phpstan-triage.md) | PHPStan results; SA-04 and SA-05 were verified as false positives on 18 Dec 2026 (pinned by a test) |
| [`../test-design/ep-bva.md`](../test-design/ep-bva.md) | 42 EP/BVA cases; shows the table format and test ID style to reuse |
| [`../../ci/README.md`](../../ci/README.md) | What CI runs today and which stages come next |

## 4. Starting points per workstream

### Decision table – coupon validity (REQ-07)

- Seven conditions: (a) code exists and enabled, (b) today within start and end date, (c) subtotal ≥ minimum total, (d) total uses < uses per coupon, (e) customer uses < uses per customer, (f) logged in when login is required, (g) cart holds an eligible product when the coupon is restricted.
- Team decision (6 Dec): the **end date is inclusive**. The code stops the coupon at 00:00 at the start of its end date, so a rejection on the end date is a defect (RR-05).
- 0 in a usage limit means unlimited; an empty date means no limit.
- Seven conditions give 128 full rules; collapse them (any single false condition rejects) and keep the full table as an appendix. Share the boundary row for (c) with EP/BVA cases TC-F4-BVA-01…03.

### State model – order status (REQ-12, REQ-13)

- A new order starts as **Pending**. Default status groups: processing = Pending, Processing, Shipped, Complete, Reversed; complete = Shipped, Complete.
- The code accepts **any** status change (RR-08), so the team must define which transitions are valid: normal flow Pending → Processing → Shipped → Complete, plus Canceled from Pending, Processing or Shipped.
- Moving an order out of the processing/complete groups (e.g. to Canceled) restocks its products and removes its coupon history. That gives observable outputs for each transition.
- Invalid transitions that the system accepts (e.g. Complete → Pending) are logged as defects or accepted risks after a team discussion.

### Defect register

- IDs `DEF-nnn`; one row per defect with: title, requirement, test case ID, steps, expected, actual, severity, priority, status, evidence link, found by, date.
- Candidates already known: RR-05 (coupon end date), RR-08 (any status change allowed).

### Environment, component and white-box

- White-box targets: `Coupon::getCoupon()` and one cart calculation function. Gap analysis waits for the frozen black-box tables (spec order: black-box first, then measure coverage, then add white-box tests for the gaps).

### System, acceptance and performance

- System tests automate the EP/BVA, decision-table and state cases with parameterized pytest + Playwright tests.
- Performance: home, category, product, search, cart and checkout page loads (criteria in test-plan.md section 3.1, fixed before any run) at 1, 10 and 30 users, three runs each; report p95, throughput, error rate and request count.

## 5. Conventions

- Test IDs `TC-<feature>-<technique>-<nn>` (e.g. `TC-F4-DT-03`), defects `DEF-nnn`, requirements `REQ-nn`; use them in test names so traceability can be searched.
- Every change goes through a pull request reviewed by one other member.
- TDD commits stay small and are never squashed.
- Evidence comes from your own runs: save logs, screenshots and reports when you run them.
