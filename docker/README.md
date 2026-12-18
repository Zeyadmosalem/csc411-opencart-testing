# Test environment (Docker)

**Owner:** Moustafa Gaballa Abdelhamid · **SUT:** OpenCart 4.1.0.4 · **Runtime:** PHP 8.2 + Apache, MySQL 8.0.40

## Start, reset, stop

Needs Docker Desktop (Windows/macOS) or Docker Engine + Compose v2 (Linux). Run from the repository root.

| What | Command | Time |
| --- | --- | --- |
| Start (first run builds the image, ~3 min) | `docker compose up -d --build --wait` | ~16 s after the first build |
| Reset to the baseline (before every full test run) | `scripts/reset-db.sh` (Git Bash / Linux / macOS) or, in Windows PowerShell, `powershell -ExecutionPolicy Bypass -File scripts\reset-db.ps1` (Windows PowerShell 5.1 blocks local scripts by default; PowerShell 7 can run `.\scripts\reset-db.ps1` directly) | ~2 s |
| Stop and remove everything | `docker compose down` | — |

| Where | URL / address | Login |
| --- | --- | --- |
| Storefront | http://localhost:8080/ | customers below |
| Admin | http://localhost:8080/admin/ | `admin` / `admin123` |
| MySQL (for PHPUnit integration tests from the host) | `127.0.0.1:3307`, database `opencart` | `opencart` / `opencart` |

These passwords exist only in this local test environment.

On the first admin login the dashboard shows OpenCart's "Important Security Notification" asking to rename the `admin` folder. Close it with the × button. UI tests that open the dashboard must do the same.

## How it works

| Piece | File | Notes |
| --- | --- | --- |
| Web image | [`web/Dockerfile`](web/Dockerfile) | Official release zip, pinned by version and SHA-256. `system/storage` is moved outside the web root and `install/` is moved out of the web root to `/opt/opencart-install` (kept only for `scripts/generate-base-sql.sh`), as OpenCart advises. Timezone is UTC. |
| Config | [`web/config.php`](web/config.php), [`web/admin-config.php`](web/admin-config.php) | What OpenCart's installer writes, but the URL and DB settings come from environment variables (`OC_HTTP_SERVER`, `OC_DB_*`). |
| Baseline database | [`db/initdb/01-opencart-base.sql`](db/initdb/01-opencart-base.sql) | A fresh install with the default sample data, made by OpenCart's own CLI installer ([`scripts/generate-base-sql.sh`](../scripts/generate-base-sql.sh)). Do not edit by hand. Regenerate it only if the OpenCart version changes. |
| Test data | [`db/initdb/02-seed.sql`](db/initdb/02-seed.sql) | The team's data (table below). Edit this file to change test data, then reset. |
| Reset | [`db/reset.sh`](db/reset.sh) + `scripts/reset-db.*` | Drops the database, reloads both SQL files, then clears OpenCart's cache, sessions and error log. |

The database lives in memory (tmpfs), so it is fast and every start of the `db` container is a clean baseline. Nothing survives `docker compose down` or a `db` restart, by design.

Do not run tests during a reset. Requests that arrive in those ~2 seconds fail with "table doesn't exist". The reset clears the error log afterwards, so `/var/www/storage/logs/error.log` in the `web` container only holds errors from your test run:

```bash
docker compose exec web cat /var/www/storage/logs/error.log
```

To serve on another URL (for example in CI), set `OC_HTTP_SERVER=http://host:port/` before `docker compose up`.

## Seeded test data

All IDs start at 1000 so they never clash with the sample data. Dates are set relative to the day of the reset (`CURDATE()`, UTC), so date rules give the same result whenever the data is loaded. Expected values below were checked on 15 Dec 2026.

### Products

