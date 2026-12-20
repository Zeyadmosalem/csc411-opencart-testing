# CSC411 Term Project: Testing OpenCart End to End

**Course:** CSC411 – Software Verification and Validation, E-JUST (CSIT School, CSC Department)
**System under test:** OpenCart 4.1.0.4 (open-source PHP/MySQL e-commerce platform)

The team acts as an independent test team. It evaluates OpenCart against numbered requirements, designs and runs tests at several levels, manages defects, and gives a go/no-go release recommendation.

## Team

| Member | Student ID | GitHub | Main responsibility |
| --- | --- | --- | --- |
| Zeyad Mohamed Salem | 320220033 | @Zeyadmosalem | Test lead: requirements, test plan, risk register, requirements review, static analysis, EP/BVA design and automation, CI pipeline, completion report |
| Moustafa Gaballa Abdelhamid | 320230030 | @MoustafaGabAbdelhamid | Docker environment, PHPUnit component/integration tests, test doubles, white-box coverage, TDD, root cause analysis |
| Abdelrahman Ashraf Mohamed | 320220230 | @3705 | Playwright framework, system and acceptance tests, ATDD/BDD, HTTP integration tests, performance testing (JMeter) |
| Osama Rafat Saad | 320230196 | @OsamaRafaat | Decision table, state transition model, test case catalogue, defect register, confirmation and regression testing, exploratory testing, traceability |

## Repository layout

| Folder | Contents |
| --- | --- |
| `docs/planning/` | SUT documentation, test plan, risk register, requirements, architecture, review findings |
| `docs/CSC411_Test_Workbook.xlsx` | All test cases with inputs, expected and actual results, plus traceability, defects, risks, coverage and performance in one workbook |
| `docs/static-analysis/` | Static analysis output and triage |
| `docs/test-design/` | EP/BVA tables, decision table, state model, test cases, traceability matrix |
| `src/` | Code written by the team (e.g. `src/Coupon`, the TDD coupon date window) |
| `scripts/` | Run, reset, coverage and confirmation scripts |
| `patches/` | Proposed fixes for the SUT as patch files (e.g. DEF-001) |
| `test-results/` | Logs of full suite runs and confirmation runs |
| `tests/component/` | Component (unit) tests – PHPUnit |
| `tests/doubles/` | Test doubles (fakes and stubs) and their self-tests |
| `tests/tdd/` | TDD tests for the code in `src/` |
| `tests/integration/` | Integration tests |
| `tests/system/` | System tests – pytest + Playwright |
| `tests/acceptance/` | ATDD cases, BDD feature files and steps |
| `coverage/` | Initial and final coverage reports |
| `performance/` | JMeter plan, raw results, chart, interpretation |
| `defects/` | Defect register, evidence, root cause, confirmation and regression results |
| `ci/`, `.github/workflows/` | CI pipeline configuration and run evidence |
| `report/` | Completion report, retrospective, `reflections/` (one page per student) |

## Setup and test command

**SUT:** OpenCart 4.1.0.4 (official release zip, pinned by SHA-256) on PHP 8.2 + Apache and MySQL 8.0.40, in Docker Compose. You need Docker Desktop, or Docker Engine with Compose v2.

```bash
docker compose up -d --build --wait   # start: storefront http://localhost:8080/, admin /admin/ (admin / admin123)
scripts/reset-db.sh                   # back to the baseline + seed data (Windows: see below)
docker compose down                   # stop
```

Seeded products, customers and coupons, and how the environment works, are described in [`docker/README.md`](docker/README.md).

### Run the whole automated functional suite (one command)

```bash
scripts/run-all.sh                                              # Linux, macOS, Git Bash
powershell -ExecutionPolicy Bypass -File scripts\run-all.ps1    # Windows PowerShell
```

It starts the Docker environment, resets the database, then runs the PHPUnit stages in a `tests` container (PHP 8.2 with Xdebug, so only Docker is needed): **doubles → component → tdd → integration**, stopping at the first failing stage. Tests that reproduce an open defect (`known-defect` group: DEF-001 and DEF-002) run after them and are reported as XFAIL without failing the suite. The pytest suites CI runs (`tests/system`, `tests/acceptance`, `tests/http_integration` and the framework smoke test) run last, with the same seeded product and coupon variables as CI, against `OC_BASE_URL` (default `http://localhost:8080`; needs `pip install -r requirements.txt` and `python -m playwright install chromium` once); open defects there are strict `xfail`s and are listed as XFAIL in the same summary. `--phpunit-only` (`-PhpunitOnly` on Windows) skips that last stage, as the CI `phpunit-stage` job does. Logs go to `test-results/<UTC date_time>/` (console, JUnit XML and testdox per stage, plus `summary.txt`); the exit code is 0 only when every required stage passed.

