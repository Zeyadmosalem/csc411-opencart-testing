# CSC411 Term Project: Testing OpenCart End to End

**Course:** CSC411 – Software Verification and Validation, E-JUST (CSIT School, CSC Department)
**System under test:** OpenCart 4.1.0.4 (open-source PHP/MySQL e-commerce platform)

The team acts as an independent test team. It evaluates OpenCart against numbered requirements, designs and runs tests at several levels, manages defects, and gives a go/no-go release recommendation.

## Team

| Member | Student ID | GitHub | Main responsibility |
| --- | --- | --- | --- |
| Zeyad Mohamed Salem | 320220033 | @Zeyadmosalem | Test lead: requirements, test plan, risk register, requirements review, static analysis, EP/BVA design and automation, CI pipeline, completion report |
| Moustafa Gaballa Abdelhamid | 320230030 | @Moustafa-G | Docker environment, PHPUnit component/integration tests, test doubles, white-box coverage, TDD, root cause analysis |
| Abdelrahman Ashraf Mohamed | 320220230 | @3705 | Playwright framework, system and acceptance tests, ATDD/BDD, HTTP integration tests, performance testing (JMeter) |
| Osama Rafat Saad | 320230196 | @OsamaRafat | Decision table, state transition model, test case catalogue, defect register, confirmation and regression testing, exploratory testing, traceability |

## Repository layout

| Folder | Contents |
| --- | --- |
| `docs/planning/` | SUT documentation, test plan, risk register, requirements, architecture, review findings |
| `docs/static-analysis/` | Static analysis output and triage |
| `docs/test-design/` | EP/BVA tables, decision table, state model, test cases, traceability matrix |
| `tests/component/` | Component (unit) tests – PHPUnit |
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
scripts/reset-db.sh                   # back to the baseline + seed data (Windows: scripts\reset-db.ps1)
docker compose down                   # stop
```

Seeded products, customers and coupons, and how the environment works, are described in [`docker/README.md`](docker/README.md).

The single command that runs the whole functional suite will be added here once the first test stages exist.

## Conventions

- IDs: requirements `REQ-nn`, test cases `TC-<feature>-<technique>-<nn>` (e.g. `TC-F4-DT-03`), defects `DEF-nnn`.
- Every change goes through a pull request reviewed by one other member.
- TDD commits are small and never squashed (`red: …`, `green: …`, `refactor: …`).
- All evidence (logs, screenshots, reports) comes from our own runs.
