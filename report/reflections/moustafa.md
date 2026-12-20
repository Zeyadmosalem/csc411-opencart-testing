# Individual reflection – Moustafa Gaballa Abdelhamid (320230030)

_Written 19 Dec 2026. Every link below is a file on `main` or a pull request in the repository._

## What I did

| Work item | Link (PR, file, CI run) |
| --- | --- |
| Docker environment (OpenCart 4.1.0.4, MySQL 8.0.40), seed data and one-step database reset | `docker/`, `docker/db/initdb/02-seed.sql`, `scripts/reset-db.sh`, `scripts/reset-db.ps1`, PRs #6, #21 |
| PHPUnit set-up and shared test doubles (fakes for DB, session, cart, customer, loader, language) | `tests/doubles/`, `tests/bootstrap.php`, PR #7 |
| Component tests for coupons, cart and validation helpers (63 tests, EP/BVA and decision-table cases) | `tests/component/`, PR #8 |
| Integration tests: catalogue → cart → coupons → orders (7 tests) | `tests/integration/`, PR #10 |
| ATDD cases first, then TDD of the coupon date window in 4 red/green/refactor cycles, and the DEF-001 fix confirmed | `tests/tdd/CouponDateWindowTest.php`, `src/Coupon/CouponDateWindow.php`, `test-results/confirmation/DEF-001-confirmation.txt`, PR #11 |
| White-box coverage of `Coupon::getCoupon()` and `Cart::getProducts()`, before and after, with gap tests | `coverage/README.md`, `coverage/initial/`, `coverage/final/`, PR #12 |
| One-command suite (Docker up, reset, all PHPUnit stages, pytest) for Linux/macOS and Windows | `scripts/run-all.sh`, `scripts/run-all.ps1`, PRs #12, #21, #25 and this PR |
| Root cause analysis of DEF-001 and DEF-002 (5 whys) | `defects/root-cause-analysis.md`, PR #12 |
| PHPUnit stage in CI (doubles 25, component 63, tdd 6, integration 7, known-defect XFAIL 2) | `.github/workflows/ci.yml`, run 50400939092 |

## What I learned

- **Full coverage is not the same as no defects.** `Coupon::getCoupon()` reached 100 % statements and branches with black-box tests alone (`coverage/initial/summary.txt`), yet it still holds DEF-001. The defect sits in one condition that is executed on every call; only the boundary input (today = end date) shows it. Path coverage (1 of 4096) explains why: covering every branch is far from covering every combination.
- **Coverage is most useful as a map of what you forgot.** `Cart::getProducts()` started at 54.3 % statements and 47.4 % branches. The "lines never run" list pointed straight at options, discounts, specials and stock, and 21 white-box tests took it to 100 % / 100 %.
- **Test doubles decide what a component test can isolate.** OpenCart pulls the database, session and config from a shared registry, so a `FakeDb` that answers by SQL pattern (`tests/doubles/FakeDb.php`) was what made coupon and cart logic testable without MySQL.
- **Writing the acceptance cases before the code keeps TDD honest.** TC-F4-ATDD-01 to 04 fixed the behaviour (end date inclusive) before cycle 1, so each red test had a reason taken from REQ-07, not from the code I was about to write.

## What was hard and how I handled it

- **Repeatable state.** Every system and integration test needs the same products and coupons. I put the seed data in `02-seed.sql` and made `reset-db` drop the database and reload the base install and the seed in about 2 seconds; CI calls the same script.
- **Port and Docker problems on Windows.** Binding the web container to `127.0.0.1:8080` clashed with the WSL relay on my laptop; going back to the plain `8080:80` mapping fixed it. On 19 Dec I ran the one-command suite on a fresh clone to check R-16: Docker and port 8080 worked first time. The run also showed 4 skipped tests, because `run-all` did not set the seed variables CI sets; after adding them nothing is skipped. On 20 Dec, with the latest `main` merged, the full run on my laptop gave PHPUnit 101 passed and pytest 143 passed, 2 xfailed, 0 skipped (`test-results/2026-12-20_033104/summary.txt`).
- **Known defects without a red pipeline.** The DEF-001 and DEF-002 tests had to stay in the suite but not block CI, so TC-F4-CT-15 (DEF-001) and TC-F6-IT-08 (DEF-002) run in a separate, report-only `known-defect` stage: XFAIL while the defect is there, XPASS (remove the group) once it is fixed.
- **Stacked pull requests.** I opened PRs #8, #10, #11 and #12 on top of each other, so some were merged into their parent branch instead of `main` (R-17). The lead landed them through #17 and #21.

## What I would do differently

- Open every pull request against `main` and wait for it to merge before starting the next, instead of stacking branches.
- Agree the seed data and environment variables with the team in week 1, so the system tests did not need late changes (product 1008, seed variables in CI).
- Make the one-command script check its own prerequisites (Docker running, port 8080 free, Python packages) from the start; I only added the package check in PR #25.
