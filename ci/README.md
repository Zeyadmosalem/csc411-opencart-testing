# CI pipeline

**Owner:** Zeyad Mohamed Salem · **Workflow:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) · **Runs on:** every push and pull request (and manually via *Run workflow*)

## Current stages

| Job | Step | Pass rule |
| --- | --- | --- |
| Static analysis | Check out OpenCart 4.1.0.4 into `sut/`, `composer install`, download PHPStan 2.1.33 | — |
| Static analysis | PHPStan at OpenCart's own level 6 on the in-scope modules ([`phpstan-files.txt`](phpstan-files.txt)) | Must report 0 errors |
| Static analysis | PHPStan level 8 on the same files | Report only (uploaded as the `phpstan-level8` artifact); the 266 findings are triaged in [`docs/static-analysis/phpstan-triage.md`](../docs/static-analysis/phpstan-triage.md) |
| Test tooling | Install `requirements.txt` (pytest, pytest-playwright, pytest-bdd, requests) and check they import | Must install cleanly |
| PHPUnit stage | `scripts/run-all.sh --phpunit-only` (doubles, component, tdd, integration; known-defect report-only), runs when `ENABLE_PHPUNIT_STAGE=true` (set 18 Dec 2026) | Required stages must pass; see below |
| System tests | Docker Compose + reset + pytest/Playwright EP/BVA suite (`tests/system`) | Must pass (strict xfail); 0 skipped |
| Acceptance, HTTP integration, smoke | `tests/acceptance` (pytest-bdd), `tests/http_integration`, `tests/test_framework_smoke.py` on the same stack and reset, after `tests/system` | Each must pass |

[`phpstan.neon`](phpstan.neon) reuses OpenCart's own `phpstan.neon` (level 6, registry extension, ignore list) and only turns off "unmatched ignore pattern" notices, which appear because we analyse a subset of the code (triage SA-06).

## System tests stage (added)

Job `system-tests` runs after `static-analysis` and `test-tooling` (`needs:`), so a failure in an earlier stage stops the pipeline before Docker is started. There is no `continue-on-error` on any stage except the report-only PHPStan level 8 step.

| Step | What it does | Pass rule |
| --- | --- | --- |
| Install | `pip install -r requirements.txt`, then `python -m playwright install --with-deps chromium` | Must install cleanly |
| Start OpenCart | `docker compose up -d --build --wait --wait-timeout 300` (step timeout 15 min; first build ~3 min) | Both services healthy |
| Reset | `scripts/reset-db.sh` | Exit 0 |
| Run | `python -m pytest tests/system -o xfail_strict=true --junitxml=test-results/epbva.xml -q -rxs` with `OC_BASE_URL=http://localhost:8080`, `OC_ADMIN_PASSWORD=admin123` and the seed variables below | Any failed test, error, or unexpectedly passing `xfail` fails the stage |
| Run | `python -m pytest tests/acceptance ...` (`acceptance.xml`), then `tests/http_integration` (`http-integration.xml`), then `tests/test_framework_smoke.py` (`smoke.xml`), each with `-o xfail_strict=true -q -rxs` | Each is a required step; the first failure fails the job |
| Artifacts (`if: always()`) | `system-test-results`: `test-results/*.xml`, `docker.log`, `opencart-error.log`, and `artifacts/` (failure screenshots) | — |
| Teardown (`if: always()`) | `docker compose down -v` | — |

How known defects are shown without hiding anything:

- Tests for open defects (DEF-001 / RR-05 coupon end date, F2-EP-05) are `xfail(strict=True)`. They are listed in the log (`-rxs`) and in the `EP/BVA summary` line of `tests/system/conftest.py`, and the run stays green only while the defect is still there. When a developer fixes the defect the test XPASSes, strict mode turns that into a failure, and the marker must then be removed.
- `-o xfail_strict=true` on the command line makes every `xfail` strict, even one added later without `strict=True`.
- A normal failing assertion fails the stage and the job, so the run is red. The controlled-failure branch (`ci/controlled-failure`, see below) uses exactly this.

Job `phpunit-stage` (see next section) sits between them: `system-tests` waits for it when it is enabled and ignores it when it is skipped.

Workflow settings: `permissions: contents: read`, concurrency group per workflow and ref with `cancel-in-progress` (a new push cancels the older run on the same ref), job timeouts of 20 / 10 / 30 / 30 minutes, actions pinned to major tags (`actions/checkout@v4`, `actions/setup-python@v5`, `actions/upload-artifact@v4`, `shivammathur/setup-php@v2`).

## PHPUnit stage (on since 18 Dec 2026)

