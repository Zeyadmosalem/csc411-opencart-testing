# Individual reflection – Zeyad Mohamed Salem (320220033)

_Written and updated on 19 Dec 2026 for the final state of `main` (commit `c75a603`, CI run 50412817350). The project is submitted on Sunday 20 Dec 2026. Every link below is a file on `main`, a pull request or a CI run that exists in the repository._

## What I did

| Work item | Link (PR, file, CI run) |
| --- | --- |
| Requirements v1.1 checked against the 4.1.0.4 source (14 requirements) | `docs/planning/requirements.md`, PR #1 |
| Test plan (v1.3), risk register (v1.0 to v1.3), team brief | `docs/planning/test-plan.md`, `docs/planning/risk-register.md`, `docs/planning/team-brief.md`, PRs #1, #3, #13, #16 |
| Requirements review (15 findings) and PHPStan level 6 and 8 with triage | `docs/static-analysis/requirements-review.md`, `docs/static-analysis/phpstan-triage.md` |
| EP/BVA design, v1.0 to v1.2 (90 cases) | `docs/test-design/ep-bva.md`, PRs #1, #13, #19 |
| EP/BVA automation in `tests/system/test_epbva_*.py`; checks of SA-04 and SA-05 | PRs #14, #19; run 50404548791 (116 passed, 2 xfailed, 0 skipped for the whole `tests/system` folder) |
| CI: PHPStan stage, Docker system-test stage, PHPUnit stage switch, controlled red run | `.github/workflows/ci.yml`, `ci/README.md`, `ci/evidence/`, PRs #3, #15, #18; green run 50371044003, red run 50371172157, green run on all four jobs 50400939092 |
| Performance acceptance criteria fixed before any JMeter run | `docs/planning/test-plan.md` section 3.1, commit 03cfa35, PR #13 |
| SA-04 and SA-05 verified as false positives; DEF-003 candidate | `docs/test-design/pending-defects-sa04-sa05.md`, `defects/defect-register.md` |
| Landing the teammates' branches on `main` and fixing the CI stage that broke after PR #17 | PRs #17, #20, #21; run 50376403104 (red) then run 50400939092 (green) |
| Decisions D1 to D5 of the test lead (DEF-002 accepted risk, guest coupon case TC-F4-DT-20 automated in `tests/system/test_dt_guest_coupon.py`, submission date 20 Dec 2026), risk register v1.4 | `defects/defect-register.md`, `docs/planning/risk-register.md`, PR #26; TC-F4-DT-20 passes in run 50412817350 (117 passed, 2 xfailed, 0 skipped) |
| CI so that no system test skips silently; report numbers refreshed after it | `.github/workflows/ci.yml`, PRs #23 and #24; run 50412817350 also runs acceptance (3 passed), HTTP integration (2 passed) and smoke (2 passed) |
| Team tracker: GitHub issues #27 to #30 for the remaining work of each member | issues #27 (Osama), #28 (Moustafa), #29 (Abdelrahman), #30 (team status) |
| Completion report | `report/completion-report.md`, PR #22 and the update of 19 Dec 2026 |

I used Claude (an AI assistant) to help draft the system tests, the pending-defect note, the risk register and this report; the commit history shows it. I ran the tests and checked the numbers against the run files and logs before using them.

## What I learned

- **Boundary value analysis finds what coverage does not.** `Coupon::getCoupon()` had 100 % statement and branch coverage in Moustafa's initial report (`coverage/initial/summary.txt`), yet TC-F4-BVA-06 (a coupon on its end date) reproduces DEF-001. The boundary value was the missing input, not a missing line.
- **A static-analysis "genuine" finding needs a runtime check.** I rated SA-04 and SA-05 genuine in the first triage. When I sent invalid UTF-8 bytes over HTTP, `Request::clean()` blanked them first, so neither is reachable (`tests/system/test_sa04_sa05_invalid_utf8.py`). I now call them false positives.
- **Strict `xfail` is a good way to show a known defect in CI.** The run stays green while DEF-001 and DEF-003 exist and turns red the day one is fixed, without hiding the defect (`ci/README.md`).
- **A green pipeline can hide skipped tests.** Run 50400939092 is green, but 4 of Abdelrahman's system tests skip there because their seed variables are not set in `ci.yml`. They pass locally with the variables set (`tests/results/abdelrahman-functional-summary.txt`). PR #23 set the variables in `ci.yml`, and run 50412817350 shows 0 skipped. I only saw this by reading the log lines, not the green tick.
- **Fix the numbers before measuring.** The performance criteria were committed and merged before the first JMeter run, so the result "all three levels met" cannot be accused of fitting the criteria to the data (R-18).

- **A failed CI run is not always a failed test.** Run 50378702016 failed at checkout with HTTP 503 and passed on re-run (attempt 2); run 50405622276 failed because the PHPStan download timed out (curl exit 28) while the pull-request run of the same commit, 50405624772, passed. I could only tell this from the log lines.
- **Reviews and branch protection.** Only 6 of the 26 merged PRs (#6, #7, #8, #10, #11, #12) have a recorded review, although the README asks for one. `main` now requires a pull request, 1 approving review and the 4 CI checks (19 Dec 2026).

## What was hard and how I handled it

- Making the EP/BVA cases repeatable: each one needs the baseline state, so the tests reset the database through `scripts/reset-db.sh` and use seeded products (1000, 1001, 1002, and 1008 for the text-option pattern) instead of the sample catalogue. CI runs the same reset.
- The stacked pull requests: four of Moustafa's PRs were merged into their parent branches, so his work was not on `main` (R-17). I checked with `git merge-base --is-ancestor`, landed the stack through PR #17, and found that three later commits needed PR #21. After PR #17 the PHPUnit job went red (run 50376403104) because the one-command script also called pytest; PR #21 fixed it.
- Tests that reset the database cannot share a stack. Issue #28 records a test run that touched the shared stack on port 8081; I ran TC-F4-DT-20 on a private Docker stack. Even so, my first full local run of `tests/system` showed 3 errors in `test_order_workflow_system.py` that did not repeat (the file passed 3 of 3 alone, and the full run was repeated with 0 errors); I recorded them without explaining them because I could not reproduce them.
- The nested upload: Abdelrahman's work arrived in a `csc411-opencart-testing/` sub-folder that mirrored the repo layout (R-19). PR #20 flattened it and fixed the page objects for OpenCart 4.1.0.4.
- Keeping reported numbers honest: the report names the run id or file for each figure, and says where a document (catalogue, matrix, risk register) is older than the runs.

## What I would do differently

- Ask the team at the start to merge each PR to `main` before starting the next, and to agree on seed data and environment variables. Several late problems (nested upload, unmerged branches, skipped tests) came from the lack of that rule.
- Agree the page list for performance with Abdelrahman before he wrote the JMeter plan. His first plan had 4 pages and test plan section 3.1 has 6; PR #20 closed the gap.
- Design the checkout negative cases (TC-F5-EP-01 to 10) and the free-shipping coupon case earlier and run them with Osama; they are still the largest unexecuted block.
- Ask for the review and protect `main` from the first PR: 20 of 26 merged PRs have no recorded review, and the stacked PRs #8, #10, #11 and #12 were merged into parent branches without anyone checking that they reached `main`.
- Give each person a private Docker stack and say so in the brief, so a database reset by one run cannot disturb another.
- Start the traceability refresh and the retrospective earlier, so the catalogue and matrix do not fall behind the CI runs.
