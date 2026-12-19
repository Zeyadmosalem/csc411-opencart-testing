# Pending defect drafts: SA-04, SA-05 (and one new finding)

**Author:** Zeyad Mohamed Salem (drafted with Claude) · **Date:** 18 Dec 2026 · **Status:** draft for Osama, who owns the defect register. Nothing here edits his files.

Method: each static-analysis finding was verified with the fp-check procedure (restate the claim, trace source to sink, run it against the Docker environment) before any defect number was proposed. All evidence below comes from real runs on 18 Dec 2026 against OpenCart 4.1.0.4 (PHP 8.2.37) at the seeded baseline.

## Verdicts

| Finding | Claim (phpstan-triage.md) | Verdict | Log as defect? |
| --- | --- | --- | --- |
| SA-04 | `json_encode()` returns `false` on invalid UTF-8, so a response is empty | **False positive** (not reachable over HTTP) | No. Optional informational note |
| SA-05 | `json_encode()` of custom fields / addresses can return `false`, order data silently lost | **False positive** (not reachable over HTTP) | No. Optional informational note |
| F2-EP-05 | Add to cart accepts an option value that does not belong to the product | **True positive** (new, found by TC-F2-EP-05) | Yes, proposed as DEF-003 |

The numbers DEF-003 / DEF-004 were reserved for SA-04 / SA-05. Because both are false positives, **DEF-003 is proposed for the new F2-EP-05 finding instead and DEF-004 stays unused**. Osama decides the final numbering. _Correction of 19 Dec 2026: DEF-004 is no longer unused; the test lead registered the Eco Tax finding of the run of the 17 cases as DEF-004 (`defects/defect-register.md` v1.2)._

## SA-04 and SA-05: why they are not defects (fp-check)

**Claim restated.** SA-04: if a request field containing bytes that are not valid UTF-8 ends up inside the array passed to `json_encode()`, the call returns `false`, `Response::setOutput(string)` receives it as `""`, and the browser gets an empty body with no error message. SA-05: the same `false` reaches `DB::escape()` for `custom_field` and address data in `catalog/model/checkout/order.php` (lines 93, 213) and is stored as an empty string.

**Data-flow trace.**
1. `system/library/request.php` `clean()` (line 117) runs `trim(htmlspecialchars((string)$data, ENT_COMPAT, 'UTF-8'))` on every GET, POST, cookie and server value. Without `ENT_SUBSTITUTE`, `htmlspecialchars` returns an **empty string** for input that is not valid UTF-8.
2. So invalid bytes never reach the controllers. A field that contained them is seen as empty, and the normal validation rule for an empty field fires.
3. The `$json` arrays built in `register.php`, `login.php`, `review.php` hold only fixed language strings and tokens; user text is not echoed into them, so there is no second route to `json_encode()`.
4. Order `custom_field` / address values come from session data that was filled from the cleaned request, or from the database (utf8mb4, valid by construction). An attacker cannot place invalid UTF-8 there over HTTP.

**Runtime evidence** (raw `%FF%FE` bytes in the body):

| Request | Response |
| --- | --- |
| Register, `firstname=%FF%FE` | HTTP 200, `{"error":{"firstname":"First Name must be between 1 and 32 characters!"}}` |
| Review, `author=Tes%FFter`, `text=%FF%FE...` | HTTP 200, `{"error":{"author":"Review Name must be between 3 and 25 characters!","text":"Review Text must be between 25 and 1000 characters!"}}` |
| Guest checkout `checkout/register.save`, `shipping_address_1=%FF%FE` | HTTP 200, `{"error":{"shipping_address_1":"Address 1 must be between 3 and 128 characters!", ...}}` |

No empty body, no data stored. The account was not created (`SELECT COUNT(*)` on `oc_customer` is 0).

**Residual (informational only).** The `string|false` typing gap is real in the code, but no input path reaches it. A hardening change (`JSON_THROW_ON_ERROR` or `JSON_INVALID_UTF8_SUBSTITUTE`) is cheap, yet it is not a test-visible defect. Suggest recording SA-04 / SA-05 in the triage table as "Not exploitable: invalid UTF-8 is blanked by `Request::clean()`", and updating the severity column from "Genuine (Low/Medium)" accordingly.

**Automated tests** (pin the safe behaviour, would fail if an empty body or stored data appeared): `tests/system/test_sa04_sa05_invalid_utf8.py`, cases `SA-04` and `SA-05`. Both pass.

## Proposed DEF-003: add to cart accepts an option value that does not belong to the product

| Field | Value |
| --- | --- |
| Proposed ID | DEF-003 (finding ID F2-EP-05, test case TC-F2-EP-05) |
| Requirement | REQ-04 (required option must be chosen before the product is added). The case is exploratory: the requirement text covers a missing option, not a wrong one |
| Severity (proposed) | Medium: a cart line for a product that requires an option can be created and checked out without a valid option, so the order lacks the option the shop needs (colour/size) |
| Status | Reproduced, not yet in the register |

**Repro** (product 1002 *CSC411 Colour Option Shirt*, required option id 1000 with values Red = 1000, Blue = 1001):
1. Fresh guest session, `POST index.php?route=checkout/cart.add&language=en-gb` with `product_id=1002&quantity=1&option[1000]=6000` (6000 does not belong to the product).
2. Open the cart page.

**Expected (from REQ-04):** not added, an error on the option.
**Actual:** `{"success":"Success: You have added ..."}`. The cart shows *CSC411 Colour Option Shirt*, quantity 1, price 25.00, with **no option listed**; `checkout/checkout` is **not** redirected back to the cart (checkout is allowed). Compare: omitting `option` entirely is correctly rejected with `{"error":{"option_1000":"Select required!"}}` (TC-F2-EP-02, passes).

**Evidence:** `tests/system/test_epbva_option.py::test_option_unknown_value_id_is_not_added[TC-F2-EP-05]`, marked `xfail(strict=True)`, so it turns into a failure the day the defect is fixed.

## Notes for Osama

- The test for DEF-001 (TC-F4-BVA-06) is `xfail(strict=True)` as well, reproduced again on 18 Dec 2026 (`TESTENDSTODAY` rejected on its end date).
- TC-F3-BVA-01 actual behaviour (previously unknown): quantity `-1` on the cart edit removes the line (treated as 0). No negative total appears, so the invariant holds; not a defect.
