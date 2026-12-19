# Test Completion Report – OpenCart 4.1.0.4

**Project:** CSC411 Term Project · **Author:** Zeyad Mohamed Salem (test lead) · **Status:** final draft for team review, written 19 Dec 2026 and refreshed 19 Dec 2026 · **Submission:** Sunday 20 Dec 2026 (D5) · **Evidence frozen at:** `main` commit `c75a603` (PR #25 merge, 18 Dec 2026 23:45 UTC; CI run 50412817350). Some rows still cite the earlier runs 50400939092 and 50404548791 where the text says so · **Inputs from:** Moustafa (environment, PHPUnit, coverage, root cause), Abdelrahman (system, acceptance, performance), Osama (decision table, state model, catalogue, defects, traceability)

> **Update of 19 Dec 2026 (decisions).** The test lead decided D1 to D5 on 19 Dec 2026, and D6 to D8 later the same day; see section 8, "Decisions of the test lead". Where this report says DEF-002, Complete to Canceled, stock on cancel, the guest coupon or the submission date were open, the decisions now apply. The submission date is **Sunday 20 Dec 2026**: every `TODO(owner)` below that is still open is due **before submission on 20 Dec 2026**.
>
> **Update of 19 Dec 2026 (the 17 unexecuted cases were run).** PR #34 executes TC-F4-DT-15 to 19, TC-F5-EP-01 to 10 and TC-F6-ST-22 and 23 (run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead); evidence in `test-results/manual-17/`) and the system case for R-03: all Pass. Counts, section 3, 5.1, 8 and the "Known gaps" table below carry the results. The test lead then decided the two wording questions (D6, D7: both cases stay Pass, no defect) and registered the candidate defect as DEF-004 (D8; `docs/test-design/pending-defects-zeyad.md`, `defects/defect-register.md` v1.2). Go/no-go is unchanged.
>
> **Repository state (19 Dec 2026, checked with `gh`).** `main` is protected since 19 Dec 2026: a pull request with 1 approving review and 4 required status checks (the four CI jobs) is needed, and force-pushes and branch deletion are off; the rules are not enforced for repository administrators (`gh api .../branches/main/protection`). Open items are tracked in GitHub issues #27 (Osama), #28 (Moustafa), #29 (Abdelrahman) and #30 (team status). The issue texts still say "by Sat 26 Dec"; that date is replaced by the submission date of 20 Dec (each issue carries a comment of the test lead of 19 Dec 2026 that says so). Every open item is listed in "Known gaps at submission (20 Dec 2026)", after section 8.

> **How to read this report.** Every number points to a file path on `main` or to a GitHub Actions run id (repository `Zeyadmosalem/csc411-opencart-testing`). Nothing is estimated. `TODO(owner): ...` marks a gap where the evidence does not exist yet; it is not filled with a guess. Numbers marked "(sum)" or "(derived)" are simple arithmetic on cited numbers. The recommendation in section 8 is **proposed, pending team approval**.

## 1. Summary

| Item | Value |
| --- | --- |
| System under test | OpenCart 4.1.0.4 in Docker Compose (PHP 8.2 + Apache, MySQL 8.0.40), seeded test data (`README.md`, `docker/README.md`) |
| Test period | 6 Dec – 19 Dec 2026 (first merged work PR #1 on 6 Dec; last evidence, the JMeter runs, finished 18 Dec 23:25 per `performance/results/run_info.txt`). Submission is Sunday 20 Dec 2026 (D5), earlier than the 30 Dec assumed in `docs/planning/test-plan.md` section 7 up to v1.3, so the outstanding manual runs must be done before 20 Dec |
| State of `main` | All pull requests #1 to #26 and #31 are merged (`gh pr list`); #31 (Osama, DEF-003 manual reproduction) was merged on 19 Dec 2026 by the test lead with the owner override, after its CI passed and without a second member's approval; this report's own PR is #32. CI on `main` was green on all four jobs at run 50412817350 (merge of PR #25, commit `c75a603`, before #31): PHPUnit stages pass, system tests 117 passed + 2 xfailed + 0 skipped, acceptance 3 passed, HTTP integration 2 passed, smoke 2 passed. `main` is branch-protected (see the note at the top). Open items are tracked in issues #27 to #30 |
| Defects | 4 in the register: DEF-001 Major, DEF-002 Major (**Accepted risk**, decided by the test lead on 19 Dec 2026), DEF-003 Minor, DEF-004 Minor (free-shipping coupon leaves the fixed Eco Tax on the shipping for a UK address; registered by the test lead on 19 Dec 2026, not fixed) (`defects/defect-register.md` v1.2). 0 Critical. SA-04 and SA-05 were checked at run time and are false positives |
| Not yet executed | None of the specified cases. The 17 cases TC-F4-DT-15 to 19, TC-F5-EP-01 to 10, TC-F6-ST-22 and 23 were run on 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead) (PR #34): **17 Pass**, 0 Fail, 0 blocked, evidence `test-results/manual-17/`. Catalogue v1.2 counts: 110 Pass, 15 Fail (14 invalid transitions accepted, DEF-002; TC-F4-DT-12, DEF-001), 2 Fail (expected), 1 Skipped (blocked), 2 Not run (the planned password and e-mail length rows, which section 3 records as run in PR #19 but the catalogue rows still say planned). Go/no-go condition C3 is met by these runs (section 8). Decided by the test lead on 19 Dec 2026: the two wording questions (D6, D7; both Pass, no defect) and DEF-004 (D8); other open items are in "Known gaps at submission (20 Dec 2026)" |
| Performance | All three load levels met every criterion of test plan section 3.1 in all 9 runs, on a laptop that was not idle (section 7) |
| Proposed recommendation | **NO-GO for the unmodified release; GO once the conditions in section 8 are met.** Proposed, pending team approval |

## 2. Deviations from the test plan

| Planned (test plan v1.3) | What happened | Reason | Impact |
| --- | --- | --- | --- |
| Performance on six pages: home, category, product, search, cart, checkout (section 3.1) | Done. Abdelrahman's first JMeter plan had four pages; PR #20 aligned it to the six pages and ran 3 runs at each of 1, 10 and 30 users (`performance/README.md`, `performance/results/`) | Plan written before the criteria were fixed (criteria commit 03cfa35, 18 Dec) | None left: criteria were fixed before any run (R-18 in `docs/planning/risk-register.md`) |
| Performance conditions: "other applications closed" (section 3.1) | The laptop was **not idle**: unrelated applications and other Docker stacks kept total CPU at 34–44 % at each run start (`performance/results/interpretation.md`, `machine-state.log`). A run started only when no other container used more than 15 % CPU | Shared team laptop | Figures are "met on this set-up", not a controlled benchmark (section 7) |
| Acceptance: 3 ATDD cases and 3 executable BDD scenarios | 3 pytest-bdd scenarios pass (`tests/results/abdelrahman-functional-summary.txt`). The 4 ATDD cases (`tests/acceptance/features/coupon_dates.feature`) were run over HTTP by `scripts/confirm-def-001.sh`, not by pytest-bdd: the feature has no step definitions (PR #20 text) | Time | ATDD is shown by a log, BDD by a pytest run. Since PR #23 the BDD, HTTP-integration and smoke tests also run in the CI system job (run 50412817350: 3, 2 and 2 passed; `.github/workflows/ci.yml`) and in `scripts/run-all.sh`. The ATDD feature still has no step definitions (issue #29, Abdelrahman) |
| One command to run the whole functional suite | `scripts/run-all.sh` and `scripts/run-all.ps1` exist on `main` (PR #21). The first version on `main` also called the pytest stage inside the CI PHPUnit job and failed there: run 50376403104 shows doubles 25, component 63, tdd 6, integration 7 all PASS and 2 XFAIL, then `No module named pytest`. PR #21 added `--phpunit-only` and CI now passes (run 50400939092) | The pytest stage needs the Python tools that the CI PHPUnit job does not install | Fixed. A full local `run-all.sh` run that includes the pytest stage has no log in the repository (the log in `test-results/2026-12-18_0320/` predates it and says `SKIP`); CI covers the same suites as two jobs |
| Merge all work to `main` through reviewed PRs | Done, but not in the planned order. PRs #8, #10, #11 and #12 were merged into their parent branches; the stack reached `main` through PR #17. PR #17 was merged at its first push, so three later commits (product 1008, `run-all`, PHPUnit stage switch) reached `main` only through PR #21 (PR #21 text). The README rule "reviewed by one other member" shows a recorded GitHub review only on PRs #6, #7, #8, #10, #11 and #12 (reviewer Osama; `gh pr view`): 20 of the 26 merged PRs have no review. Since 19 Dec 2026 `main` requires a pull request and 1 approving review | Stacked PRs merged out of order (R-17) | No evidence was lost. PRs #17 to #21 were opened under the test lead's account for work by Moustafa and Abdelrahman (commit authors in `git shortlog`) |
| SA-04 and SA-05 rated genuine in the first triage | Verified at run time: not reachable over HTTP, so false positives (`tests/system/test_sa04_sa05_invalid_utf8.py`, `docs/static-analysis/phpstan-triage.md` update of 18 Dec) | `Request::clean()` blanks invalid UTF-8 first | Triage updated; genuine groups are SA-07 to SA-09 only |
| Catalogue, matrix and register as the single record | Osama's catalogue v1.0, matrix v1.0 and register v1.0 were written against CI run 50365841970 (73 passed) and do not include later work: EP/BVA v1.2 (PR #19), TC-F2-EP-06 now running (PR #21), Abdelrahman's 25 system tests and 3 BDD scenarios (PR #20) | Written in parallel on 18 Dec | Counts in `docs/test-design/test-case-catalogue.md` and `docs/traceability/traceability-matrix.md` were lower than the current runs. Catalogue v1.2 and matrix v1.2 (PR #34, 19 Dec 2026) carry the 17 new runs and the `.xlsx` files were regenerated; the catalogue rows for the other runs of PRs #19 to #21 are still not refreshed (known gap 6) |

## 3. Exit criteria (test plan section 9)

| Exit criterion | Met? | Evidence |
| --- | --- | --- |
| All planned test cases executed; results recorded with evidence | **Yes for the 17 cases that had no execution** (run 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead), PR #34): TC-F4-DT-15 to 19 (fixed and free-shipping coupons, REQ-08), TC-F5-EP-01 to 10 (checkout conditions, REQ-11), TC-F6-ST-22 and 23 (cancel paths): 17 Pass, with two wording decisions made by the test lead on 19 Dec 2026 (D6: TC-F4-DT-18, the offsetting free-shipping coupon line counts as removing the charge; D7: TC-F5-EP-09, a disabled Confirm button with no order created satisfies the requirement; both stay Pass, no defect) and one defect registered from the same run (DEF-004, fixed Eco Tax on the shipping, D8; `docs/test-design/pending-defects-zeyad.md`). They were derived from the 19 "Not run" rows of catalogue v1.0, minus the 2 password and e-mail length rows that ran in PR #19 (8 of 8 pass, `docs/test-design/ep-bva.md` changelog v1.2; tests in `tests/system/test_epbva_registration.py`, passing in run 50400939092). 4 of Abdelrahman's system tests skipped in run 50400939092 because their seed variables were unset; PR #23 sets them in `ci.yml` (`OC_MIN_QTY_PRODUCT_ID=1001`, `OC_OUT_OF_STOCK_PRODUCT_ID=1004`, `OC_COUPON_VALID=TEST10P`, `OC_COUPON_EXPIRED=TESTEXPIRED`) and CI run 50404548791 shows 0 skipped | `docs/test-design/test-case-catalogue.md` v1.2 (summary, "Results of the 17 cases"); `test-results/manual-17/README.md`; run 50400939092 log (4 SKIPPED lines) and run 50404548791 (0 skipped); `tests/results/abdelrahman-functional-summary.txt` |
| Spec minimums: 10 component, 5 integration, 5 system, 3 acceptance automated | **Yes.** Component 63, integration 7 (PHPUnit) + 2 (HTTP), system 119 tests in the latest CI run (117 passed, 2 xfailed, 0 skipped; run 50412817350, which includes TC-F4-DT-20), acceptance 3 BDD scenarios (CI) + 4 ATDD cases | Section 4 |
| All EP partitions, selected boundaries, feasible decision rules and valid transitions covered | **Yes.** All 90 EP/BVA cases of `ep-bva.md` v1.2 are specified and run (2 expected failures). Decision table: 20 cases run (the 14 of 17 Dec, TC-F4-DT-20, and TC-F4-DT-15 to 19 run 19 Dec 2026). State model: all 7 valid transitions pass; 14 invalid transitions run (all accepted, DEF-002); TC-F6-ST-22 and 23 pass (19 Dec 2026). The free-shipping coupon is covered by TC-F4-DT-18 and 19 | `docs/test-design/ep-bva.md` coverage summary; `docs/traceability/traceability-matrix.md` section 1; `defects/defect-register.md` |
| White-box coverage measured before and after for 2 functions, gaps explained | **Yes** | `coverage/initial/summary.txt`, `coverage/final/summary.txt`, `coverage/README.md` (section 5) |
| No open Critical defect; every High defect has a root cause or an accepted risk | **Yes.** No Critical defect was found. The register uses Critical / Major / Minor / Trivial, not "High"; both Major defects have a root cause. DEF-003 and DEF-004 (both Minor) have no separate root-cause write-up (not required: the plan asks for up to 3) | `defects/defect-register.md`, `defects/root-cause-analysis.md` |
| Performance criteria evaluated at all three load levels | **Yes.** 9 runs, all criteria met (caveat on machine load) | `performance/results/evaluation.md` (section 7) |
| Traceability matrix complete from requirements to defects | **Mostly.** All 14 requirements have designed cases, executed results and a defect column. Matrix v1.2 and catalogue v1.2 were regenerated on 19 Dec 2026 with the 17 runs (`python scripts/md-to-xlsx.py --check` passes); REQ-08, REQ-11 and REQ-13 no longer show "Not run"; the catalogue counts 2 "Not run" rows (planned password and e-mail length) | `docs/traceability/traceability-matrix.md` sections 1b, 2 and 4. Not refreshed: the catalogue rows for runs of PRs #19 to #21 other than the 17 cases (known gap 6) |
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
| Integration (HTTP) | pytest | – | 2 | 2 | 0 | – | `tests/results/abdelrahman-functional-summary.txt` (local); CI run 50412817350: `2 passed` |
| TDD | PHPUnit + Git | 3 cycles | 6 tests | 6 | 0 | – | same log: `tdd PASS OK (6 tests, 10 assertions)`. Git history on `main`: 11 commits, 4 red, 4 green, 3 refactor, first red 32e4e20, last refactor fc1f40a (`git log origin/main`) |
| System (browser and HTTP) | pytest + Playwright | 5 | 138 tests in `tests/system` (119 on `main` + 19 of PR #34) | **136** (local full run of 19 Dec 2026 on the PR #34 branch; `test-results/manual-17/full-suite-system.txt`) | 0 | 2 xfailed (TC-F4-BVA-06 = DEF-001; TC-F2-EP-05 = DEF-003), 0 skipped | CI run 50518743510 of PR #34: `136 passed, 2 xfailed, 0 skipped` (section 9). Before it, latest `main` run 50412817350 (merge of PR #25): `117 passed, 2 xfailed, 0 skipped` in `tests/system` (includes TC-F4-DT-20), plus `tests/acceptance` 3 passed, `tests/http_integration` 2 passed, smoke 2 passed. Run 50404548791 (PR #23) had `116 passed, 2 xfailed, 0 skipped`; run 50400939092 had `112 passed, 4 skipped, 2 xfailed` (seed variables unset) |
| – of which EP/BVA | pytest | – | 90 designed cases (`ep-bva.md` v1.2) | all pass except the 2 xfails | 0 | TC-F2-EP-06 runs since PR #21 (product 1008 seeded) | `docs/test-design/ep-bva.md`; run 50400939092 (no skip for EP-06) |
| – of which Abdelrahman | pytest + Playwright | – | 25 system tests in 7 files | 25 (local, variables set) | 0 | 4 skipped in run 50400939092; 0 skipped since PR #23 | `tests/results/abdelrahman-functional-summary.txt`: 25 passed in 96.20 s |
| – of which SA-04 / SA-05 | pytest | – | 2 | 2 | 0 | – | `tests/system/test_sa04_sa05_invalid_utf8.py`, run 50400939092 |
| – of which the 17 cases and R-03 (PR #34) | pytest + Playwright | – | 19 tests: 17 cases, a second TC-F4-DT-18 test with a UK address, the R-03 case | 19 | 0 | – | `tests/system/test_manual17_*.py`; `test-results/manual-17/` (run 19 Dec 2026 by Claude (AI assistant) for Zeyad (test lead)) |
| Acceptance – BDD | pytest-bdd 8.1.0 | 3 | 3 scenarios (checkout, order status, search) | 3 | 0 | – | `tests/results/abdelrahman-functional-summary.txt` (local); CI run 50412817350: `3 passed` |
| Acceptance – ATDD | HTTP script | 3 | 4 cases (`coupon_dates.feature`) | 4 on the patched build; TC-F4-ATDD-01 fails on the release | – | – | `test-results/confirmation/DEF-001-confirmation.txt` |
| Framework smoke | pytest | – | 2 | 2 | 0 | – | `tests/results/abdelrahman-functional-summary.txt`; CI run 50412817350: `2 passed` |
| Manual – decision table | Browser | – | 14 cases | 13 | 1 (TC-F4-DT-12 = DEF-001) | – | `defects/defect-register.md`, `docs/test-design/test-case-catalogue.md` |
| Manual – state model | Browser | – | 23 cases | 7 valid transitions + TC-F6-ST-22, 23 (automated, 19 Dec 2026) | 14 invalid transitions accepted (DEF-002) | – | same files; `test-results/manual-17/group-3-cancel-paths.txt` |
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
| REQ-04 (options) | TC-F2-EP-01 to 04 pass; TC-F2-EP-06 (text-option pattern, product 1008) passes since PR #21; TC-F2-EP-05 xfail = DEF-003 | None beyond DEF-003. Manual reproduction of DEF-003 done and merged (PR #31, 19 Dec 2026, run by the AI assistant for Osama as the PR states); DEF-003 status is Confirmed |
| REQ-07 (coupon validity) | Decision table 13 pass, 1 fail (DEF-001); BVA-01 to 07: 6 pass, BVA-06 xfail; component TC-F4-CT-01 to 15 and 20 (CT-15 expected failure); integration TC-F4-IT-03, 04, 07; white-box TC-F4-WB-01, 02 | None beyond DEF-001 |
| REQ-08 (coupon amount) | Percentage coupon: TC-F4-DT-01, 02, 13, 14 pass; component TC-F4-CT-16, 17, 19. Fixed amount capped at the eligible cost: TC-F4-CT-18. **TC-F4-DT-15 to 19 pass** (19 Dec 2026, PR #34): fixed amount -20.00, one amount spread over the products, capped at the eligible sub-total (-100.00 on 100.00), free shipping removes the charge in effect, free shipping changes nothing else | Decided on TC-F4-DT-18 (D6, 19 Dec 2026): OpenCart keeps the shipping line at 5.00 and adds an offsetting coupon line (-5.00); the test lead accepted this as removing the charge (Pass, no defect). **DEF-004** (D8, Minor, not fixed): with a UK address the fixed Eco Tax on the shipping (2.00) stays after a free-shipping coupon (`defects/defect-register.md` v1.2) |
| REQ-09 (registration) | TC-F7-EP-01 to 06 and BVA-01 to 14 pass; password and e-mail length TC-F7-BVA-15 to 22 pass (8 of 8, PR #19). 28 registration cases in all (sum) | TC-F7-EP-06 cannot isolate length from format (85-character local part, `ep-bva.md` changelog) |
| REQ-10 (lockout) | TC-F7-BVA-23 to 28, TC-F7-EP-07, 08 pass (8 tests) | TC-F7-BVA-27 (exactly 60 minutes) uses the code as oracle: REQ-10 does not define the instant (RR-10) |
| REQ-11 (checkout conditions) | **TC-F5-EP-01 to 10 pass** (19 Dec 2026, PR #34): an empty cart, a quantity below the minimum, a quantity above the stock and a sold-out product block every checkout step; missing payment address, shipping address, shipping method, payment method and terms are refused; no order is created in any of them; the control case places a Pending order. Also Abdelrahman's `test_checkout_with_empty_cart_redirects_to_cart` and `test_guest_checkout_places_order_and_empties_cart` (run 50400939092, marker `REQ-11`) | Decided on TC-F5-EP-09 (D7, 19 Dec 2026): no error naming the terms, the Confirm button stays disabled and no order is created, which the test lead accepted as meeting REQ-11 (Pass, no defect; the missing message is a usability observation). Abdelrahman's two system tests have no TC-ID yet (TODO(abdelrahman), before submission on 20 Dec 2026, issue #29) |
| REQ-12 (order created) | Manual TC-F6-ST-00 (stock 5 to 4, cart emptied); integration TC-F5-IT-05 (order Pending, stock 5 to 4, one coupon use recorded); system `test_new_order_has_pending_status_in_admin` | The coupon use after two real orders in a row (R-03) was tested on 19 Dec 2026 (PR #34): second coupon refused, no extra use, coupon accepted again after the first order was canceled |
| REQ-13 (status workflow) | 7 valid transitions pass; 14 invalid accepted (DEF-002); TC-F6-ST-22, 23 pass; integration TC-F6-IT-06 passes (cancel restocks 4 to 5 and removes the coupon use), TC-F6-IT-08 expected failure; 3 system workflow tests pass | TC-F6-ST-22, 23 pass (19 Dec 2026, PR #34: stock 5 to 4 to 5, coupon history 1 to 0); TC-F6-ST-16 (Complete to Canceled) stays invalid by decision D4 of 19 Dec 2026 and the code accepts it (DEF-002, accepted risk); stock subtracted again on un-cancel is the expected behaviour (D3) and matches the observed 5 to 4. REQ-07(e) guest case: TC-F4-DT-20 passes (D2) |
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

Severity scale in the register: Critical / Major / Minor / Trivial (`defects/defect-register.md` v1.2).

| Severity | Found | Fixed / confirmed | Open | Accepted risk |
| --- | --- | --- | --- | --- |
| Critical | 0 | 0 | 0 | 0 |
| Major | 2 (DEF-001, DEF-002) | DEF-001: fix patch confirmed, **not applied in the 4.1.0.4 release** | DEF-001 (release unfixed), DEF-002 (no fix chosen) | DEF-002: accepted risk, decided by the test lead on 19 Dec 2026 (D1) |
| Minor | 2 (DEF-003, DEF-004) | 0 | 2 (DEF-004: not fixed, no patch planned) | 0 |
| Trivial | 0 | – | – | – |

| ID | Title | Requirement | Severity / priority / status | Test cases | Evidence |
| --- | --- | --- | --- | --- | --- |
| DEF-001 | Coupon is rejected on its end date | REQ-07(b), RR-05, SA-07 | Major / High / Confirmed | TC-F4-DT-12 (manual), TC-F4-BVA-06 (xfail in CI), TC-F4-CT-15 (known-defect) | `defects/evidence/DEF-001-*.png`, `defects/defect-register.md` |
| DEF-002 | Admin accepts all 14 invalid order-status changes; stock moves with them (5 to 4) | REQ-13, RR-08 | Major / Medium / Confirmed | TC-F6-ST-07 to 20 (manual), TC-F6-IT-08 (known-defect) | `defects/evidence/DEF-002-*.png`, register |
| DEF-003 | Add to cart accepts an option value that does not belong to the product; checkout allowed | REQ-04 | Minor / Medium / Confirmed (automated test; manual reproduction of 19 Dec 2026, PR #31) | TC-F2-EP-05 (xfail in CI) | `tests/system/test_epbva_option.py`, register |
| DEF-004 | A free-shipping coupon leaves the fixed Eco Tax (2.00) on the shipping for a UK delivery address: the order is 6.00 cheaper, not 8.00 | REQ-08 | Minor / Low-Medium / Confirmed (automated test run 19 Dec 2026), not fixed, no patch planned | TC-F4-DT-18 (extra UK test; the case itself stays Pass, D6) | `test-results/manual-17/group-1-coupon-fixed-shipping.txt`, `tests/system/test_manual17_coupon_fixed_shipping.py`, register (registered by the test lead, decision C-1 / D8, 19 Dec 2026; the test was run by Claude (AI assistant) for Zeyad) |

Not defects: SA-04 and SA-05 (verified false positives, `tests/system/test_sa04_sa05_invalid_utf8.py`), SA-08 (code smell, TC-F4-WB-02 shows the discount is still 12.00), SA-09 (quantity -1 removes the line). Open observations EX-05 (`%` lists the whole catalogue) and EX-07 (add to cart with quantity 0 or `abc` answers "Success" while adding nothing) wait for a team decision (`defects/defect-register.md` section 4). Abdelrahman's tests found no SUT defect (`docs/test-design/pending-defects-abdelrahman.md`).

**Root cause analyses (2 of the 3 allowed):** `defects/root-cause-analysis.md`. DEF-001: a date-only value is compared as a timestamp (`strtotime(date_end) > now`), so the end date is exclusive. DEF-002: no allowed-transition rule in the requirements or in `api/order.addHistory()`, so a status is a free label and stock side effects follow status groups. No third analysis is needed.

**Confirmation and regression.** DEF-001: `patches/DEF-001-coupon-end-date.patch`. `test-results/confirmation/DEF-001-confirmation.txt` shows TC-F4-CT-15 failing before and passing after, ATDD-01 to 04 as expected, 80 PHPUnit tests passing (at fc1f40a) and the other coupon rules (future, disabled, used up, login, minimum) unchanged; it ends by restoring the release, where the defect is back. Osama's manual run on the patched build accepted `TESTENDSTODAY` with a -10.10 discount on the iPhone cart; the register explains why it used a 101.00 cart and the other runs a 100.00 cart (`defects/defect-register.md`). Not done: a manual repeat on the patched build with product 1003 (it would show -10.00), and a re-run of the full system suite against a patched build (TODO(osama), before submission on 20 Dec 2026, issue #27). DEF-002 and DEF-003 have no fix, so no confirmation exists.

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

Source: `docs/planning/risk-register.md` v1.4 (19 Dec 2026), which now carries these statuses (v1.3 was written before PRs #17 to #21 landed). The "Status now" column below is the report's reading of the evidence; where it differs from the register, the register is newer (now v1.7, 19 Dec 2026).

| Risk | Level (L×I) | Status now | Why it remains | Mitigation for release |
| --- | --- | --- | --- | --- |
| R-02 Invalid coupon accepted or valid one rejected | 9 High | Occurred (DEF-001) | Release 4.1.0.4 rejects a coupon on its last day | Apply `patches/DEF-001-coupon-end-date.patch` (confirmed), or tell shop owners to set the end date one day late |
| R-07 Order status moves to an illogical state | 6 Medium | **Accepted** (DEF-002, D1, 19 Dec 2026) | No transition rule; stock changes with it | Accepted by the test lead: standard OpenCart design, admin-only, no customer-facing exploit; revisit if status changes are ever exposed to non-admins. The allowed-transition check proposed in the RCA stays optional |
| R-01 Wrong coupon discount | 6 Medium | Occurred in a small form (DEF-004, risk register v1.7) | TC-F4-DT-15 to 19 pass (19 Dec 2026); the free-shipping line wording of TC-F4-DT-18 was decided (D6, Pass); the fixed Eco Tax stays on the shipping after a free-shipping coupon with a UK address: DEF-004 (Minor, D8, not fixed) | No patch planned (D8). Only a store with a fixed tax rate on its shipping tax class and a delivery address in that tax zone is affected (2.00 per order in the seeded data) |
| R-03 Coupon reuse until order confirmed | 6 Medium | Mitigated | TC-F5-IT-05 and TC-F6-IT-06 pass; the system case passed on 19 Dec 2026 (two real orders in a row with a "1 use per customer" coupon: second refused, accepted again after the first was canceled) | None |
| R-06 Checkout conditions | 4 Medium | Mitigated | TC-F5-EP-01 to 10 pass (19 Dec 2026); TC-F5-EP-09 (no message about the terms) decided by the test lead (D7): Pass, a usability observation only | None |
| R-08 Registration limits | 4 Medium | Mitigated | TC-F7-BVA-15 to 22 pass (PR #19, run 50400939092) | None |
| R-04, R-05, R-09 Stock, cart totals, lockout | 6, 6, 4 | Mitigated | Tests pass (section 5.1) | None |
| R-10, R-14, R-18 Performance and its noise | 4 Medium each | Evidence in hand | Criteria met in 9 runs; laptop not idle; criteria committed before the runs | State the caveat when quoting the numbers |
| R-12 Environment differs between laptops | 6 Medium | Mitigated | The same stack runs in CI from a clean reset (run 50400939092) | None |
| R-16 Docker fails on a team machine | 6 Medium | Open, unverified | The problem was reported by the team; no log is in the repository | TODO(moustafa): confirm the suite runs on his machine (issue #28), before submission on 20 Dec 2026 |
| R-17 Stacked PRs landed on the wrong base | 9 High | Occurred, resolved | All work is on `main` now (PRs #17, #21); three commits needed a follow-up PR | None needed; lesson in section 10 |
| R-19 Nested upload clashes with repo layout | 4 Medium | Resolved | Flattened by PR #20 | None |
| R-20 Design documents drift | 6 Medium | Closed (v1.4) | Catalogue, matrix, register v1.1 regenerated or updated on 19 Dec 2026; `python scripts/md-to-xlsx.py --check` passes | Keep the check in the PR routine |
| R-21 Submission date unconfirmed | 6 Medium | Resolved (D5) | The submission date is Sunday 20 Dec 2026, set by the test lead on 19 Dec 2026. `docs/planning/team-brief.md`, test plan section 7 (v1.4) and risk register v1.5 carry the date 20 Dec 2026 since the pull request that adds the section "Known gaps at submission"; in the earlier versions they said Wed 30 Dec | None. The remaining `TODO(owner)` items are due before submission on 20 Dec 2026 |
| Not in the register | – | Closed | 4 Abdelrahman tests skipped in CI and the BDD and HTTP-integration tests were not in a CI job (run 50400939092) | PR #23 set the seed variables and added the stages; run 50412817350 shows 0 skipped and acceptance 3, HTTP 2, smoke 2 passed |

### Proposed recommendation (proposed, pending team approval)

**Proposed: NO-GO for OpenCart 4.1.0.4 as released; GO if the three conditions below are met.** This is a reasoned proposal from the evidence; the team decides.

Reasons for withholding GO on the unmodified release:

1. **DEF-001 (Major, High priority) affects revenue directly.** Any customer using a coupon on its last day is refused. It reproduces in the release (manual run, CI strict xfail, component test), has a root cause, and a patch exists and was confirmed. It is not fixed in 4.1.0.4 itself.
2. **DEF-002 (Major, Medium priority)** lets an administrator re-open a canceled order or move a completed one back to Pending, and stock changes with it. It needs admin rights. **The test lead accepted it as a risk on 19 Dec 2026 (D1)**, so it no longer blocks a GO.
3. **(Resolved on 19 Dec 2026.)** The 17 designed cases that had no execution, including all negative checkout cases (REQ-11) and the free-shipping coupon (REQ-08), were run on 19 Dec 2026 (PR #34): all Pass. No case failed. The test lead then ruled on the two wording questions (D6, D7: both Pass, no defect) and registered the one candidate (C-1) as DEF-004 (Minor, not fixed, D8). The exit criterion "all planned test cases executed" is met for the specified cases.

Evidence in favour of GO once those are handled: no Critical defect; both Major defects have a root cause; all 14 requirements have executed results; white-box coverage of both target functions is 100 % lines and branches; all PHPUnit stages and 117 system tests pass in CI (run 50412817350), and 136 pass locally after PR #34 adds 19 (CI run 50518743510 of PR #34 in section 9: 136 passed, 2 xfailed), with only the 2 known-defect expected failures; all performance criteria are met up to 30 users.

Conditions for a GO:

- **C1.** Apply the DEF-001 patch (or document the end-date workaround for shop owners) and repeat the coupon system tests on the patched build.
- **C2. Recorded (DEF-002 accepted risk).** The test lead accepted DEF-002 as an administrator-only risk on 19 Dec 2026 (D1); the register and the risk register v1.4 carry it. Condition met.
- **C3. Met by executed runs (19 Dec 2026, PR #34).** The 17 cases (TC-F4-DT-15 to 19, TC-F5-EP-01 to 10, TC-F6-ST-22, 23) were run: 17 Pass, none blocked. Decided by the test lead afterwards (19 Dec 2026): the wording of TC-F4-DT-18 and TC-F5-EP-09 (D6, D7, both Pass, no defect) and candidate C-1, registered as DEF-004 (D8, Minor, not fixed; `docs/test-design/pending-defects-zeyad.md`).

C3 found no Critical or Major defect, so the proposal does not change.

### Decisions of the test lead (19 Dec 2026)

Decided by the test lead on 19 Dec 2026. D1 to D4 are recorded as team decisions in `defects/defect-register.md` section 4, `docs/test-design/state-model.md` v1.1 section 7, `docs/test-design/decision-table.md` section 6 and `docs/planning/requirements.md` v1.2; D5 is recorded here only; D6 to D8 are recorded in `defects/defect-register.md` v1.2 section 4 and here.

| ID | Decision | Effect | Status |
| --- | --- | --- | --- |
| D1 | **DEF-002 (any order status transition accepted, RR-08) is an accepted risk.** Rationale: standard OpenCart design, admin-only action, no customer-facing exploit. Residual risk documented; revisit if the shop ever exposes status changes to non-admins | Register status Accepted risk, severity Major kept; R-07 Accepted; go/no-go condition C2 recorded | Resolved |
| D2 | **Guest on a per-customer coupon (REQ-07e):** the per-customer limit does not apply to a guest, who has no uses; the coupon is accepted | TC-F4-DT-20 added, automated (`tests/system/test_dt_guest_coupon.py`) and run on 19 Dec 2026 on a private Docker stack: actual behaviour **accepted, discount -10.00 on 100.00**, equal to the decision. Not a defect. Observation: a guest can reuse such a coupon without limit | Resolved |
| D3 | **Stock on cancel, then un-cancel:** expected behaviour is that the stock is subtracted again when an order returns from Canceled to a processing status | DEF-002 evidence (stock 5 to 4 on Canceled to Pending, Processing, Shipped, Complete) shows OpenCart does this, so the behaviour is consistent with the decision; REQ-13 note in `requirements.md` v1.2 | Resolved |
| D4 | **Complete to Canceled stays invalid** per REQ-13 (Canceled only from Pending, Processing, Shipped) | TC-F6-ST-16 expects "rejected"; that OpenCart accepts it is covered by DEF-002 (accepted risk) | Resolved |
| D5 | **Submission date: Sunday 20 Dec 2026**, set by the test lead on 19 Dec 2026 (replaces the Wed 30 Dec assumption of the plan). No question to the TA is needed | The execution deadline and report schedule of the plan no longer apply; every open `TODO(owner)` is due before submission on 20 Dec 2026 | Resolved |
| D6 | **TC-F4-DT-18 (free shipping): the offsetting "Coupon (TESTFREESHIP) -5.00" line counts as removing the shipping charge.** The expected result is now "shipping line is offset by the coupon line so the customer pays no shipping" | TC-F4-DT-18 stays **Pass**, no defect; catalogue v1.3 and decision table v1.4 reworded; evidence `test-results/manual-17/group-1-coupon-fixed-shipping.txt` (Egypt address: 105.00 to 100.00). Go/no-go unchanged | Resolved |
| D7 | **TC-F5-EP-09 (terms not accepted): a disabled Confirm button with no order created satisfies the requirement.** The expected result is now "Confirm stays disabled until the terms box is ticked; no order is created" | TC-F5-EP-09 stays **Pass**, no defect. The missing message is a usability observation, not a defect; so is the cosmetic raw `error_order` key (`test-results/manual-17/group-2-checkout-conditions.txt`) | Resolved |
| D8 | **C-1 (free-shipping coupon leaves the fixed 2.00 Eco Tax on the shipping, UK address) is registered as DEF-004:** Minor, priority Low-Medium, status Confirmed by the automated test run of 19 Dec 2026, not fixed, no patch planned; linked REQ-08 and TC-F4-DT-18 | Defect count 3 to 4 (section 6); risk R-01 Occurred in a small form; the extra UK test keeps asserting the recorded saving of 6.00 and passes, so no pass or fail count changes; recommendation unchanged (no Critical, no new Major) | Resolved |

**Counts for TC-F4-DT-20 (run of 19 Dec 2026, own Docker stack, OpenCart 4.1.0.4, seed baseline):** the new test passes alone (1 passed); `tests/system` with the CI seed variables: 117 passed, 2 xfailed, 0 failed, 0 xpassed, 0 skipped (the 116 passed and 2 xfailed of CI run 50406663793 plus TC-F4-DT-20). A first full local run gave 114 passed, 2 xfailed and 3 errors in `test_order_workflow_system.py`; the same file passed 3 of 3 when run alone and the full run was repeated with 0 errors, so the errors were not reproduced and are noted here rather than explained.

## Known gaps at submission (20 Dec 2026)

This section lists every `TODO(owner)` that is still open in this report, one row each, so that a reader does not have to search for them. It was built by searching the repository for `TODO(` (the only file that has any is this report), and by checking `gh pr list` (no open pull request; the last merged one is #32) and issues #27 to #30 (all four open, no comment from a teammate besides the test lead's deadline notice of 19 Dec 2026, and the issue bodies still say "by Sat 26 Dec"; that date was replaced by 20 Dec 2026). Nothing delivered after 19 Dec 2026 exists to be removed from the list: the only later delivery, Osama's manual reproduction of DEF-003 (PR #31), is merged and is **not** listed as open. The state is that of the last check on 19 Dec 2026.

**Go/no-go condition C3 (section 8: run the 17 unexecuted cases) is met by executed runs: PR #34 ran all 17 on 19 Dec 2026 (17 Pass, none blocked), and the exit criterion "all planned test cases executed" (section 3) is met for the specified cases.** Rows 1 to 4 below are closed by PR #34 once it is merged. The proposed recommendation stays NO-GO for the unmodified release because of DEF-001 (C1 is only partly met, row 5 below); C2 is met (D1). The test lead decided the points from the runs on 19 Dec 2026: two wording decisions (TC-F4-DT-18, TC-F5-EP-09; D6, D7) and candidate defect C-1, registered as DEF-004 (D8; `docs/test-design/pending-defects-zeyad.md`).

Status of every row: **Open at submission unless a PR lands before it.**

| # | Item | Owner | Why it matters | Evidence that exists instead | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Manual run of TC-F4-DT-15 to 19 (fixed-amount and free-shipping coupons) | Osama (issue #27) | Exit criterion "all planned test cases executed" (section 3); REQ-08 free shipping has no test at all; risk R-01 stays Open; part of go/no-go C3 | Percentage coupon TC-F4-DT-01, 02, 13, 14 pass; component TC-F4-CT-16, 17, 19 (percentage) and TC-F4-CT-18 (fixed amount capped at the eligible cost). `TESTFREESHIP` is seeded (`docker/db/initdb/02-seed.sql` line 127) but no test uses it | Closed by PR #34 (19 Dec 2026, run by Claude (AI assistant) for Zeyad (test lead)): 5 of 5 Pass (`test-results/manual-17/group-1-coupon-fixed-shipping.txt`); wording of TC-F4-DT-18 decided (D6, Pass), candidate defect C-1 | |
| 2 | Manual run of TC-F5-EP-01 to 10 (checkout conditions) | Osama (issue #27) | Same exit criterion; REQ-11 only partly verified: no negative case for missing addresses, shipping method, payment method or accepted terms; risk R-06 Open for REQ-11; part of C3 | `test_checkout_with_empty_cart_redirects_to_cart` and `test_guest_checkout_places_order_and_empties_cart` pass (run 50400939092, marker `REQ-11`); TC-F3-BVA-03 and 06 show checkout blocked below the minimum and above the stock | Closed by PR #34 (19 Dec 2026, run by Claude (AI assistant) for Zeyad (test lead)): 10 of 10 Pass (`group-2-checkout-conditions.txt`); wording of TC-F5-EP-09 decided (D7, Pass) | |
| 3 | Manual run of TC-F6-ST-22 and 23 (cancel paths) | Osama (issue #27) | Same exit criterion; two paths of the REQ-13 state model have no run; part of C3 | The 7 valid transitions pass; integration TC-F6-IT-06 passes (cancel restocks 4 to 5 and removes the coupon use). The 2 paths themselves (Pending to Processing to Canceled, and Shipped to Canceled on a coupon order) have no run | Closed by PR #34 (19 Dec 2026, run by Claude (AI assistant) for Zeyad (test lead)): 2 of 2 Pass: stock 5 to 4 to 5 and coupon history 1 to 0 on both paths (`group-3-cancel-paths.txt`) | |
| 4 | One system case for R-03: two real orders in a row with the same coupon | Osama (issue #27) | Risk R-03 (coupon reuse until the order is confirmed) is only "Partly covered" | TC-F5-IT-05 and TC-F6-IT-06 pass (the use is recorded, and removed on cancel). Two real orders in a row are not tested | Closed by PR #34 (19 Dec 2026, run by Claude (AI assistant) for Zeyad (test lead)): Pass: two real orders in a row with a "1 use per customer" coupon, second refused, accepted again after the first was canceled (`group-4-r03-coupon-reuse.txt`) | |
| 5 | DEF-001 confirmation: manual repeat on the patched build with product 1003 (it should show -10.00 on 100.00), and a re-run of the full system suite against a patched build | Osama (issue #27) | Go/no-go condition C1 asks for the coupon system tests to be repeated on the patched build; only part of it exists | `test-results/confirmation/DEF-001-confirmation.txt` (TC-F4-CT-15 fails before and passes after the patch, ATDD-01 to 04 as expected, 80 PHPUnit tests pass at fc1f40a); Osama's manual run on the patched build accepted `TESTENDSTODAY` with -10.10 on a 101.00 cart (`defects/defect-register.md`) | Open at submission unless a PR lands before it |
| 6 | Refresh the test case catalogue and the traceability matrix with the current runs, then regenerate the `.xlsx` files with `python scripts/md-to-xlsx.py` | Osama (issue #27) | Exit criterion "traceability matrix complete" is only "Partly" (section 3); the catalogue and matrix are v1.1 of 19 Dec 2026 and do not list every run of PRs #19 to #21 (catalogue summary: 19 "Not run" rows, the report counts 17); R-20 shows Closed because the generated blocks are consistent, not because the content is current | This report (sections 3 and 4) carries the current counts and cites run ids. `python scripts/md-to-xlsx.py --check` passes (checked on 19 Dec 2026): the generated blocks match the Markdown, which is a weaker statement than "the Markdown is up to date" | Partly closed by PR #34: catalogue v1.2 and matrix v1.2 carry the 17 runs and the `.xlsx` files were regenerated (`--check` passes); the catalogue rows for the other runs of PRs #19 to #21 (planned password and e-mail length rows, 2 "Not run") are not refreshed |
| 7 | Confirm that the suite and the Docker start work on Moustafa's own machine (R-16: Docker start or port 8080) | Moustafa (issue #28) | Risk R-16 is "Open, unverified"; a team member may not be able to reproduce the run | The same stack runs from a clean reset in CI (run 50400939092, run 50412817350, 0 skipped). No log from his machine is in the repository | Open at submission unless a PR lands before it |
| 8 | Reflection `report/reflections/moustafa.md` | Moustafa (issue #28) | The test plan and the team brief require one page from every member | His work is in PRs #6 to #12, #17, #21, #25 (section 11). No first-person reflection exists | Open at submission unless a PR lands before it |
| 9 | Reflection `report/reflections/osama.md` | Osama (issue #27) | Same requirement | His work is in PRs #4, #5, #9, #31 (section 11). No first-person reflection exists | Open at submission unless a PR lands before it |
| 10 | Add test case IDs to the two REQ-11 system tests that have none (`test_checkout_with_empty_cart_redirects_to_cart`, `test_guest_checkout_places_order_and_empties_cart`) where a matching case exists in `docs/test-design/` | Abdelrahman (issue #29) | The traceability from REQ-11 to executed tests is by marker `REQ-11`, not by case ID | Both tests pass in CI with marker `REQ-11` (run 50400939092) | Open at submission unless a PR lands before it |
| 11 | Appendix retrospective row, Moustafa | Moustafa (issue #28) | The appendix asks for one row per member | The lead's row, and the facts of section 10 | Open at submission unless a PR lands before it |
| 12 | Appendix retrospective row, Abdelrahman | Abdelrahman (issue #29) | Same | His reflection `report/reflections/abdelrahman.md` (exists) | Open at submission unless a PR lands before it |
| 13 | Appendix retrospective row, Osama | Osama (issue #27) | Same | The lead's row, and the facts of section 10 | Open at submission unless a PR lands before it |

Items that the issues ask for but that carry no `TODO(owner)` in this report, so they are not rows above and are named here so that nothing is lost: Abdelrahman's own reading of `performance/results/interpretation.md` and the ATDD step definitions for `coupon_dates.feature` (issue #29; the second is already described as a deviation in section 2); Moustafa's reviews of PRs #4, #5, #9 and #13 to #26 (issue #28; the count of unreviewed PRs is in section 2). They have no evidence yet; nothing is claimed for them.

### If a teammate's work arrives

A row changes only when the work is on `main` (a merged pull request), not when someone says it is done. For each row that a pull request closes:

1. Open the pull request and check that the evidence it names exists in the repository (log, screenshots under `defects/evidence/`, the result in the catalogue). If a run finds a defect, add it to `defects/defect-register.md` and re-read the proposed recommendation in section 8; a new Critical or Major defect would change it.
2. In the table above, replace the status text with "Closed by PR #n" and put the real result (pass, fail, or the actual value) in the evidence column. If only part of a row is delivered, keep the row and say which part is still open.
3. At the original place of the `TODO(owner)` in this report (sections 2, 3, 5.1, 6, 8, 11 and the appendix), replace the marker with the evidence and the PR number. Do not leave a marker that the table calls closed.
4. Recompute the numbers that depend on it: "Not yet executed" in section 1, the first row of section 3, the REQ-08 and REQ-11 rows of section 5.1, the risk rows R-01, R-03, R-06 and R-16 of section 8, and condition C3. Quote the new counts from the catalogue, not from memory.
5. For Osama's rows, run `python scripts/md-to-xlsx.py`, then `python scripts/md-to-xlsx.py --check`, and commit the regenerated `.xlsx` files with the Markdown.
6. Close the matching checkbox in the owner's issue (#27, #28 or #29) and update the repository state note at the top of this report.

## 9. CI evidence

Pipeline: `.github/workflows/ci.yml`, described in `ci/README.md`. Four jobs: PHPStan (level 6 must pass, level 8 report only), Python tooling, PHPUnit stages (switched on by the repository variable `ENABLE_PHPUNIT_STAGE=true`, set 18 Dec 22:12 UTC per `gh variable list`), Docker system tests (strict xfail). A failure in an earlier job stops later jobs through `needs:`. Since 19 Dec 2026 the four job names are the required status checks of the protected `main` branch.

| Run | Date (UTC) | Result | Link / id | Evidence file |
| --- | --- | --- | --- | --- |
| PR #34 (branch `zeyad/manual-runs-17`, head 1a68bd6; the 19 new tests, tests unchanged by the later documentation commits) | 19 Dec 2026 17:47 | **Passed**, all four jobs: PHPStan, tooling, PHPUnit, system `136 passed, 2 xfailed, 0 skipped`, acceptance 3 passed, HTTP integration 2 passed, smoke 2 passed | run 50518743510 (pull_request; push run 50518725636) | `gh run view 50518743510 --log` |
| Green on `main`, all four jobs (merge of PR #25, latest when written) | 18 Dec 2026 23:45 | **Passed**: PHPStan, tooling, PHPUnit (doubles 25, component 63, tdd 6, integration 7, known-defect XFAIL 2), system `117 passed, 2 xfailed, 0 skipped`, acceptance 3 passed, HTTP integration 2 passed, smoke 2 passed | run 50412817350 | `gh run view 50412817350 --log` |
| Green on `main`, all four jobs (merge of PR #20) | 18 Dec 2026 22:23 | **Passed**: PHPStan, tooling, PHPUnit (`RESULT: PASS`: doubles 25, component 63, tdd 6, integration 7, known-defect XFAIL 2), system `112 passed, 4 skipped, 2 xfailed` | run 50400939092 | `gh run view 50400939092 --log` |
| Green on `main` (merge of PR #16; PHPUnit job skipped by design) | 18 Dec 2026 | **Passed**: system `73 passed, 2 xfailed, 1 skipped` | run 50371044003 | `ci/evidence/green/run-50371044003-main.log` |
| Controlled red run, branch `ci/controlled-failure` (commit 0ff7524) | 18 Dec 2026 | **Failed** at the system job: `1 failed, 72 passed, 1 skipped, 2 xfailed`; PHPStan and tooling passed; `AssertionError` at `tests/system/test_epbva_search.py:43` (TC-F1-EP-09, one deliberately wrong expectation). Branch not merged | run 50371172157 | `ci/evidence/red/run-50371172157-controlled-failure.log` |
| `main` after PR #17 merge | 18 Dec 2026 | **Failed**: all PHPUnit suites passed, then the old `run-all.sh` failed on `No module named pytest`; fixed by PR #21 | run 50376403104 | `gh run view 50376403104 --log` |

Run 50400803789 (merge of PR #21) and run 50412408628 (merge of PR #26) were cancelled by the next push to `main`, not failed (concurrency group with `cancel-in-progress`, `ci/README.md`). Two runs failed on the network, not on a test: run 50378702016 attempt 1 (`Test tooling (Python)` failed at checkout, `The requested URL returned error: 503`; attempt 2 passed) and run 50405622276 (`Static analysis (PHPStan)` failed when the PHPStan download timed out, curl exit 28; the `pull_request` run 50405624772 of the same commit passed). The logs are the primary evidence; no screenshots of the Actions pages were saved. Run links are in `ci/evidence/README.md`.

## 10. Limitations and lessons

- **Environment.** All runs are on one laptop or one GitHub runner, Chromium only, default settings, no real payment or e-mail. Performance used the laptop while it was shared (section 7).
- **Manual evidence.** The decision-table and state-model runs and the DEF-001/DEF-002 reproductions are by one person with screenshots. EX-07 in the exploratory notes was run by an AI assistant and says so; Osama repeated the other checks by hand (`docs/exploratory/exploratory-session-01.md`).
- **Oracles.** TC-F7-BVA-27 uses the code as oracle because REQ-10 does not define the instant.
- **Documents lag the runs.** Catalogue, matrix and register were v1.0 of 18 Dec; v1.1 of 19 Dec adds the decisions D1 to D4 and TC-F4-DT-20 but still does not list every run of PRs #19 to #21 (see section 2). The risk register is v1.4.
- **AI assistance.** The test lead used an AI assistant (Claude) to draft tests, notes and this report; the commit history shows it. Numbers were checked against run logs and files before use.
- **What was not verified here.** The R-16 Docker start problem (no log); a full local `scripts/run-all.sh` run including the pytest stage (no log on `main`); the submission date (20 Dec 2026) rests on the test lead's decision D5, with no written confirmation in the repository.
- **Lessons.** (1) Boundary analysis found DEF-001 where 100 % coverage did not. (2) Verify a static-analysis "genuine" finding at run time before logging a defect (SA-04, SA-05). (3) Strict `xfail` shows a known defect in CI without hiding it. (4) Merge stacked PRs bottom-up and check that the branch is an ancestor of `main` afterwards (R-17). (5) Fix numeric criteria before measuring (done, R-18). (6) Set the seed variables of environment-dependent tests in CI, or they skip silently (4 tests did). (7) Tests that reset the database must not share a stack with other people: issue #28 records that an earlier run touched the shared stack on port 8081, and the TC-F4-DT-20 run used a private stack. (8) Require a reviewed pull request on `main` from the start: only 6 of the 26 merged PRs have a recorded review, and `main` was protected only on 19 Dec 2026. (9) CI network failures (HTTP 503 at checkout, a download timeout) look like test failures until the log is read; re-run, and keep the log line.

## 11. Team contributions

Evidence is from `README.md`, `git shortlog -sn origin/main` on 19 Dec 2026 (author names: Zeyad Salem 70 commits, Moustafa-G 26 plus 2 under another spelling of his name, OsamaRafaat 9, 1 by Claude) and the merged PRs. Commit counts are not a measure of effort.

| Member | Delivered (files, PRs) |
| --- | --- |
| Zeyad Mohamed Salem | Requirements v1.1, test plan v1.3, risk register v1.3, requirements review (15 findings), PHPStan level 6 and 8 with triage, EP/BVA design v1.2 (90 cases) and its automation, CI pipeline and controlled red run, completion report. PRs #1, #2, #3, #13, #14, #15, #16, #18, #19, #22, #23, #24, #26 (PRs #17, #20 and #21 landed Moustafa's and Abdelrahman's work under this account) |
| Moustafa Gaballa Abdelhamid | Docker environment and seed data (PR #6), test doubles (PR #7), component, integration and TDD tests (PRs #8, #10, #11), white-box coverage, one-command suite, root cause analysis (PR #12), landed on `main` via #17 and #21; run-all message for missing Python packages (PR #25) |
| Abdelrahman Ashraf Mohamed | Playwright framework and page objects, 25 system tests, 3 BDD scenarios, 2 HTTP integration tests, six-page JMeter plan, 9 runs and evaluation (PR #20); reflection `report/reflections/abdelrahman.md` |
| Osama Rafat Saad | Decision table (PR #4), state model (PR #5), catalogue, traceability matrix, defect register, DEF-001 and DEF-002 evidence, exploratory session (PR #9); reviewer of Moustafa's PRs #6, #7, #8, #10, #11 and #12; PR #31 (DEF-003 manual reproduction) was merged by the test lead with the owner override, without a second member's approval |

Reflections: `report/reflections/zeyad.md` and `abdelrahman.md` exist. TODO(moustafa): `report/reflections/moustafa.md`, due before submission on 20 Dec 2026 (issue #28). TODO(osama): `report/reflections/osama.md`, due before submission on 20 Dec 2026 (issue #27). Template: `report/reflections/TEMPLATE.md`.

## Appendix – team retrospective

Each member fills the row under their own name with two or three evidence-based points (what went well, what went badly, the lesson); the lead merges them. Topics to think about: planning and scope, environment (Docker, reset, seed data; Moustafa: include the Docker start and port-8080 problem, R-16, if confirmed), test design, automation and CI, branching and merging (R-17, R-19), performance testing, defects and root cause, communication and time (R-13, R-21). Rows still marked TODO are due before submission on 20 Dec 2026.

| Member | What went well | What went badly | Lesson / action for next time |
| --- | --- | --- | --- |
| Zeyad | Performance criteria were committed (PR #13) before the first JMeter run, so the result cannot be fitted to the data (R-18). Strict `xfail` kept CI green while showing DEF-001 and DEF-003 (`ci/README.md`). A controlled red run (50371172157) and green runs were saved as evidence. Reading the log of run 50400939092 found 4 silently skipped tests, fixed by PR #23 (run 50412817350: 0 skipped) | Stacked PRs #8, #10, #11 and #12 were merged into their parent branches, so Moustafa's work reached `main` only through #17, and three later commits only through #21 (R-17). Abdelrahman's upload was nested in a sub-folder (R-19) and was flattened by PR #20. Only 6 of the 26 merged PRs have a recorded review. CI had network failures: HTTP 503 at checkout (run 50378702016, passed on re-run) and a PHPStan download timeout (run 50405622276). Tests that reset the database cannot share a stack: issue #28 records a run that touched the shared stack on port 8081, and the first full local run for TC-F4-DT-20 had 3 errors that were not reproduced | Merge stacked PRs bottom-up and check `git merge-base --is-ancestor` afterwards. Protect `main` (PR plus 1 approval plus the 4 CI checks, done 19 Dec 2026) at the start, not at the end. Set the seed variables in CI and read the skip lines, not the green tick. Give every person a private Docker stack for database-resetting runs. Read a failed CI log before changing code: a 503 needs a re-run, not a fix |
| Moustafa | TODO(moustafa): due before submission on 20 Dec 2026 (issue #28) | TODO(moustafa) | TODO(moustafa) |
| Abdelrahman | TODO(abdelrahman): due before submission on 20 Dec 2026 (issue #29) | TODO(abdelrahman) | TODO(abdelrahman) |
| Osama | TODO(osama): due before submission on 20 Dec 2026 (issue #27) | TODO(osama) | TODO(osama) |
