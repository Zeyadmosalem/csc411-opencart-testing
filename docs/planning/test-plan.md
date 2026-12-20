# Test Plan – OpenCart 4.1.0.4

**Project:** CSC411 Term Project · **Owner:** Zeyad Mohamed Salem (test lead) · **Version:** 1.5 (20 Dec 2026: section 3.1 wording after the runs; 1.4 of 19 Dec 2026: submission date fixed as 20 Dec 2026, schedule in section 7 updated; version 1.3 of 18 Dec 2026 fixed the numeric performance acceptance criteria before any JMeter run, see section 3.1 and the version history) · **Reviewers:** Moustafa Gaballa Abdelhamid, Abdelrahman Ashraf Mohamed, Osama Rafat Saad

## 1. Objectives

1. Verify that OpenCart 4.1.0.4 meets requirements REQ-01 to REQ-14 (`requirements.md`).
2. Find and report defects in the in-scope modules, with evidence and root causes for the most serious ones.
3. Measure component-level statement and branch coverage of two business-logic functions and close the main gaps.
4. Measure performance at 1, 10 and 30 concurrent users against criteria fixed before the runs.
5. Give an evidence-based go/no-go release recommendation.

## 2. Scope

### In scope

| Feature | Requirements | Priority | Main test techniques |
| --- | --- | --- | --- |
| F4 Apply coupon | REQ-07, REQ-08 | High | Decision table, component, integration, BDD, white-box |
| F5 Checkout and place order | REQ-06, REQ-11, REQ-12 | High | System, acceptance, integration |
| F2/F3 Cart add, update, remove | REQ-03 – REQ-06 | High | BVA on quantity, component, white-box, system |
| F6 Order status workflow | REQ-13 | High | State transition, system |
| F1 Product search | REQ-01, REQ-02 | Medium | Equivalence partitioning, system, performance |
| F7 Registration and login | REQ-09, REQ-10 | Medium | EP, BVA, system |
| Product reviews | REQ-14 | Low | BVA, system |

### Exclusions (out of scope)

Real payment gateways and e-mail delivery; third-party extensions and themes; multi-store, multi-currency and multi-language; installer and upgrade; visual design and usability; security penetration testing; browsers other than Chromium; subscriptions, affiliates, reward points, gift vouchers.

## 3. Test approach

| Level / type | What | Tool | Minimum (spec) | Target | Owner |
| --- | --- | --- | --- | --- | --- |
| Static – review | Requirements review | Checklist | Findings recorded | 10+ findings | Zeyad |
| Static – analysis | Source code of in-scope modules | PHPStan 2.1 | Run + triage | Level 6 and 8 runs (also in CI) | Zeyad |
| Component | Coupon rules, cart calculations, validation helpers | PHPUnit | 10 | 12+ | Moustafa |
| Integration | Catalog↔Cart, Cart↔Coupons, Cart↔Order | PHPUnit / HTTP | 5 | 6+ | Moustafa (4), Abdelrahman (2) |
| System | End-to-end storefront and admin flows | pytest + Playwright | 5 | 10+ | Abdelrahman, Zeyad |
| Acceptance | ATDD cases + BDD scenarios | pytest-bdd + Playwright | 3 | 3+ | Abdelrahman |
| White-box | Statement + branch coverage of 2 functions | PHPUnit + Xdebug/PCOV | 2 functions | `Coupon::getCoupon()`, `Cart::getProducts()` | Moustafa |
| Performance | Home, category, product, search, cart, checkout (page load; see 3.1) | Apache JMeter | 3 load levels, repeated | 1/10/30 users × 3 runs | Abdelrahman |
| Defect management | Register, root cause, confirmation, regression | GitHub Issues / register | All genuine defects; RCA ≤ 3 | — | Osama (RCA: Moustafa) |
| CI | Install, static analysis, test stages on each push | GitHub Actions | Green + controlled red run | — | Zeyad |
| Test-first | One small new rule by TDD | PHPUnit + Git | 3 cycles | 3+ cycles | Moustafa |