| ID | Name | Price | Stock | Min qty | For |
| --- | --- | --- | --- | --- | --- |
| 1000 | CSC411 Limited Stock Widget | 50.00 | 5 | 1 | REQ-06: 6 in the cart flags the line out of stock |
| 1001 | CSC411 Minimum Three Pack | 10.00 | 100 | **3** | REQ-03 |
| 1002 | CSC411 Colour Option Shirt | 25.00 | 100 | 1 | REQ-04: required "Select" option (Red / Blue); in Monitors, a subcategory of Components (REQ-07g) |
| 1003 | CSC411 Plain Taxable Item | 100.00 | 1000 | 1 | REQ-05 taxes ("Taxable Goods"); target of `TESTPRODUCT`; subtotal 100.00 for the `TESTMIN100` boundary |
| 1004 | CSC411 Sold Out Gadget | 20.00 | 0 | 1 | Out of stock |
| 1005 | CSC411 Disabled Product | 30.00 | 100 | 1 | Disabled: must never appear in search (REQ-01) |
| 1006 | CSC411 Ninety-Nine Item | 99.99 | 100 | 1 | `TESTMIN100` boundary: subtotal 99.99 (TC-F4-BVA-01) |
| 1007 | CSC411 One Cent Item | 0.01 | 100 | 1 | With 1003: subtotal 100.01 (TC-F4-BVA-03) |
| 1008 | CSC411 Engraved Mug | 15.00 | 100 | 1 | REQ-04 second sentence (TC-F2-EP-06): required text option 1000 "Engraving code", pattern `/^[A-Z]{3}-[0-9]{4}$/` (e.g. `ABC-1234` valid, `n/a` invalid) |

The other products are untaxed, so expected totals are simple. All have the tag `csc411`, so searching `csc411` returns every enabled one (1000–1004, 1006–1008).

**Tax depends on the address.** Tax class 9 is charged by **shipping address**, and its rates (VAT 20 % + eco tax 2.00) belong to the UK tax zone. A guest sees product 1003 as $122.00 (the store's default UK address). The seeded shoppers 1000 and 1001 have a Cairo (Egypt) address, so for them the cart shows 100.00 with **no tax**. Use a guest, or add a UK address, when a test needs tax.

### Customers (password `Test@1234` for all)

| ID | E-mail | Use it for |
| --- | --- | --- |
| 1000 | test.customer@example.com | Main shopper. Has an address (Cairo, Egypt: no UK tax, see above). Has already used `TESTONCEPERCUST` once. |
| 1001 | second.customer@example.com | Second shopper (per-customer coupon limits). Has an address. |
| 1002 | lockout.customer@example.com | Login lockout tests only (REQ-10), so a lockout never blocks other tests |
| 1003 | disabled.customer@example.com | Disabled account |

### Coupons (REQ-07 decision table, REQ-08 discount types)

"Good" coupons are valid from 30 days ago to 30 days ahead, with no minimum total and no usage limit. Each coupon below breaks one condition.

| Code | Type | Condition tested | Expected |
| --- | --- | --- | --- |
| `TEST10P` | 10 % | all true | accepted (checked: −10.00 on a 100.00 subtotal) |
| `TESTFIXED20` | 20.00 fixed | all true | accepted |
| `TESTFREESHIP` | free shipping | all true | accepted, shipping removed |
| `TESTMIN100` | 10 % | (c) minimum total 100.00 | rejected below 100.00; boundary rows TC-F4-BVA-01…03 |
| `TESTDISABLED` | 10 % | (a) status disabled | rejected |
| `TESTEXPIRED` | 10 % | (b) ended yesterday | rejected |
| `TESTFUTURE` | 10 % | (b) starts tomorrow | rejected |
| `TESTENDSTODAY` | 10 % | (b) **ends today** | should be accepted (end date inclusive), but **rejected: defect RR-05, reproduced 15 Dec 2026** |
| `TESTSTARTSTODAY` | 10 % | (b) starts today | accepted |
| `TESTNODATES` | 10 % | (b) empty dates = no limit | accepted |
| `TESTUSEDUP` | 10 % | (d) uses per coupon 1, used once | rejected |
| `TESTONCEPERCUST` | 10 % | (e) uses per customer 1 | rejected for customer 1000; accepted for 1001 |
| `TESTLOGIN` | 10 % | (f) login required | rejected as guest; accepted when logged in |
| `TESTPRODUCT` | 10 % | (g) restricted to product 1003 | accepted only with 1003 in the cart |
| `TESTCATEGORY` | 10 % | (g) restricted to Components (25) | accepted with 1002 in the cart (subcategory Monitors) |

OpenCart's own sample coupons (`2222`, `3333`, `1111`) are disabled and out of date; ignore them.
