# CI evidence (our own runs, 18 Dec 2026)

| Run | Branch | Result | System-test summary | Link |
| --- | --- | --- | --- | --- |
| 50371044003 | `main` (merge of PR #16, all four CI stages of the pipeline on `main`) | **Green** | 73 passed, 0 failed, 2 xfailed, 1 skipped | https://github.com/Zeyadmosalem/csc411-opencart-testing/actions/runs/50371044003 |
| 50371172157 | `ci/controlled-failure` (commit `0ff7524`) | **Red** (the System tests job failed; PHPStan and tooling jobs passed) | 1 failed, 72 passed, 2 xfailed, 1 skipped | https://github.com/Zeyadmosalem/csc411-opencart-testing/actions/runs/50371172157 |

- `green/run-50371044003-main.log` and `red/run-50371172157-controlled-failure.log` are the full `gh run view --log` output of those runs.
- The red run came from one deliberately wrong expectation in `tests/system/test_epbva_search.py:43` (`TC-F1-EP-09`), pushed on branch `ci/controlled-failure`. The log shows `AssertionError: assert [] == ['CONTROLLED ... expectation']` and a failed pipeline. That branch must never be merged.
- The PHPUnit stage is skipped in both runs by design until the repository variable `ENABLE_PHPUNIT_STAGE=true` is set after Moustafa's suites reach `main` (see `ci/README.md`).
- Screenshots of the Actions pages can be added next to the logs; the logs and run links above are the primary evidence.