Black-box tests are designed from the requirements **before** anyone reads the implementation for white-box work. Parameterized cases count individually.

### Test design techniques

| Technique | Applied to | Requirement | Owner |
| --- | --- | --- | --- |
| Equivalence partitioning | Search keyword; registration e-mail | REQ-01, REQ-09 | Zeyad |
| Boundary value analysis | First-name length 1–32; review text 25–1000 (plus password 6–40, e-mail ≤ 96) | REQ-09, REQ-14 | Zeyad |
| Decision table | Coupon validity (7 conditions) | REQ-07 | Osama |
| State transition | Order status workflow | REQ-13 | Osama |

### 3.1 Performance acceptance criteria

**Fixed on 18 Dec 2026 (v1.3), before any JMeter run.** No run had been made when they were fixed (the results are in `performance/results/`: 9 runs, all within these criteria). The numbers below must not be changed after results exist; if a change is ever needed it gets a new version and a reason in the version history, and the earlier numbers stay on record.

Set-up the criteria assume: the Docker environment of section 4 on one team laptop, other applications closed, seed data reset before each level, JMeter 5.6.3 with a 1 s constant think time per user, a 30 s ramp-up and a 5 min steady period per run. Each load level (1, 10, 30 users) is run 3 times; a level is **met** only if every one of its 3 runs meets every criterion below. The three runs are reported individually, with their spread.

Pages (requests measured separately per page): home, category, product, search, cart (view, after add-to-cart) and checkout (page load only, no order placed).

| Page | p95 at 1 user | p95 at 10 users | p95 at 30 users |
| --- | --- | --- | --- |
| Home | ≤ 800 ms | ≤ 1500 ms | ≤ 3000 ms |
| Category | ≤ 1000 ms | ≤ 2000 ms | ≤ 3500 ms |
| Product | ≤ 1000 ms | ≤ 2000 ms | ≤ 3500 ms |
| Search | ≤ 1200 ms | ≤ 2500 ms | ≤ 4000 ms |
| Cart | ≤ 1000 ms | ≤ 2000 ms | ≤ 3500 ms |
| Checkout | ≤ 1500 ms | ≤ 3000 ms | ≤ 5000 ms |

| Criterion | 1 user | 10 users | 30 users |
| --- | --- | --- | --- |
| Error rate (HTTP 4xx/5xx or failed assertion, all requests) | 0 % | ≤ 1 % | ≤ 2 % |
| Minimum throughput (all requests, per second) | ≥ 0.5 | ≥ 5 | ≥ 15 |

Justification: the SUT runs uncached PHP and MySQL in Docker on a student laptop, not production hardware, so the limits are set for this environment and for a usable storefront. The 1-user thresholds allow about 1 s for a page, a common interactive-feel limit; the 10-user and 30-user thresholds are 2x and 3.5x to 4x looser to allow for CPU sharing on one machine. Search and checkout get the most room because they do more database work. Minimum throughput is about 0.5 requests per second per user (1 s think time plus response time), so a lower figure means the system is queueing. These are team judgements for this environment, not figures from OpenCart or the spec; the spec only requires that criteria are measurable and set before execution. The run results will state, per level, whether each criterion was met.

## 4. Test environment

| Item | Value |
| --- | --- |
| SUT | OpenCart 4.1.0.4 from the official GitHub tag, default sample data |
| Runtime | Docker Compose: PHP 8.x + Apache, MySQL 8 (Moustafa owns the set-up) |
| Test data | Seed SQL adds test products (limited stock, minimum quantity 3, required option), customers and coupons |
| Reset | Re-import the seed snapshot before every full run |
| Browser | Chromium via Playwright |
| Machines | Team laptops (Windows) and GitHub Actions (Ubuntu) |

## 5. Tools

PHPStan 2.1 · PHPUnit + Xdebug/PCOV · Python 3, pytest, Playwright, pytest-bdd · Apache JMeter 5.6.3 · GitHub Actions · Git/GitHub (issues for defects, pull requests for review).