Windows PowerShell 5.1 blocks local `.ps1` scripts by default, hence `-ExecutionPolicy Bypass` (also for `scripts\reset-db.ps1`); PowerShell 7 can run `.\scripts\run-all.ps1` directly.

Other commands: `composer test:component` (or `:doubles`, `:tdd`, `:integration`) with a local PHP 8.2, `scripts/coverage.sh initial|final` (white-box coverage, see [`coverage/README.md`](coverage/README.md)), `scripts/confirm-def-001.sh` (DEF-001 confirmation and regression run). Details of every PHP test level: [`tests/README.md`](tests/README.md).

### Run only the system tests

Run the system tests (`tests/system`, pytest + `requests`/Playwright) against the running stack. They reset the database themselves, so do not run them against data you want to keep. Install once with `pip install -r requirements.txt` and `python -m playwright install chromium`.

```bash
# Linux / macOS / Git Bash
OC_BASE_URL=http://localhost:8080 OC_ADMIN_PASSWORD=admin123 python -m pytest tests/system
# PowerShell
$env:OC_BASE_URL='http://localhost:8080'; $env:OC_ADMIN_PASSWORD='admin123'; python -m pytest tests/system
```

Four cart and coupon tests skip unless the seeded ids are given. Set `OC_MIN_QTY_PRODUCT_ID=1001 OC_OUT_OF_STOCK_PRODUCT_ID=1004 OC_COUPON_VALID=TEST10P OC_COUPON_EXPIRED=TESTEXPIRED` (the values CI uses, see [`ci/README.md`](ci/README.md)) to run them. The other pytest suites run the same way: `python -m pytest tests/acceptance`, `tests/http_integration` and `tests/test_framework_smoke.py`; CI runs all four after one reset.

Use the port your stack publishes (8080 by default; change `OC_BASE_URL` if you mapped another). Known defects are marked `xfail(strict=True)`, so the expected result is passes plus a few expected failures and no unexpected failures. The EP/BVA design behind these tests is `docs/test-design/ep-bva.md`.

### Run the acceptance, HTTP integration and smoke tests

These pytest folders are also run by `scripts/run-all.sh` and, since PR #23, by the CI system job. Same set-up and variables as above:

```bash
OC_BASE_URL=http://localhost:8080 OC_ADMIN_PASSWORD=admin123 python -m pytest tests/acceptance tests/http_integration tests/test_framework_smoke.py
```

Four of Abdelrahman's system tests skip unless these seed variables are set (values from `docker/README.md`): `OC_MIN_QTY_PRODUCT_ID=1001 OC_OUT_OF_STOCK_PRODUCT_ID=1004 OC_COUPON_VALID=TEST10P OC_COUPON_EXPIRED=TESTEXPIRED`. CI sets them (run 50404548791: 0 skipped).

### Run the performance tests

Needs Apache JMeter 5.6.3 and Java 17+. Six pages, 1 / 10 / 30 users, 3 runs each, about 9 x 6 minutes; criteria in `docs/planning/test-plan.md` section 3.1. Commands and options: [`performance/README.md`](performance/README.md); results and their evaluation: `performance/results/`.

### Continuous integration

GitHub Actions (`.github/workflows/ci.yml`, described in [`ci/README.md`](ci/README.md)) runs on every push and pull request: PHPStan level 6 (must pass) and level 8 (report only), Python tooling, the PHPUnit stages (`scripts/run-all.sh --phpunit-only`, enabled by the repository variable `ENABLE_PHPUNIT_STAGE=true`) and the Docker pytest tests after one database reset: `tests/system`, `tests/acceptance`, `tests/http_integration` and the framework smoke test, all with strict xfail. Evidence of a green and a deliberately red run is in [`ci/evidence/`](ci/evidence/README.md).

## Results and report

The completion report is [`report/completion-report.md`](report/completion-report.md); every number in it names the file or CI run it comes from. Defects: `defects/defect-register.md`; traceability: `docs/traceability/traceability-matrix.md`.

## Conventions

- IDs: requirements `REQ-nn`, test cases `TC-<feature>-<technique>-<nn>` (e.g. `TC-F4-DT-03`), defects `DEF-nnn`.
- Every change goes through a pull request reviewed by one other member. `main` is protected since 19 Dec 2026: a pull request, 1 approving review, the review of the code owner (`.github/CODEOWNERS`, the repository owner) and the four CI checks. How often this was followed is counted in section 2 of the completion report.
- TDD commits are small and never squashed (`red: …`, `green: …`, `refactor: …`).
- All evidence (logs, screenshots, reports) comes from our own runs.