Job `phpunit-stage` runs `bash scripts/run-all.sh --phpunit-only`: it starts the Docker stack, resets the database and runs, inside the `tests` container (PHP 8.2 + Xdebug, `composer install` and the OpenCart `sut/` checkout happen there), the stages **doubles, component, tdd, integration**, which must pass, then the report-only `known-defect` group (DEF-001, DEF-002), which is listed as XFAIL and never fails the job. `--phpunit-only` skips the pytest stage because `system-tests` runs it in its own job. The job is guarded by `if: vars.ENABLE_PHPUNIT_STAGE == 'true'`, so today it is skipped. Every script it needs is on `main`.

Switch it on (done: variable set on 18 Dec 2026, first green run on all four jobs is 50400939092):

1. In GitHub: Settings, Secrets and variables, Actions, Variables, new repository variable `ENABLE_PHPUNIT_STAGE` = `true`. (Or delete the `if:` line of the job.)
2. Push a branch and check that `phpunit-stage` goes green before `system-tests` starts (it runs after `static-analysis` and `test-tooling`). The step log ends with the stage summary (`doubles PASS ...`, `known-defect XFAIL ...`).
3. If the variable is `true` but `scripts/run-all.sh` or `scripts/phpunit-stages.sh` is missing, the job fails on purpose with an error message.
4. Optional: make `phpunit-stage` and `system-tests` required status checks in branch protection.

Results (`test-results/<UTC date_time>/`: console, JUnit XML and testdox per stage, `summary.txt`) are uploaded as the `phpunit-results` artifact. Running `scripts/run-all.sh` without the flag (locally) also runs the pytest system stage and prints one combined summary.

The stage starts its own Docker stack because every job runs on a fresh runner.

### Seed variables (why nothing is skipped)

Four `tests/system` tests (`test_cart_system.py`, `test_coupon_system.py`) skip themselves when the id or code of a seeded record is not given. The job sets them from [`docker/db/initdb/02-seed.sql`](../docker/db/initdb/02-seed.sql) (table in [`docker/README.md`](../docker/README.md)):

| Variable | Value | Seed record |
| --- | --- | --- |
| `OC_MIN_QTY_PRODUCT_ID` | `1001` | CSC411 Minimum Three Pack (minimum quantity 3) |
| `OC_OUT_OF_STOCK_PRODUCT_ID` | `1004` | CSC411 Sold Out Gadget (stock 0) |
| `OC_COUPON_VALID` | `TEST10P` | 10 % coupon, valid window, no restrictions |
| `OC_COUPON_EXPIRED` | `TESTEXPIRED` | ended yesterday |

If you change the seed ids, change them here and in `.github/workflows/ci.yml`. A skip in the run summary means one of these is missing again.

## Stages still to add

None for pytest: acceptance (pytest-bdd), HTTP integration and smoke run in `system-tests` after `tests/system`.

## Run the system stage locally

```bash
docker compose up -d --build --wait
scripts/reset-db.sh
export OC_BASE_URL=http://localhost:8080 OC_ADMIN_PASSWORD=admin123 \
  OC_MIN_QTY_PRODUCT_ID=1001 OC_OUT_OF_STOCK_PRODUCT_ID=1004 \
  OC_COUPON_VALID=TEST10P OC_COUPON_EXPIRED=TESTEXPIRED
python -m pytest tests/system -o xfail_strict=true --junitxml=test-results/epbva.xml -q -rxs
python -m pytest tests/acceptance -o xfail_strict=true -q -rxs
python -m pytest tests/http_integration -o xfail_strict=true -q -rxs
python -m pytest tests/test_framework_smoke.py -o xfail_strict=true -q -rxs
docker compose down -v
```

## Run the static analysis locally

```bash
git clone --branch 4.1.0.4 --depth 1 https://github.com/opencart/opencart.git sut
(cd sut && composer install)
mkdir -p tools && curl -sSfL -o tools/phpstan.phar \
  https://github.com/phpstan/phpstan/releases/download/2.1.33/phpstan.phar
ci/run-phpstan.sh      # level 6, must pass
ci/run-phpstan.sh 8    # level 8, expected to report 266 errors
```

`sut/` and `tools/` are git-ignored.

## Evidence for the report (week 2)

The spec asks for one green run and one controlled failing run. Procedure:

1. Green run: the latest run on `main` with every stage passing. Save a screenshot of the run summary and the log of each stage in `ci/evidence/green/`.
2. Controlled red run: on a branch named `ci/controlled-failure`, change one assertion so it must fail (for example expect a wrong cart total), push, and let CI fail at that stage. Save the screenshot and the failing log in `ci/evidence/red/`. Close the branch without merging.
3. Record both run links and dates in the completion report.