## 6. Responsibilities

| Member | Responsibilities |
| --- | --- |
| Zeyad Mohamed Salem | Test lead: requirements, test plan, risk register, requirements review, static analysis, EP/BVA design and automation, CI pipeline, completion report |
| Moustafa Gaballa Abdelhamid | Docker environment and reset, PHPUnit set-up and test doubles, component and integration tests, white-box coverage, TDD feature, one-command suite, root cause analysis |
| Abdelrahman Ashraf Mohamed | Playwright framework, system and acceptance tests, ATDD/BDD, HTTP integration tests, performance testing |
| Osama Rafat Saad | Decision table, state model, test case catalogue, defect register, confirmation and regression testing, exploratory testing, traceability |

Every member logs the defects they find and writes a one-page reflection.

## 7. Schedule

| Week | Dates | Milestone |
| --- | --- | --- |
| 0 | 6–12 Dec 2026 | SUT approved at lab (Sat 12 Dec); Docker environment, PHPUnit and Playwright set up; CI skeleton |
| 1 | 13–19 Dec | Black-box tables frozen (Wed 16 Dec), ATDD agreed; automation under way at every level; check-in at lab (Sat 19 Dec) |
| 2 | 20 Dec | Submission day (Sunday 20 Dec 2026, fixed by the test lead on 19 Dec 2026). Any test still not run is recorded as a known gap in the completion report; the earlier plan (execution complete Sat 26 Dec) no longer applies |
| 3 | – | No later week: root cause, traceability, completion report and reflections are due before the submission on 20 Dec 2026 (the earlier plan of 27–30 Dec with submission assumed Wed 30 Dec no longer applies) |

## 8. Entry criteria

- Requirements v1.1 reviewed by the team and the SUT approved by the TA.
- OpenCart 4.1.0.4 runs in Docker on every member's machine and can be reset to the seed state.
- Test data (products, customers, coupons) is seeded.
- Tools installed and a smoke test (home page loads, admin login works) passes.

## 9. Exit criteria

- All planned test cases executed; results recorded with evidence.
- Spec minimums met: 10 component, 5 integration, 5 system, 3 acceptance tests automated; all EP partitions, selected boundaries, feasible decision rules and valid transitions covered.
- Coverage of the two white-box functions measured before and after, with remaining gaps explained.
- No open defect of severity Critical; every High defect has a root cause or an accepted risk.
- Performance criteria of section 3.1 evaluated at all three load levels.
- Traceability matrix complete from requirements to defects.

## 10. Suspension and resumption

Testing of a feature is suspended when the environment cannot be reset or a blocking defect stops more than half its test cases; it resumes after the environment is restored or the blocker is worked around and recorded.

## 11. Deliverables

Test plan, risk register, requirements, architecture, review findings, static analysis output and triage, EP/BVA tables, decision table, state model, test cases, traceability matrix, automated tests by level, execution logs, coverage reports, TDD history, ATDD/BDD, performance evidence, defect register, root cause and regression results, CI evidence, completion report, reflections.

## 12. Risks

See `risk-register.md`.

## 13. Version history

| Version | Date | Change |
| --- | --- | --- |
| 1.2 | 9 Dec 2026 | Fourth member added; schedule shortened to a late-December deadline |
| 1.3 | 18 Dec 2026 | Added section 3.1: numeric performance acceptance criteria (per-page p95, error rate, minimum throughput at 1, 10 and 30 users), fixed before any JMeter run; exit criterion in section 9 now points to it |
| 1.4 | 19 Dec 2026 | Submission date fixed as Sunday 20 Dec 2026 by the test lead; section 7 (schedule) updated: the 26 Dec end of testing and the 27–30 Dec reporting window (submission assumed Wed 30 Dec) no longer apply. No other section changed |
| 1.5 | 20 Dec 2026 | Section 3.1: replaced "No run has been made yet" by a pointer to the results (`performance/results/`, 9 runs within the criteria); the numbers are unchanged |
