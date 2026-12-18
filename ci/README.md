# CI pipeline

**Owner:** Zeyad Mohamed Salem · **Workflow:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) · **Runs on:** every push and pull request (and manually via *Run workflow*)

## Current stages

| Job | Step | Pass rule |
| --- | --- | --- |
| Static analysis | Check out OpenCart 4.1.0.4 into `sut/`, `composer install`, download PHPStan 2.1.33 | — |
| Static analysis | PHPStan at OpenCart's own level 6 on the in-scope modules ([`phpstan-files.txt`](phpstan-files.txt)) | Must report 0 errors |
| Static analysis | PHPStan level 8 on the same files | Report only (uploaded as the `phpstan-level8` artifact); the 266 findings are triaged in [`docs/static-analysis/phpstan-triage.md`](../docs/static-analysis/phpstan-triage.md) |
| Test tooling | Install `requirements.txt` (pytest, pytest-playwright, pytest-bdd, requests) and check they import | Must install cleanly |
| PHPUnit stage | Placeholder, skipped unless `ENABLE_PHPUNIT_STAGE=true` | See below |
| System tests | Docker Compose + reset + pytest/Playwright EP/BVA suite | Must pass (strict xfail) |

[`phpstan.neon`](phpstan.neon) reuses OpenCart's own `phpstan.neon` (level 6, registry extension, ignore list) and only turns off "unmatched ignore pattern" notices, which appear because we analyse a subset of the code (triage SA-06).

## System tests stage (added)

Job `system-tests` runs after `static-analysis` and `test-tooling` (`needs:`), so a failure in an earlier stage stops the pipeline before Docker is started. There is no `continue-on-error` on any stage except the report-only PHPStan level 8 step.

| Step | What it does | Pass rule |
| --- | --- | --- |
| Install | `pip install -r requirements.txt`, then `python -m playwright install --with-deps chromium` | Must install cleanly |
| Start OpenCart | `docker compose up -d --build --wait --wait-timeout 300` (step timeout 15 min; first build ~3 min) | Both services healthy |
| Reset | `scripts/reset-db.sh` | Exit 0 |
| Run | `python -m pytest tests/system -o xfail_strict=true --junitxml=test-results/epbva.xml -q -rxs` with `OC_BASE_URL=http://localhost:8080`, `OC_ADMIN_PASSWORD=admin123` | Any failed test, error, or unexpectedly passing `xfail` fails the stage |
| Artifacts (`if: always()`) | `system-test-results`: `test-results/epbva.xml`, `docker.log`, `opencart-error.log`, and `artifacts/` (failure screenshots) | — |
| Teardown (`if: always()`) | `docker compose down -v` | — |

How known defects are shown without hiding anything:

- Tests for open defects (DEF-001 / RR-05 coupon end date, F2-EP-05) are `xfail(strict=True)`. They are listed in the log (`-rxs`) and in the `EP/BVA summary` line of `tests/system/conftest.py`, and the run stays green only while the defect is still there. When a developer fixes the defect the test XPASSes, strict mode turns that into a failure, and the marker must then be removed.
- `-o xfail_strict=true` on the command line makes every `xfail` strict, even one added later without `strict=True`.
- A normal failing assertion fails the stage and the job, so the run is red. The controlled-failure branch (`ci/controlled-failure`, see below) uses exactly this.

Job `phpunit-stage` (placeholder, see next section) sits between them: `system-tests` waits for it when it is enabled and ignores it when it is skipped.

Workflow settings: `permissions: contents: read`, concurrency group per workflow and ref with `cancel-in-progress` (a new push cancels the older run on the same ref), job timeouts of 20 / 10 / 30 / 30 minutes, actions pinned to major tags (`actions/checkout@v4`, `actions/setup-python@v5`, `actions/upload-artifact@v4`, `shivammathur/setup-php@v2`).

## PHPUnit stage (placeholder, off by default)

Moustafa's branches (`moustafa/component-tests`, `moustafa/integration-tests`, `moustafa/phpunit-doubles`, one-command runner `scripts/run-all.sh`) are not on `main` yet. Job `phpunit-stage` is already in the workflow but only runs when the repository variable `ENABLE_PHPUNIT_STAGE` equals `true`, so today it is skipped and nothing references a missing file.

Switch it on after Moustafa's PRs are merged:

1. Confirm on `main`: `scripts/run-all.sh` exists, runs from the repository root with the Docker stack already up and reset, exits non-zero on any failure, and installs nothing it needs from the network except through `composer install`.
2. If PHPUnit needs Composer dependencies, add a step before "Run PHPUnit" in `phpunit-stage` (for example `composer install --no-interaction --prefer-dist` in the directory that holds his `composer.json`), and write PHPUnit's JUnit XML into `test-results/` so it is uploaded.
3. If the integration tests connect to MySQL from the host, they use `127.0.0.1:3307` (published by `docker-compose.yml`); no extra setup is needed on the runner.
4. In GitHub: Settings, Secrets and variables, Actions, Variables, new repository variable `ENABLE_PHPUNIT_STAGE` = `true`. (Or delete the `if:` line of the job.)
5. Push a branch and check that `phpunit-stage` goes green before `system-tests` starts. If the variable is `true` but `scripts/run-all.sh` is missing, the job fails on purpose with an error message.
6. Optional: make `phpunit-stage` and `system-tests` required status checks in branch protection.

The stage starts its own Docker stack because every job runs on a fresh runner. Acceptance tests (pytest-bdd) are added the same way after `system-tests`.

## Stages still to add

| Stage | Needs | Owner of the tests |
| --- | --- | --- |
| Acceptance tests (pytest-bdd) | ATDD cases and BDD scenarios | Abdelrahman |

## Run the system stage locally

```bash
docker compose up -d --build --wait
scripts/reset-db.sh
OC_BASE_URL=http://localhost:8080 OC_ADMIN_PASSWORD=admin123 \
  python -m pytest tests/system -o xfail_strict=true --junitxml=test-results/epbva.xml -q -rxs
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
