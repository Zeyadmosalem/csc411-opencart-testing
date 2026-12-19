# Test Completion Report – OpenCart 4.1.0.4

**Project:** CSC411 Term Project · **Author:** Zeyad Mohamed Salem (test lead) · **Status:** final draft for team review, written 19 Dec 2026 · **Evidence frozen at:** `main` commit `3339b6b` (PR #20 merge, 18 Dec 2026 22:22 UTC) · **Inputs from:** Moustafa (environment, PHPUnit, coverage, root cause), Abdelrahman (system, acceptance, performance), Osama (decision table, state model, catalogue, defects, traceability)

> **Update of 19 Dec 2026 (decisions).** The test lead decided D1 to D4 on 19 Dec 2026 and D5 stays open; see section 8, "Decisions of the test lead". Where this report says DEF-002, Complete to Canceled, stock on cancel or the guest coupon were open, the decisions now apply.

> **How to read this report.** Every number points to a file path on `main` or to a GitHub Actions run id (repository `Zeyadmosalem/csc411-opencart-testing`). Nothing is estimated. `TODO(owner): ...` marks a gap where the evidence does not exist yet; it is not filled with a guess. Numbers marked "(sum)" or "(derived)" are simple arithmetic on cited numbers. The recommendation in section 8 is **proposed, pending team approval**.

## 1. Summary

| Item | Value |
| --- | --- |
| System under test | OpenCart 4.1.0.4 in Docker Compose (PHP 8.2 + Apache, MySQL 8.0.40), seeded test data (`README.md`, `docker/README.md`) |
| Test period | 6 Dec – 19 Dec 2026 (first merged work PR #1 on 6 Dec; last evidence, the JMeter runs, finished 18 Dec 23:25 per `performance/results/run_info.txt`). The plan allowed execution until 26 Dec (`docs/planning/test-plan.md` section 7) |
| State of `main` | All 21 pull requests merged (PRs #1 to #21); no open pull request when this was written (`gh pr list`). CI on `main` is green on all four jobs: run 50400939092 |
| Defects | 3 in the register: DEF-001 Major, DEF-002 Major (**Accepted risk**, decided by the test lead on 19 Dec 2026), DEF-003 Minor (`defects/defect-register.md` v1.1). 0 Critical. SA-04 and SA-05 were checked at run time and are false positives |
| Not yet executed | 17 designed cases: TC-F4-DT-15 to 19, TC-F5-EP-01 to 10, TC-F6-ST-22 and 23 (section 3) |
| Performance | All three load levels met every criterion of test plan section 3.1 in all 9 runs, on a laptop that was not idle (section 7) |
| Proposed recommendation | **NO-GO for the unmodified release; GO once the conditions in section 8 are met.** Proposed, pending team approval |

## 2. Deviations from the test plan

| Planned (test plan v1.3) | What happened | Reason | Impact |
| --- | --- | --- | --- |
| Performance on six pages: home, category, product, search, cart, checkout (section 3.1) | Done. Abdelrahman's first JMeter plan had four pages; PR #20 aligned it to the six pages and ran 3 runs at each of 1, 10 and 30 users (`performance/README.md`, `performance/results/`) | Plan written before the criteria were fixed (criteria commit 03cfa35, 18 Dec) | None left: criteria were fixed before any run (R-18 in `docs/planning/risk-register.md`) |
| Performance conditions: "other applications closed" (section 3.1) | The laptop was **not idle**: unrelated applications and other Docker stacks kept total CPU at 34–44 % at each run start (`performance/results/interpretation.md`, `machine-state.log`). A run started only when no other container used more than 15 % CPU | Shared team laptop | Figures are "met on this set-up", not a controlled benchmark (section 7) |
| Acceptance: 3 ATDD cases and 3 executable BDD scenarios | 3 pytest-bdd scenarios pass (`tests/results/abdelrahman-functional-summary.txt`). The 4 ATDD cases (`tests/acceptance/features/coupon_dates.feature`) were run over HTTP by `scripts/confirm-def-001.sh`, not by pytest-bdd: the feature has no step definitions (PR #20 text) | Time | ATDD is shown by a log, BDD by a pytest run. The BDD and HTTP-integration tests run locally and in `scripts/run-all.sh`, but **not in the CI jobs** (CI runs `tests/system` only, `.github/workflows/ci.yml`) |
| One command to run the whole functional suite | `scripts/run-all.sh` and `scripts/run-all.ps1` exist on `main` (PR #21). The first version on `main` also called the pytest stage inside the CI PHPUnit job and failed there: run 50376403104 shows doubles 25, component 63, tdd 6, integration 7 all PASS and 2 XFAIL, then `No module named pytest`. PR #21 added `--phpunit-only` and CI now passes (run 50400939092) | The pytest stage needs the Python tools that the CI PHPUnit job does not install | Fixed. A full local `run-all.sh` run that includes the pytest stage has no log in the repository (the log in `test-results/2026-12-18_0320/` predates it and says `SKIP`); CI covers the same suites as two jobs |
| Merge all work to `main` through reviewed PRs | Done, but not in the planned order. PRs #8, #10, #11 and #12 were merged into their parent branches; the stack reached `main` through PR #17. PR #17 was merged at its first push, so three later commits (product 1008, `run-all`, PHPUnit stage switch) reached `main` only through PR #21 (PR #21 text). The README rule "reviewed by one other member" shows a recorded GitHub review only on PRs #6, #7, #8, #10, #11 and #12 (reviewer Osama; `gh pr view`) | Stacked PRs merged out of order (R-17) | No evidence was lost. PRs #17 to #21 were opened under the test lead's account for work by Moustafa and Abdelrahman (commit authors in `git shortlog`) |
| SA-04 and SA-05 rated genuine in the first triage | Verified at run time: not reachable over HTTP, so false positives (`tests/system/test_sa04_sa05_invalid_utf8.py`, `docs/static-analysis/phpstan-triage.md` update of 18 Dec) | `Request::clean()` blanks invalid UTF-8 first | Triage updated; genuine groups are SA-07 to SA-09 only |
| Catalogue, matrix and register as the single record | Osama's catalogue v1.0, matrix v1.0 and register v1.0 were written against CI run 50365841970 (73 passed) and do not include later work: EP/BVA v1.2 (PR #19), TC-F2-EP-06 now running (PR #21), Abdelrahman's 25 system tests and 3 BDD scenarios (PR #20) | Written in parallel on 18 Dec | Counts in `docs/test-design/test-case-catalogue.md` and `docs/traceability/traceability-matrix.md` are lower than the current runs. TODO(osama): refresh both and regenerate the `.xlsx` files with `scripts/md-to-xlsx.py` |

## 3. Exit criteria (test plan section 9)

| Exit criterion | Met? | Evidence |
| --- | --- | --- |
| All planned test cases executed; results recorded with evidence | **No.** 17 designed cases have no execution: TC-F4-DT-15 to 19 (fixed and free-shipping coupons, REQ-08), TC-F5-EP-01 to 10 (checkout conditions, REQ-11), TC-F6-ST-22 and 23 (cancel paths). Derived from the 19 "Not run" rows of catalogue v1.0, minus the 2 password and e-mail length rows that ran in PR #19 (8 of 8 pass, `docs/test-design/ep-bva.md` changelog v1.2; tests in `tests/system/test_epbva_registration.py`, passing in run 50400939092). 4 of Abdelrahman's system tests skipped in run 50400939092 because their seed variables were unset; PR #23 sets them in `ci.yml` (`OC_MIN_QTY_PRODUCT_ID=1001`, `OC_OUT_OF_STOCK_PRODUCT_ID=1004`, `OC_COUPON_VALID=TEST10P`, `OC_COUPON_EXPIRED=TESTEXPIRED`) and CI run 50404548791 shows 0 skipped | `docs/test-design/test-case-catalogue.md` (summary and "Not run" note); run 50400939092 log (4 SKIPPED lines) and run 50404548791 (0 skipped); `tests/results/abdelrahman-functional-summary.txt`. TODO(osama): manual runs of these 17 cases |
| Spec minimums: 10 component, 5 integration, 5 system, 3 acceptance automated | **Yes.** Component 63, integration 7 (PHPUnit) + 2 (HTTP), system 118 tests in the latest CI run (116 passed, 2 xfailed, 0 skipped; run 50404548791), acceptance 3 BDD scenarios (CI) + 4 ATDD cases | Section 4 |
| All EP partitions, selected boundaries, feasible decision rules and valid transitions covered | **Yes, with the exceptions in the line above.** All 90 EP/BVA cases of `ep-bva.md` v1.2 are specified and run (2 expected failures). Decision table: 15 cases run (the 14 of 17 Dec and TC-F4-DT-20, automated, run 19 Dec 2026). State model: all 7 valid transitions pass; 14 invalid transitions run (all accepted, DEF-002); TC-F6-ST-22 and 23 not run. Not designed as a decision-table case: free-shipping coupon (DT-15 to 19 designed, not run) | `docs/test-design/ep-bva.md` coverage summary; `docs/traceability/traceability-matrix.md` section 1; `defects/defect-register.md` |
| White-box coverage measured before and after for 2 functions, gaps explained | **Yes** | `coverage/initial/summary.txt`, `coverage/final/summary.txt`, `coverage/README.md` (section 5) |
| No open Critical defect; every High defect has a root cause or an accepted risk | **Yes.** No Critical defect was found. The register uses Critical / Major / Minor / Trivial, not "High"; both Major defects have a root cause. DEF-003 (Minor) has no separate root-cause write-up (not required: the plan asks for up to 3) | `defects/defect-register.md`, `defects/root-cause-analysis.md` |
| Performance criteria evaluated at all three load levels | **Yes.** 9 runs, all criteria met (caveat on machine load) | `performance/results/evaluation.md` (section 7) |
| Traceability matrix complete from requirements to defects | **Partly.** All 14 requirements have designed cases and a defect column, but the matrix is v1.0 of 18 Dec and predates PRs #19 to #21; it still lists REQ-11 as not run and counts 19 "Not run" rows | `docs/traceability/traceability-matrix.md` sections 2 and 4. TODO(osama): regenerate with the current runs |
| CI: green run and a controlled red run (test plan section 3, "CI" row) | **Yes** | Section 9 |

## 4. Test execution

Counts below are what a file or run shows. "Local" means a run on a team laptop whose log or summary file is on `main`.

| Level | Tool | Spec minimum | Automated | Passed | Failed | Blocked / skipped | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Static – review | Checklist | 10+ findings | – | 15 findings | – | – | `docs/static-analysis/requirements-review.md` (15 rows RR-01 to RR-15) |
| Static – analysis | PHPStan 2.1.33 | Level 6 and 8 | In CI | Level 6: 0 errors | Level 8: 266 findings (report only); 3 genuine groups SA-07, SA-08, SA-09 (SA-04, SA-05 false positives) | – | Run 50400939092 job "Static analysis (PHPStan)"; `ci/evidence/green/run-50371044003-main.log` (266); `docs/static-analysis/phpstan-triage.md` |
| Component | PHPUnit 11.5 | 10 | 63 | 63 | 0 (+1 expected failure TC-F4-CT-15, DEF-001, group `known-defect`) | – | Run 50400939092 job "PHPUnit stages": `component PASS OK (63 tests, 146 assertions)`; also run 50376403104 |
| Test doubles (self-tests) | PHPUnit | – | 25 | 25 | 0 | – | same log: `doubles PASS OK (25 tests, 103 assertions)` |
| Integration (real classes, Docker DB) | PHPUnit | 5 | 7 | 7 | 0 (+1 expected failure TC-F6-IT-08, DEF-002) | – | same log: `integration PASS OK (7 tests, 40 assertions)`; `known-defect XFAIL Tests: 2, Assertions: 6, Failures: 2` |
| Integration (HTTP) | pytest | – | 2 | 2 | 0 | – | `tests/results/abdelrahman-functional-summary.txt` (local, not in CI) |
| TDD | PHPUnit + Git | 3 cycles | 6 tests | 6 | 0 | – | same log: `tdd PASS OK (6 tests, 10 assertions)`. Git history on `main`: 11 commits, 4 red, 4 green, 3 refactor, first red 32e4e20, last refactor fc1f40a (`git log origin/main`) |
| System (browser and HTTP) | pytest + Playwright | 5 | 118 tests in `tests/system` | **116** | 0 | 2 xfailed (TC-F4-BVA-06 = DEF-001; TC-F2-EP-05 = DEF-003), 0 skipped | Run 50404548791 (PR #23): `116 passed, 2 xfailed, 0 skipped` in `tests/system`, plus `tests/acceptance` 3 passed, `tests/http_integration` 2 passed, smoke 2 passed. Earlier run 50400939092 had `112 passed, 4 skipped, 2 xfailed` (seed variables unset) |
| – of which EP/BVA | pytest | – | 90 designed cases (`ep-bva.md` v1.2) | all pass except the 2 xfails | 0 | TC-F2-EP-06 runs since PR #21 (product 1008 seeded) | `docs/test-design/ep-bva.md`; run 50400939092 (no skip for EP-06) |
| – of which Abdelrahman | pytest + Playwright | – | 25 system tests in 7 files | 25 (local, variables set) | 0 | 4 skip in CI | `tests/results/abdelrahman-functional-summary.txt`: 25 passed in 96.20 s |
| – of which SA-04 / SA-05 | pytest | – | 2 | 2 | 0 | – | `tests/system/test_sa04_sa05_invalid_utf8.py`, run 50400939092 |
| Acceptance – BDD | pytest-bdd 8.1.0 | 3 | 3 scenarios (checkout, order status, search) | 3 | 0 | – | `tests/results/abdelrahman-functional-summary.txt` (local, not in CI) |
| Acceptance – ATDD | HTTP script | 3 | 4 cases (`coupon_dates.feature`) | 4 on the patched build; TC-F4-ATDD-01 fails on the release | – | – | `test-results/confirmation/DEF-001-confirmation.txt` |
| Framework smoke | pytest | – | 2 | 2 | 0 | – | `tests/results/abdelrahman-functional-summary.txt` |
| Manual – decision table | Browser | – | 14 cases | 13 | 1 (TC-F4-DT-12 = DEF-001) | – | `defects/defect-register.md`, `docs/test-design/test-case-catalogue.md` |
| Manual – state model | Browser | – | 23 cases | 7 valid transitions | 14 invalid transitions accepted (DEF-002) | 2 not run (TC-F6-ST-22, 23) | same files |
| Exploratory | Browser | – | 1 session, 8 checks (EX-01 to EX-08) | 8 run | no defect registered; EX-05 and EX-07 are open questions | – | `docs/exploratory/exploratory-session-01.md` |
| Performance | JMeter 5.6.3 | 3 load levels | 9 runs (1, 10, 30 users × 3) | all criteria met | 0 | – | `performance/results/` (section 7) |

PHPUnit totals (sum): 25 + 63 + 6 + 7 = 101 passing tests, plus 2 expected-failure tests in the `known-defect` group.

The 2 xfail tests are `xfail(strict=True)` and the CI command adds `-o xfail_strict=true`: they keep the run green only while the defect exists (`ci/README.md`).

## 5. Coverage

### 5.1 Requirements coverage and traceability

Source: `docs/test-design/ep-bva.md` v1.2, `docs/traceability/traceability-matrix.md` v1.0, `docs/test-design/test-case-catalogue.md` v1.0, and the runs of section 4. The matrix and catalogue are older than the runs; where they differ, the run is the later evidence and the row says so.

| Requirement | Executed result | Gap |
| --- | --- | --- |
| REQ-01, REQ-02 (search) | TC-F1-EP-01 to 10 pass; category-limited cases TC-F1-EP-11 to 18 pass (`test_epbva_search.py`, run 50400939092). Abdelrahman's 6 search tests pass | None known |
| REQ-03, REQ-05, REQ-06 (cart quantity, stock) | TC-F3-BVA-01 to 07 pass (`test_epbva_cart_qty.py`); component TC-F2-CT-01, 02, TC-F3-CT-01 to 06; integration TC-F3-IT-02; `Cart::getProducts()` 100 % lines and branches | None known. `Cart::update()` accepts negative values (SA-09), but quantity -1 removes the line and no negative total appears (TC-F3-BVA-01) |
| REQ-04 (options) | TC-F2-EP-01 to 04 pass; TC-F2-EP-06 (text-option pattern, product 1008) passes since PR #21; TC-F2-EP-05 xfail = DEF-003 | None beyond DEF-003. TODO(osama): manual reproduction of DEF-003 |
| REQ-07 (coupon validity) | Decision table 13 pass, 1 fail (DEF-001); BVA-01 to 07: 6 pass, BVA-06 xfail; component TC-F4-CT-01 to 15 and 20 (CT-15 expected failure); integration TC-F4-IT-03, 04, 07; white-box TC-F4-WB-01, 02 | None beyond DEF-001 |
| REQ-08 (coupon amount) | Percentage coupon: TC-F4-DT-01, 02, 13, 14 pass; component TC-F4-CT-16, 17, 19. Fixed amount capped at the eligible cost: TC-F4-CT-18 | **No test of a free-shipping coupon.** `TESTFREESHIP` is seeded (`docker/db/initdb/02-seed.sql` line 127) but no test uses it. TC-F4-DT-15 to 19 are designed and not run (TODO(osama)) |
| REQ-09 (registration) | TC-F7-EP-01 to 06 and BVA-01 to 14 pass; password and e-mail length TC-F7-BVA-15 to 22 pass (8 of 8, PR #19). 28 registration cases in all (sum) | TC-F7-EP-06 cannot isolate length from format (85-character local part, `ep-bva.md` changelog) |
| REQ-10 (lockout) | TC-F7-BVA-23 to 28, TC-F7-EP-07, 08 pass (8 tests) | TC-F7-BVA-27 (exactly 60 minutes) uses the code as oracle: REQ-10 does not define the instant (RR-10) |
| REQ-11 (checkout conditions) | **Partly.** Abdelrahman's `test_checkout_with_empty_cart_redirects_to_cart` and `test_guest_checkout_places_order_and_empties_cart` pass (run 50400939092, marker `REQ-11`); TC-F3-BVA-03 and 06 show checkout blocked below the minimum and above the stock | **TC-F5-EP-01 to 10 are designed and not run**: no negative case for missing addresses, shipping method, payment method or accepted terms. These two system tests have no TC-ID yet (TODO(osama)) |
| REQ-12 (order created) | Manual TC-F6-ST-00 (stock 5 to 4, cart emptied); integration TC-F5-IT-05 (order Pending, stock 5 to 4, one coupon use recorded); system `test_new_order_has_pending_status_in_admin` | The coupon use after two real orders in a row (R-03) is not tested |
| REQ-13 (status workflow) | 7 valid transitions pass; 14 invalid accepted (DEF-002); integration TC-F6-IT-06 passes (cancel restocks 4 to 5 and removes the coupon use), TC-F6-IT-08 expected failure; 3 system workflow tests pass | TC-F6-ST-22, 23 not run; TC-F6-ST-16 (Complete to Canceled) stays invalid by decision D4 of 19 Dec 2026 and the code accepts it (DEF-002, accepted risk); stock subtracted again on un-cancel is the expected behaviour (D3) and matches the observed 5 to 4. REQ-07(e) guest case: TC-F4-DT-20 passes (D2) |
| REQ-14 (reviews) | TC-CAT-BVA-01 to 16 pass (16 tests); 2 further review system tests pass | None known |

**Result:** 14 of 14 requirements have designed cases (matrix section 2). All 14 now have at least one executed result; REQ-11 has only its positive path and the empty-cart check, and REQ-08 lacks the free-shipping case. The matrix v1.0 says 13 of 14 because it predates Abdelrahman's checkout tests.

### 5.2 White-box coverage

Source: `coverage/initial/summary.txt` and `coverage/final/summary.txt` (Xdebug through PHPUnit; initial = the 42 black-box component tests only, final = all 63; `coverage/README.md`).

| Function | Statement before | Statement after | Branch before | Branch after | Remaining gaps |
| --- | --- | --- | --- | --- | --- |
| `Coupon::getCoupon()` (`catalog/model/marketing/coupon.php`, lines 24–94) | 34 / 34 (100.0 %) | 34 / 34 (100.0 %) | 44 / 44 (100.0 %) | 44 / 44 (100.0 %) | None in lines or branches. Paths: 1 of 4096 listed, not used as a target. Two path tests added (TC-F4-WB-01, 02) |
| `Cart::getProducts()` (`system/library/cart/cart.php`, lines 75–308) | 76 / 140 (54.3 %) | 140 / 140 (100.0 %) | 64 / 135 (47.4 %) | 135 / 135 (100.0 %) | Paths 0 of 4096; infeasible paths and one equivalent-condition case explained in `coverage/README.md` |

Reading: `getCoupon()` was already at 100 % before any white-box test and still contains DEF-001, so coverage shows that code ran, not that it is right (`coverage/README.md`; `defects/root-cause-analysis.md`). The EP/BVA system tests do not measure coverage of the SUT.

## 6. Defects

Severity scale in the register: Critical / Major / Minor / Trivial (`defects/defect-register.md` v1.1).

| Severity | Found | Fixed / confirmed | Open | Accepted risk |
| --- | --- | --- | --- | --- |
| Critical | 0 | 0 | 0 | 0 |
| Major | 2 (DEF-001, DEF-002) | DEF-001: fix patch confirmed, **not applied in the 4.1.0.4 release** | DEF-001 (release unfixed), DEF-002 (no fix chosen) | DEF-002: accepted risk, decided by the test lead on 19 Dec 2026 (D1) |
| Minor | 1 (DEF-003) | 0 | 1 | 0 |
| Trivial | 0 | – | – | – |

| ID | Title | Requirement | Severity / priority / status | Test cases | Evidence |
| --- | --- | --- | --- | --- | --- |
| DEF-001 | Coupon is rejected on its end date | REQ-07(b), RR-05, SA-07 | Major / High / Confirmed | TC-F4-DT-12 (manual), TC-F4-BVA-06 (xfail in CI), TC-F4-CT-15 (known-defect) | `defects/evidence/DEF-001-*.png`, `defects/defect-register.md` |
| DEF-002 | Admin accepts all 14 invalid order-status changes; stock moves with them (5 to 4) | REQ-13, RR-08 | Major / Medium / Confirmed | TC-F6-ST-07 to 20 (manual), TC-F6-IT-08 (known-defect) | `defects/evidence/DEF-002-*.png`, register |
| DEF-003 | Add to cart accepts an option value that does not belong to the product; checkout allowed | REQ-04 | Minor / Medium / New (reproduced by the automated test; manual repeat open) | TC-F2-EP-05 (xfail in CI) | `tests/system/test_epbva_option.py`, register |

Not defects: SA-04 and SA-05 (verified false positives, `tests/system/test_sa04_sa05_invalid_utf8.py`), SA-08 (code smell, TC-F4-WB-02 shows the discount is still 12.00), SA-09 (quantity -1 removes the line). Open observations EX-05 (`%` lists the whole catalogue) and EX-07 (add to cart with quantity 0 or `abc` answers "Success" while adding nothing) wait for a team decision (`defects/defect-register.md` section 4). Abdelrahman's tests found no SUT defect (`docs/test-design/pending-defects-abdelrahman.md`).

**Root cause analyses (2 of the 3 allowed):** `defects/root-cause-analysis.md`. DEF-001: a date-only value is compared as a timestamp (`strtotime(date_end) > now`), so the end date is exclusive. DEF-002: no allowed-transition rule in the requirements or in `api/order.addHistory()`, so a status is a free label and stock side effects follow status groups. No third analysis is needed.

**Confirmation and regression.** DEF-001: `patches/DEF-001-coupon-end-date.patch`. `test-results/confirmation/DEF-001-confirmation.txt` shows TC-F4-CT-15 failing before and passing after, ATDD-01 to 04 as expected, 80 PHPUnit tests passing (at fc1f40a) and the other coupon rules (future, disabled, used up, login, minimum) unchanged; it ends by restoring the release, where the defect is back. Osama's manual run on the patched build accepted `TESTENDSTODAY` with a -10.10 discount on the iPhone cart; the register explains why it used a 101.00 cart and the other runs a 100.00 cart (`defects/defect-register.md`). Not done: a manual repeat on the patched build with product 1003 (it would show -10.00), and a re-run of the full system suite against a patched build (TODO(osama)). DEF-002 and DEF-003 have no fix, so no confirmation exists.

## 7. Performance

Criteria were fixed before any run (test plan v1.3 section 3.1, commit 03cfa35, merged with PR #13 at 18 Dec 19:14 UTC). The runs started later the same day at 22:29 and finished at 23:25 by the laptop clock (`performance/results/run_info.txt`), after the merge. Set-up: JMeter 5.6.3 headless, Docker Compose project on port 8090, database reset before each run, 1 s think time, 30 s ramp-up, 300 s steady period, statistics over the steady period only, 3 runs per level (`performance/results/interpretation.md`). Only page HTML is requested, so the figures are server response times.

Worst p95 across the 3 runs against the limit of section 3.1 (ms), from `performance/results/summary_per_level.csv`:

| Page | 1 user | 10 users | 30 users |
| --- | --- | --- | --- |
| Home | 141 / 800 | 258 / 1500 | 583 / 3000 |
| Category | 188 / 1000 | 273 / 2000 | 712 / 3500 |
| Product | 229 / 1000 | 246 / 2000 | 546 / 3500 |
| Search | 172 / 1200 | 246 / 2500 | 572 / 4000 |
| Cart | 180 / 1000 | 277 / 2000 | 653 / 3500 |
| Checkout (page load) | 178 / 1500 | 245 / 3000 | 569 / 5000 |

Whole-run criteria, one value per run (`performance/results/evaluation.md`, `summary_per_run.csv`):

| Load level | Users | Requests in steady period (runs 1 / 2 / 3) | Error rate | Throughput req/s (runs 1 / 2 / 3), minimum | Criterion met? |
| --- | --- | --- | --- | --- | --- |
| Low | 1 | 268 / 270 / 269 | 0 % in all runs (limit 0 %) | 0.90 / 0.90 / 0.90, minimum 0.5 | **Met** |
| Medium | 10 | 2644 / 2609 / 2651 | 0 % (limit 1 %) | 8.84 / 8.73 / 8.87, minimum 5 | **Met** |
| High | 30 | 7066 / 7229 / 7300 | 0 % (limit 2 %) | 23.62 / 24.16 / 24.41, minimum 15 | **Met** |

In total 30,306 requests (derived: sum of the nine `ALL` rows of `summary_per_run.csv`) gave no HTTP error or failed assertion.

**Interpretation** (`performance/results/interpretation.md`):

- Spread between the three runs is largest at 30 users, up to 224 ms on Category (p95 712, 578, 488 ms), still small against the 3500 ms limit. At 1 and 10 users the spread is at most 62 and 65 ms (`evaluation.md`).
- The worst p95 is about 23 % of its limit at 1 user, 14 % at 10 users and 20 % at 30 users. The limits were set loose for a laptop, so the data says the storefront was not near saturation at 30 users; it does not say where saturation starts, because no higher load was tested.
- Throughput follows the think-time model (about 0.9 req/s per user), so the system did not queue.
- At 30 users run 1 was the slowest on every page (Home p95 583, 494, 433 ms); the cause was not investigated (warm-up or other work on the laptop).
- No bottleneck page stands out: at 30 users the mean p95 of Category (593 ms) is the highest and the other five pages lie between 503 and 574 ms (`summary_per_level.csv`).
- **Limits:** one shared laptop, not idle, so judge "met on this set-up" only. Page-load GETs plus one add to cart per user; no order placement, login or admin load. Zero errors and large margins mean the criteria could not discriminate. No defect was found by the performance runs. Risks R-10, R-14 and R-18 of the register can move on this evidence (section 8).

## 8. Residual risks and go/no-go

Source: `docs/planning/risk-register.md` v1.4 (19 Dec 2026), which now carries these statuses (v1.3 was written before PRs #17 to #21 landed). The "Status now" column below is the report's reading of the evidence; where it differs from the register, the register v1.4 is newer.

| Risk | Level (L×I) | Status now | Why it remains | Mitigation for release |
| --- | --- | --- | --- | --- |
| R-02 Invalid coupon accepted or valid one rejected | 9 High | Occurred (DEF-001) | Release 4.1.0.4 rejects a coupon on its last day | Apply `patches/DEF-001-coupon-end-date.patch` (confirmed), or tell shop owners to set the end date one day late |
| R-07 Order status moves to an illogical state | 6 Medium | **Accepted** (DEF-002, D1, 19 Dec 2026) | No transition rule; stock changes with it | Accepted by the test lead: standard OpenCart design, admin-only, no customer-facing exploit; revisit if status changes are ever exposed to non-admins. The allowed-transition check proposed in the RCA stays optional |
| R-01 Wrong coupon discount | 6 Medium | Open | Free-shipping coupon has no test; fixed-amount and percentage covered at component level | Run TC-F4-DT-15 to 19 (TODO(osama)) |
| R-03 Coupon reuse until order confirmed | 6 Medium | Partly covered | TC-F5-IT-05 and TC-F6-IT-06 pass (use recorded, removed on cancel); two real orders in a row not tested | One system case (TODO(osama)) |
| R-06 Checkout conditions | 4 Medium | Open for REQ-11 | TC-F5-EP-01 to 10 not run; only the empty cart, success path, minimum and stock are tested | Run TC-F5-EP-01 to 10 (TODO(osama)) |
| R-08 Registration limits | 4 Medium | Mitigated | TC-F7-BVA-15 to 22 pass (PR #19, run 50400939092) | None |
| R-04, R-05, R-09 Stock, cart totals, lockout | 6, 6, 4 | Mitigated | Tests pass (section 5.1) | None |
| R-10, R-14, R-18 Performance and its noise | 4 Medium each | Evidence in hand | Criteria met in 9 runs; laptop not idle; criteria committed before the runs | State the caveat when quoting the numbers |
| R-12 Environment differs between laptops | 6 Medium | Mitigated | The same stack runs in CI from a clean reset (run 50400939092) | None |
| R-16 Docker fails on a team machine | 6 Medium | Open, unverified | The problem was reported by the team; no log is in the repository | TODO(team): affected member confirms the suite runs |
| R-17 Stacked PRs landed on the wrong base | 9 High | Occurred, resolved | All work is on `main` now (PRs #17, #21); three commits needed a follow-up PR | None needed; lesson in section 10 |
| R-19 Nested upload clashes with repo layout | 4 Medium | Resolved | Flattened by PR #20 | None |
| R-20 Design documents drift | 6 Medium | Closed (v1.4) | Catalogue, matrix, register v1.1 regenerated or updated on 19 Dec 2026; `python scripts/md-to-xlsx.py --check` passes | Keep the check in the PR routine |
| R-21 Submission date unconfirmed | 6 Medium | Open | "Assumed Wed 30 Dec" in `docs/planning/team-brief.md` and test plan section 7; no written confirmation (D5) | TODO(zeyad): send the question below to the TA |
| Not in the register | – | – | 4 Abdelrahman tests skip in CI, and BDD and HTTP-integration tests are not in a CI job, so a regression there would not turn CI red | Set the seed variables in `ci.yml` and add the stages (follow-up, not done) |

### Proposed recommendation (proposed, pending team approval)

**Proposed: NO-GO for OpenCart 4.1.0.4 as released; GO if the three conditions below are met.** This is a reasoned proposal from the evidence; the team decides.

Reasons for withholding GO on the unmodified release:

1. **DEF-001 (Major, High priority) affects revenue directly.** Any customer using a coupon on its last day is refused. It reproduces in the release (manual run, CI strict xfail, component test), has a root cause, and a patch exists and was confirmed. It is not fixed in 4.1.0.4 itself.
2. **DEF-002 (Major, Medium priority)** lets an administrator re-open a canceled order or move a completed one back to Pending, and stock changes with it. It needs admin rights. **The test lead accepted it as a risk on 19 Dec 2026 (D1)**, so it no longer blocks a GO.
3. **17 designed cases are unexecuted**, including all negative checkout cases (REQ-11) and the free-shipping coupon (REQ-08). Two requirements are therefore only partly verified. The exit criterion "all planned test cases executed" is not met.

Evidence in favour of GO once those are handled: no Critical defect; both Major defects have a root cause; all 14 requirements have executed results; white-box coverage of both target functions is 100 % lines and branches; all PHPUnit stages and 112 system tests pass in CI with only the 2 known-defect expected failures; all performance criteria are met up to 30 users.

Conditions for a GO:

- **C1.** Apply the DEF-001 patch (or document the end-date workaround for shop owners) and repeat the coupon system tests on the patched build.
- **C2. Recorded (DEF-002 accepted risk).** The test lead accepted DEF-002 as an administrator-only risk on 19 Dec 2026 (D1); the register and the risk register v1.4 carry it. Condition met.
- **C3.** Run the 17 unexecuted cases (TC-F4-DT-15 to 19, TC-F5-EP-01 to 10, TC-F6-ST-22, 23) and record any defect they find; or the team accepts the risk of REQ-08 free shipping and REQ-11 negative paths in writing.

A new Critical or Major defect from C3 would change this proposal.

### Decisions of the test lead (19 Dec 2026)

Decided by the test lead on 19 Dec 2026 and recorded as team decisions in `defects/defect-register.md` v1.1 section 4, `docs/test-design/state-model.md` v1.1 section 7, `docs/test-design/decision-table.md` v1.2 section 6 and `docs/planning/requirements.md` v1.2.

| ID | Decision | Effect | Status |
| --- | --- | --- | --- |
| D1 | **DEF-002 (any order status transition accepted, RR-08) is an accepted risk.** Rationale: standard OpenCart design, admin-only action, no customer-facing exploit. Residual risk documented; revisit if the shop ever exposes status changes to non-admins | Register status Accepted risk, severity Major kept; R-07 Accepted; go/no-go condition C2 recorded | Resolved |
| D2 | **Guest on a per-customer coupon (REQ-07e):** the per-customer limit does not apply to a guest, who has no uses; the coupon is accepted | TC-F4-DT-20 added, automated (`tests/system/test_dt_guest_coupon.py`) and run on 19 Dec 2026 on a private Docker stack: actual behaviour **accepted, discount -10.00 on 100.00**, equal to the decision. Not a defect. Observation: a guest can reuse such a coupon without limit | Resolved |
| D3 | **Stock on cancel, then un-cancel:** expected behaviour is that the stock is subtracted again when an order returns from Canceled to a processing status | DEF-002 evidence (stock 5 to 4 on Canceled to Pending, Processing, Shipped, Complete) shows OpenCart does this, so the behaviour is consistent with the decision; REQ-13 note in `requirements.md` v1.2 | Resolved |
| D4 | **Complete to Canceled stays invalid** per REQ-13 (Canceled only from Pending, Processing, Shipped) | TC-F6-ST-16 expects "rejected"; that OpenCart accepts it is covered by DEF-002 (accepted risk) | Resolved |
| D5 | **Submission date:** unconfirmed, cannot be decided here. Assumed Wed 30 Dec 2026 | TODO(zeyad): ask the TA (text below) | Open |

**Ready-to-send question for the TA (D5):** "Could you please confirm the exact submission date and time for the CSC411 term project? Our plan assumes Wednesday 30 December 2026."

**Counts for TC-F4-DT-20 (run of 19 Dec 2026, own Docker stack, OpenCart 4.1.0.4, seed baseline):** the new test passes alone (1 passed); `tests/system` with the CI seed variables: 117 passed, 2 xfailed, 0 failed, 0 xpassed, 0 skipped (the 116 passed and 2 xfailed of CI run 50406663793 plus TC-F4-DT-20). A first full local run gave 114 passed, 2 xfailed and 3 errors in `test_order_workflow_system.py`; the same file passed 3 of 3 when run alone and the full run was repeated with 0 errors, so the errors were not reproduced and are noted here rather than explained.

## 9. CI evidence

Pipeline: `.github/workflows/ci.yml`, described in `ci/README.md`. Four jobs: PHPStan (level 6 must pass, level 8 report only), Python tooling, PHPUnit stages (switched on by the repository variable `ENABLE_PHPUNIT_STAGE=true`, set 18 Dec 22:12 UTC per `gh variable list`), Docker system tests (strict xfail). A failure in an earlier job stops later jobs through `needs:`.

| Run | Date (UTC) | Result | Link / id | Evidence file |
| --- | --- | --- | --- | --- |
| Green on `main`, all four jobs (merge of PR #20) | 18 Dec 2026 22:23 | **Passed**: PHPStan, tooling, PHPUnit (`RESULT: PASS`: doubles 25, component 63, tdd 6, integration 7, known-defect XFAIL 2), system `112 passed, 4 skipped, 2 xfailed` | run 50400939092 | `gh run view 50400939092 --log` |
| Green on `main` (merge of PR #16; PHPUnit job skipped by design) | 18 Dec 2026 | **Passed**: system `73 passed, 2 xfailed, 1 skipped` | run 50371044003 | `ci/evidence/green/run-50371044003-main.log` |
| Controlled red run, branch `ci/controlled-failure` (commit 0ff7524) | 18 Dec 2026 | **Failed** at the system job: `1 failed, 72 passed, 1 skipped, 2 xfailed`; PHPStan and tooling passed; `AssertionError` at `tests/system/test_epbva_search.py:43` (TC-F1-EP-09, one deliberately wrong expectation). Branch not merged | run 50371172157 | `ci/evidence/red/run-50371172157-controlled-failure.log` |
| `main` after PR #17 merge | 18 Dec 2026 | **Failed**: all PHPUnit suites passed, then the old `run-all.sh` failed on `No module named pytest`; fixed by PR #21 | run 50376403104 | `gh run view 50376403104 --log` |

Run 50400803789 (merge of PR #21) was cancelled by the next push to `main`, not failed (concurrency group with `cancel-in-progress`, `ci/README.md`). The logs are the primary evidence; no screenshots of the Actions pages were saved. Run links are in `ci/evidence/README.md`.

## 10. Limitations and lessons

- **Environment.** All runs are on one laptop or one GitHub runner, Chromium only, default settings, no real payment or e-mail. Performance used the laptop while it was shared (section 7).
- **Manual evidence.** The decision-table and state-model runs and the DEF-001/DEF-002 reproductions are by one person with screenshots. EX-07 in the exploratory notes was run by an AI assistant and says so; Osama repeated the other checks by hand (`docs/exploratory/exploratory-session-01.md`).
- **Oracles.** TC-F7-BVA-27 uses the code as oracle because REQ-10 does not define the instant.
- **Documents lag the runs.** Catalogue, matrix and register were v1.0 of 18 Dec; v1.1 of 19 Dec adds the decisions D1 to D4 and TC-F4-DT-20 but still does not list every run of PRs #19 to #21 (see section 2). The risk register is v1.4.
- **AI assistance.** The test lead used an AI assistant (Claude) to draft tests, notes and this report; the commit history shows it. Numbers were checked against run logs and files before use.
- **What was not verified here.** The R-16 Docker start problem (no log); a full local `scripts/run-all.sh` run including the pytest stage (no log on `main`); the exact submission date.
- **Lessons.** (1) Boundary analysis found DEF-001 where 100 % coverage did not. (2) Verify a static-analysis "genuine" finding at run time before logging a defect (SA-04, SA-05). (3) Strict `xfail` shows a known defect in CI without hiding it. (4) Merge stacked PRs bottom-up and check that the branch is an ancestor of `main` afterwards (R-17). (5) Fix numeric criteria before measuring (done, R-18). (6) Set the seed variables of environment-dependent tests in CI, or they skip silently (4 tests did).

## 11. Team contributions

Evidence is from `README.md`, `git shortlog` on `main` (Zeyad 57 commits, Moustafa-G 25 plus 2 under another spelling of his name, OsamaRafaat 9, 1 by Claude) and the merged PRs. Commit counts are not a measure of effort.

| Member | Delivered (files, PRs) |
| --- | --- |
| Zeyad Mohamed Salem | Requirements v1.1, test plan v1.3, risk register v1.3, requirements review (15 findings), PHPStan level 6 and 8 with triage, EP/BVA design v1.2 (90 cases) and its automation, CI pipeline and controlled red run, completion report. PRs #1, #2, #3, #13, #14, #15, #16, #18, #19 |
| Moustafa Gaballa Abdelhamid | Docker environment and seed data (PR #6), test doubles (PR #7), component, integration and TDD tests (PRs #8, #10, #11), white-box coverage, one-command suite, root cause analysis (PR #12), landed on `main` via #17 and #21 |
| Abdelrahman Ashraf Mohamed | Playwright framework and page objects, 25 system tests, 3 BDD scenarios, 2 HTTP integration tests, six-page JMeter plan, 9 runs and evaluation (PR #20); reflection `report/reflections/abdelrahman.md` |
| Osama Rafat Saad | Decision table (PR #4), state model (PR #5), catalogue, traceability matrix, defect register, DEF-001 and DEF-002 evidence, exploratory session (PR #9); reviewer of Moustafa's PRs #6, #7, #8, #10, #11 and #12 |

Reflections: `report/reflections/zeyad.md`, `abdelrahman.md` and `moustafa.md` exist. TODO(osama): `report/reflections/osama.md`. Template: `report/reflections/TEMPLATE.md`.

## Appendix – team retrospective (for the team to fill)

Each member adds two or three evidence-based points under their own name; the lead merges them. The first column is a prompt, not a conclusion.

| Topic | What went well | What to change | Action for next time | Owner |
| --- | --- | --- | --- | --- |
| Planning and scope | TODO(team) | TODO(team) | TODO(team) | Zeyad |
| Environment (Docker, reset, seed data) | One `docker compose` stack (OpenCart 4.1.0.4, MySQL 8.0.40) and one seed reset served local runs and CI alike (R-12 closed). On 19 Dec 2026 a fresh clone of `main` (c75a603) on Moustafa's Windows laptop ran `scripts/run-all.ps1` end to end: Docker started first time on port 8080 (first run 9 min with image build, 3 min after), PHPUnit 25/63/6/7 passed, known-defect XFAIL 2, pytest 116 passed, 4 skipped, 2 xfailed; with the seed variables and suites of CI added to `run-all` the same laptop gives 124 passed, 2 xfailed, 0 skipped | R-16: no Docker start failure seen on this machine. The only port-8080 problem was early: binding `127.0.0.1:8080:80` clashed with the WSL relay, fixed before PR #6 by keeping the plain `8080:80` mapping. Local runs skipped 4 tests because `run-all` did not set the seed variables CI sets, and a missing Playwright browser failed the run with a long error | Check prerequisites inside the one-command script (Python packages, PR #25) and give it the same seed variables and suites as CI; agree seed data and environment variables in week 1 | Moustafa |
| Test design and technique use | TODO(team) | TODO(team) | TODO(team) | Zeyad, Osama |
| Automation and CI | TODO(team) | TODO(team) | TODO(team) | Zeyad, Abdelrahman |
| Branching and merging (R-17, R-19) | TODO(team) | TODO(team) | TODO(team) | all |
| Performance testing | TODO(team) | TODO(team) | TODO(team) | Abdelrahman |
| Defects and root cause | TODO(team) | TODO(team) | TODO(team) | Osama, Moustafa |
| Communication and time (R-13, R-21) | TODO(team) | TODO(team) | TODO(team) | all |
