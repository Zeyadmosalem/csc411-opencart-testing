# CSC411 OpenCart 4.1.0.4 - Abdelrahman's test suite

Playwright framework (P3), HTTP integration tests (P7), system tests (P8), acceptance tests (P10), performance tests (P15) and reflection (P21).

## Setup (Windows Git Bash, Linux, macOS)

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    playwright install chromium

On Windows Git Bash use `source .venv/Scripts/activate`.

## Environment variables

Set with `export NAME=value` (Git Bash, Linux, macOS) or `set NAME=value` (CMD).

| Variable | Default | Purpose |
|---|---|---|
| OC_BASE_URL | http://localhost:8080 | Store address |
| OC_ADMIN_PATH | /admin/ | Admin folder |
| OC_ADMIN_USER / OC_ADMIN_PASSWORD | admin / admin | Admin login |
| OC_LANGUAGE | en-gb | Language code |
| OC_RESET_COMMAND | empty | Command that resets the seeded database before the run |
| OC_PRODUCT_ID / OC_PRODUCT_NAME / OC_SEARCH_TERM | 40 / iPhone / iphone | Main product |
| OC_SECOND_PRODUCT_ID / OC_SECOND_PRODUCT_NAME | 43 / MacBook | Second product |
| OC_OPTION_PRODUCT_ID | 30 | Product with a required option |
| OC_MIN_QTY_PRODUCT_ID | 0 | Product with minimum quantity above 1 (REQ-03 test skips if 0) |
| OC_OUT_OF_STOCK_PRODUCT_ID | 0 | Product with insufficient stock (REQ-06 test skips if 0) |
| OC_COUPON_VALID / OC_COUPON_EXPIRED | empty | Seeded coupon codes (tests skip if empty) |
| HEADLESS / SLOW_MO_MS | true / 0 | Browser mode |
| OC_TIMEOUT_MS / OC_HTTP_TIMEOUT | 15000 / 20 | Timeouts |
| ARTIFACTS_DIR | artifacts | Failure screenshots |

## Run

    pytest --collect-only -q
    pytest -m smoke
    pytest -m http_integration
    pytest -m system
    pytest -m acceptance
    pytest

Debug a failure in a visible browser:

    HEADLESS=false SLOW_MO_MS=500 pytest -m smoke

## Requirement coverage

| REQ | Test | Type |
|---|---|---|
| REQ-01 | test_search_by_name_returns_matching_product, test_search_is_case_insensitive, test_search_from_header_box_lists_product, test_search_requires_all_words_to_match | System |
| REQ-02 | test_search_without_match_shows_no_products_message, test_search_with_empty_keyword_returns_no_products | System |
| REQ-03 | test_catalog_product_is_added_to_cart_and_read_back | HTTP integration |
| REQ-03 | test_minimum_quantity_warning_blocks_checkout | System (needs seed) |
| REQ-04 | test_required_option_blocks_add_to_cart_until_chosen | System |
| REQ-05 | test_update_cart_quantity_recalculates_totals, test_remove_cart_line_empties_cart | System |
| REQ-06 | test_out_of_stock_blocks_checkout | System (needs seed) |
| REQ-07 | test_cart_rejects_unknown_coupon_and_applies_no_discount | HTTP integration |
| REQ-07 | test_unknown_coupon_is_rejected, test_expired_coupon_is_rejected | System (expired needs seed) |
| REQ-07, REQ-08 | test_valid_coupon_is_applied_and_reduces_total | System (needs seed) |
| REQ-09 | test_register_new_customer, test_register_rejects_empty_first_name | System |
| REQ-10 | test_login_lockout_after_five_failed_attempts | System |
| REQ-11 | test_checkout_with_empty_cart_redirects_to_cart | System |
| REQ-11, REQ-12 | test_guest_checkout_places_order_and_empties_cart | System |
| REQ-12 | test_new_order_has_pending_status_in_admin | System |
| REQ-13 | test_order_moves_through_normal_flow_to_complete, test_pending_order_can_be_canceled, test_history_comment_is_stored_with_status_change | System |
| REQ-14 | test_review_at_lower_boundaries_is_accepted, test_review_text_below_minimum_is_rejected | System |
| - | Search, checkout and order status scenarios | Acceptance (3 scenarios) |
| - | Storefront loads, admin login | Smoke |

## Prerequisites handled by the seed and Docker set-up

- Admin order status changes in OpenCart 4 go through the store API, so the API user and its allowed IP must be configured in the seed.
- Guest checkout, Flat Rate shipping and Cash on Delivery must be enabled.
- Seeded products, coupons and the reset command are owned by the environment owner.

## Layout

    tests/
      conftest.py
      test_framework_smoke.py
      support/    config, http_client, money
      pages/      base, search, product, cart, checkout, admin, account
      http_integration/
      system/
      acceptance/ features + step definitions
    performance/  JMeter plan generator, runner, results
    docs/reflections/abdelrahman.md
