# Static Analysis – PHPStan

**Owner:** Zeyad Mohamed Salem · **Date:** 6 Dec 2026 · **Tool:** PHPStan 2.1.33 on PHP 8.3 · **Code:** OpenCart 4.1.0.4 (GitHub tag)

## Scope and commands

Files analysed (the in-scope modules):

`catalog/model/marketing/coupon.php`, `system/library/cart/cart.php`, `catalog/controller/checkout/` (all), `catalog/controller/account/register.php`, `catalog/controller/account/login.php`, `catalog/model/catalog/product.php`, `catalog/controller/product/review.php`, `catalog/controller/product/search.php`, `catalog/model/checkout/order.php`, `extension/opencart/catalog/model/total/coupon.php`, `system/helper/validation.php`.

```bash
# from the root of the opencart repository (tag 4.1.0.4), after `composer install`
php phpstan.phar analyse -c phpstan.neon --no-progress $FILES            # run 1: project's own config (level 6)
php phpstan.phar analyse -c phpstan.neon -l 8 --no-progress --error-format=raw $FILES   # run 2: stricter level 8
```

Raw output: `phpstan/phpstan-level6-project-config.txt` and `phpstan/phpstan-level8-raw.txt`.

## Results overview

| Run | Level | Reported | Genuine | Irrelevant / false positive |
| --- | --- | --- | --- | --- |
| 1 – project config | 6 | 4 | 0 | 4 (unused ignore patterns, because only part of the code base was analysed) |
| 2 – stricter | 8 | 266 code findings + 4 config notices | 2 groups (27 findings) | 239 findings + 4 notices |

**Update 18 Dec 2026:** the table above is the original triage. After fp-check verification the two `json_encode` groups (SA-04, 17 findings; SA-05, 10 findings) are false positives, so the genuine groups are SA-07 to SA-09 only (see the Conclusion).

At the level the OpenCart team uses, the in-scope code is clean. Level 8 adds null-safety and strict-type checks, which produce many warnings caused by OpenCart's dynamic registry.

## Triage of level 8 findings

| # | Message (grouped) | Count | Where | Classification | Explanation | Proposed resolution |
| --- | --- | --- | --- | --- | --- | --- |
| SA-01 | `Call to an undefined method object::get()/query()/getId()/escape()/…` | 79 | `cart.php`, controllers | Irrelevant (false positive) | Registry services (`db`, `config`, `customer`) are declared as plain `object`; methods exist at run time. | None for testing; upstream could add typed properties. |
| SA-02 | `Cannot call method …() on Proxy<…>\|null` | 154 | All controllers | Irrelevant (false positive) | `$this->load->model()` stores a proxy that PHPStan sees as nullable; the loader always sets it before use. | None. |
| SA-03 | `Property Cart::$db (object) does not accept object\|null` | 6 | `system/library/cart/cart.php:44–49` | Irrelevant | Registry `get()` is typed nullable; services are always registered at start-up. | None. |
| SA-04 | `Response::setOutput() expects string, string\|false given` | 17 | `checkout/*.php`, `account/register.php`, `account/login.php`, `product/review.php` | ~~Genuine (Low)~~ **False positive (verified, 18 Dec 2026)** | `json_encode()` returns `false` on invalid UTF-8; the response body would then be empty and the browser shows no error message. | Use `JSON_THROW_ON_ERROR` or `JSON_INVALID_UTF8_SUBSTITUTE`. Test: submit a field with invalid UTF-8 bytes via HTTP and check the response. **Update 18 Dec 2026:** the original finding text above is kept as first written. fp-check showed `Request::clean()` (`system/library/request.php` line 117) runs `htmlspecialchars()` without `ENT_SUBSTITUTE` on every GET, POST, cookie and server value, which returns an empty string for invalid UTF-8, so the bytes never reach `json_encode()`; the field is seen as empty and normal validation fires. Run against the Docker environment, `%FF%FE` in register, review and guest-checkout fields gave a normal field error, no empty body, no stored data. The `string\|false` typing gap remains but is unreachable over HTTP, so no defect is logged. Evidence: `docs/test-design/pending-defects-sa04-sa05.md`, `tests/system/test_sa04_sa05_invalid_utf8.py`. |
| SA-05 | `DB::escape() expects string, string\|false given` | 10 | `catalog/model/checkout/order.php:93, 213` | ~~Genuine (Medium)~~ **False positive (verified, 18 Dec 2026)** | `json_encode()` of custom fields / addresses can return `false`; it is stored as an empty string, so order address or custom-field data is lost silently. | Same fix as SA-04; add an integration test that places an order with non-UTF-8 custom field data. **Update 18 Dec 2026:** same cause and verdict as SA-04. Order `custom_field` and address data come from the cleaned request or from the utf8mb4 database, so invalid UTF-8 cannot be placed there over HTTP; no data was stored or lost in the guest-checkout run. Not logged as a defect. |
| SA-06 | Config notices "ignored pattern was not matched" | 4 | `phpstan.neon` | Irrelevant | Caused by analysing only a subset of files. | None. |

## Manual code review findings (same files)

| # | Location | Finding | Classification | Proposed resolution |
| --- | --- | --- | --- | --- |
| SA-07 | `catalog/model/marketing/coupon.php:29` | End date compared as `strtotime(date_end) > now`; with a DATE column the coupon expires at the **start** of its end date. | **Genuine (Medium)** – likely defect, see RR-05 | Compare with end of day (`date_end + 1 day`) or use `>=` on dates. Confirm with BVA tests. |
| SA-08 | `catalog/model/marketing/coupon.php:62–80` | Inside the category loop, `continue` only continues the inner loop, so a product in two eligible categories is added to `$product_data` twice. | Genuine (Low) – no visible effect found (later code uses `in_array`) | Use `continue 2` or `break`. Component test with a product in two coupon categories. |
| SA-09 | `system/library/cart/cart.php:349` | `update()` accepts any integer, including negative quantities, without validation. | Genuine (Medium) – see RR-04 | Validate quantity ≥ 0 in the controller. BVA test with −1. |

## Conclusion

No high-severity issues; 3 genuine findings (SA-07, SA-08, SA-09; SA-04 and SA-05 were reclassified as false positives after verification on 18 Dec 2026), of which SA-07 and SA-09 directly affect requirements in scope and are turned into test cases. The rest of the level 8 output is noise from OpenCart's dynamic registry design and is ignored with reasons.
