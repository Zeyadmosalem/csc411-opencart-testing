# CI pipeline

**Owner:** Zeyad Mohamed Salem · **Workflow:** [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) · **Runs on:** every push and pull request (and manually via *Run workflow*)

## Current stages

| Job | Step | Pass rule |
| --- | --- | --- |
| Static analysis | Check out OpenCart 4.1.0.4 into `sut/`, `composer install`, download PHPStan 2.1.33 | — |
| Static analysis | PHPStan at OpenCart's own level 6 on the in-scope modules ([`phpstan-files.txt`](phpstan-files.txt)) | Must report 0 errors |
| Static analysis | PHPStan level 8 on the same files | Report only (uploaded as the `phpstan-level8` artifact); the 266 findings are triaged in [`docs/static-analysis/phpstan-triage.md`](../docs/static-analysis/phpstan-triage.md) |
| Test tooling | Install `requirements.txt` (pytest, pytest-playwright, pytest-bdd, requests) and check they import | Must install cleanly |

[`phpstan.neon`](phpstan.neon) reuses OpenCart's own `phpstan.neon` (level 6, registry extension, ignore list) and only turns off "unmatched ignore pattern" notices, which appear because we analyse a subset of the code (triage SA-06).

## Stages still to add

Each stage is added when the team's tests for it are merged. Stages run in this order and the pipeline stops at the first failing stage.

| Stage | Needs | Owner of the tests |
| --- | --- | --- |
| Start OpenCart (Docker Compose) and reset the database | Docker set-up and reset script | Moustafa |
| Component tests (PHPUnit) | Test doubles and component tests | Moustafa |
| Integration tests (PHPUnit + HTTP) | Integration tests | Moustafa, Abdelrahman |
| System tests (pytest + Playwright) | Page objects, fixtures, system tests, EP/BVA tests | Abdelrahman, Zeyad |
| Acceptance tests (pytest-bdd) | ATDD cases and BDD scenarios | Abdelrahman |

Once Moustafa's one-command suite exists, the test stages call that command so CI and local runs are identical.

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
