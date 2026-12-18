# Test Plan – OpenCart 4.1.0.4

**Project:** CSC411 Term Project · **Owner:** Zeyad Mohamed Salem (test lead) · **Version:** 1.2 (9 Dec 2026: fourth member added; schedule shortened to a late-December deadline) · **Reviewers:** Moustafa Gaballa Abdelhamid, Abdelrahman Ashraf Mohamed, Osama Rafat Saad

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
| Performance | Home, search, product page, add-to-cart | Apache JMeter | 3 load levels, repeated | 1/10/30 users × 3 runs | Abdelrahman |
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
| 2 | 20–26 Dec | All automated tests written and run; TDD cycles; performance runs; defects investigated; CI green and red runs; execution complete (Sat 26 Dec) |
| 3 | 27–30 Dec | Root cause, traceability, completion report, reflections; submission (assumed Wed 30 Dec, to be confirmed) |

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
- Performance criteria evaluated at all three load levels.
- Traceability matrix complete from requirements to defects.

## 10. Suspension and resumption

Testing of a feature is suspended when the environment cannot be reset or a blocking defect stops more than half its test cases; it resumes after the environment is restored or the blocker is worked around and recorded.

## 11. Deliverables

Test plan, risk register, requirements, architecture, review findings, static analysis output and triage, EP/BVA tables, decision table, state model, test cases, traceability matrix, automated tests by level, execution logs, coverage reports, TDD history, ATDD/BDD, performance evidence, defect register, root cause and regression results, CI evidence, completion report, reflections.

## 12. Risks

See `risk-register.md`.
