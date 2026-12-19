# Individual reflection – Abdelrahman Ashraf Mohamed (320220230)

_Updated on 19 Dec 2026 for the state of `main` after PR #20 and CI run 50412817350. Every link is a file on `main`, a pull request or a CI run._

## What I did

| Work item | Link (PR, file, CI run) |
| --- | --- |
| Playwright framework: fixtures, settings, page objects | `tests/conftest.py`, `tests/pages/`, `tests/support/`, PR #20 |
| 25 system tests (search, cart, coupons, checkout, order status, login, reviews) | `tests/system/test_*_system.py`; 25 passed in `tests/results/abdelrahman-functional-summary.txt` |
| 2 HTTP integration tests (Catalog to Cart, Cart to Coupons) | `tests/http_integration/`; 2 passed in run 50412817350 |
| 3 BDD scenarios (search, checkout, order status) and the step definitions of the 4 ATDD cases for the coupon end date | `tests/acceptance/`; 3 passed in run 50412817350; TC-F4-ATDD-01 is a strict xfail for DEF-001 |
| JMeter plan, 9 runs, evaluation against test plan section 3.1, own reading of the results | `performance/`, `performance/results/evaluation.md`, `performance/results/interpretation.md`, `performance/verify_results.py` |

I used Claude (an AI assistant) to help write the framework, the tests, the performance scripts and this reflection. The team lead fixed the page objects for OpenCart 4.1.0.4 and landed my work in PR #20; the commit history shows it.

## What I learned

- **Page objects limit the cost of change.** When PR #20 corrected the selectors for 4.1.0.4, only `tests/pages/` changed and the test files did not (25 system tests pass).
- **Boundary cases need the exact data.** The seeded product with stock 5 and the coupon that ends today make a test of an edge, not of the usual case. `TESTENDSTODAY` is rejected, which is DEF-001, and TC-F4-ATDD-01 shows it as a strict xfail that turns red when the defect is fixed.
- **A result needs a second look at the raw data.** `performance/verify_results.py` recomputes 126 values (request count, p95, error rate) from the raw `.jtl` files; all match `summary_per_run.csv`. The first run at 30 users was the slowest on every page and I could not explain it from the machine load at its start.

## What was hard and how I handled it

- Selectors for checkout and the admin order history, because they involve several asynchronous steps. Each step waits for the element it needs.
- Four of my system tests skipped silently in run 50400939092 because the seed variables were missing in CI. PR #23 set them; I now read the skip lines of a run.
- My first upload was nested in a sub-folder (R-19) and my first JMeter plan had four pages, not the six of test plan v1.3.

## What I would do differently

- Read the current test plan before writing a plan or a test, and run the suite against the Docker stack from the first day.
- Put the catalogue test-case ID in each test name when the test is written. Seven system tests still have none because no catalogue case matches them exactly.
- Add a load level above 30 users on an idle machine to find where the response time starts to climb.
