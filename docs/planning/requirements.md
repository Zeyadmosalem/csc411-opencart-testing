# Numbered Requirements – OpenCart 4.1.0.4

**Owner:** Zeyad Mohamed Salem · **Status:** v1.2 (decision notes of the test lead added 19 Dec 2026; the rules are unchanged from v1.1, checked against source code on 6 Dec 2026)

v1.0 was the version first submitted in the SUT document; the SUT document (`CSC411_SUT_Documentation_OpenCart.pdf`) now carries v1.1. v1.1 keeps the same IDs and makes each rule precise after reading the 4.1.0.4 source and the default settings in `install/opencart-en-gb.sql`. Changes are listed at the end and are also logged as review findings in `docs/static-analysis/requirements-review.md`.

Default settings assumed (fresh install, sample data): `config_product_search = and`, `config_stock_checkout = 0`, `config_stock_warning = 0`, `config_login_attempts = 5`, `config_password_length = 6`, telephone not required, `config_order_status_id = 1` (Pending), `config_processing_status = [Pending, Processing, Shipped, Complete, Reversed]`, `config_complete_status = [Shipped, Complete]`.

## Features

| ID | Feature | Module(s) |
| --- | --- | --- |
| F1 | Product search | Catalog |
| F2 | Add to cart | Catalog → Cart |
| F3 | Update / remove cart items | Cart |
| F4 | Apply coupon | Cart → Coupons |
| F5 | Checkout and place order | Cart → Checkout & Order |
| F6 | Order status workflow | Admin Order Management |
| F7 | Customer registration and login | Customer Account |

## Functional requirements

| ID | Feature | Requirement | Source in code |
| --- | --- | --- | --- |
| REQ-01 | F1 | A search returns every enabled product whose **name** contains **all** words of the keyword (words separated by spaces, case-insensitive). A product is also returned if its **tag** contains all the words, or its **model** equals the keyword. When "Search in product descriptions" is ticked, a product whose **description** contains all the words is also returned. | `catalog/model/catalog/product.php` getProducts() |
| REQ-02 | F1 | A search can be limited to one category, optionally including its subcategories. When no product matches, the page shows the "no products" message. An empty keyword performs no search. | `catalog/controller/product/search.php` |
| REQ-03 | F2 | A product can be added with any quantity ≥ 1. If the cart quantity is below the product's **minimum quantity**, the cart shows a minimum-quantity warning for that line and checkout is blocked until the quantity reaches the minimum. | `system/library/cart/cart.php` (minimum_status), `hasMinimum()` guards in `catalog/controller/checkout/*` |
| REQ-04 | F2 | A product with a **required option** is not added until the option is chosen; a field-level error names the missing option. A text option with a validation pattern must match it. | `catalog/controller/checkout/cart.php` add() |
| REQ-05 | F3 | Changing a cart line's quantity recalculates line total, subtotal, taxes and order total. Removing a line (or setting its quantity to 0) removes it from the cart and all totals; an empty cart redirects to the empty-cart page. | `checkout/cart.php` edit()/remove(), `cart.php` getProducts() |
| REQ-06 | F3, F5 | If a cart quantity exceeds the product's stock, the line is flagged as out of stock and, while "Stock Checkout" is off (default), every checkout step is blocked. | `checkout/cart.php` line 72, checkout guards |
| REQ-07 | F4 | A coupon is accepted only if **all** hold: (a) the code exists and its status is enabled; (b) today is on or after the start date and **on or before the end date** (an empty date means no limit); (c) cart subtotal ≥ the coupon's minimum total; (d) total uses < "Uses Per Coupon" (0 = unlimited); (e) the customer's uses < "Uses Per Customer" (0 = unlimited); (f) the customer is logged in when "Customer Login" is required; (g) if the coupon is restricted to products or categories (including subcategories), the cart holds at least one such product. Otherwise the coupon is rejected with an error. | `catalog/model/marketing/coupon.php` getCoupon() |
| REQ-08 | F4 | A percentage coupon reduces the eligible products by the percentage; a fixed coupon reduces the total by the amount (spread over eligible products, never below zero); a free-shipping coupon removes the shipping charge. | `extension/opencart/catalog/model/total/coupon.php` |
| REQ-09 | F7 | Registration requires: first name 1–32 characters and last name 1–32 characters (leading/trailing spaces are not counted); a valid e-mail of at most 96 characters that is not already registered; telephone 3–32 characters **only when** the store requires telephone (off by default); a password of 6–40 characters (minimum is the configured `config_password_length`) that meets any enabled character rules (upper case, lower case, number, symbol); agreement to the privacy policy. Each broken rule shows a field-level error and no account is created. | `catalog/controller/account/register.php`, `system/helper/validation.php` |
| REQ-10 | F7 | After 5 failed logins (configured `config_login_attempts`) for an e-mail address, further logins for that address are refused for **1 hour** after the last failed attempt, even with the right password. A successful login before the limit clears the counter. | `catalog/controller/account/login.php` line 134 |
| REQ-11 | F5 | Checkout proceeds only when the cart is not empty, stock (REQ-06) and minimum quantity (REQ-03) are satisfied, a payment address is given (when required), a shipping address and method are chosen when the cart needs shipping, a payment method is chosen and the terms are accepted. | `catalog/controller/checkout/confirm.php` and siblings |
| REQ-12 | F5 | Confirming an order creates it with status **Pending**, shows the success page and empties the cart. Because Pending is a processing status by default, stock of products with "Subtract Stock = Yes" is reduced at that moment, and coupon use is recorded. | `catalog/model/checkout/order.php` addHistory() |
| REQ-13 | F6 | The administrator can change an order's status. Normal flow: Pending → Processing → Shipped → Complete; an order can be Canceled from Pending, Processing or Shipped. Every change is stored in the order history (date, status, comment, notify flag) and shown to the customer. Moving an order **out of** the processing/complete group (e.g. to Canceled) restocks its products and removes its coupon history. | `catalog/model/checkout/order.php` addHistory() |
| REQ-14 | Catalog | A product review requires an author name of 3–25 characters, text of 25–1000 characters (leading/trailing spaces not counted) and a rating from 1 to 5; otherwise it is rejected with a field-level error. | `catalog/controller/product/review.php` |

## Business rules required by the project specification

| Spec rule | Requirements | Technique | Owner |
| --- | --- | --- | --- |
| Bounded inputs | REQ-09, REQ-14 (also REQ-03, REQ-07c) | EP + BVA | Zeyad |
| Rule with multiple conditions | REQ-07 | Decision table | Osama |
| Workflow with states | REQ-12, REQ-13 | State transition | Osama |

## Changes from v1.0

| ID | Change | Reason |
| --- | --- | --- |
| REQ-01 | Added AND-mode word matching, tag and model matches | Code matches all words (default `and`) and also searches tags and model |
| REQ-02 | Added "empty keyword performs no search" | Behaviour for empty input was undefined |
| REQ-03 | Product **is** added below minimum; checkout is blocked instead | v1.0 said the add is refused; the code adds it and blocks checkout |
| REQ-05 | Quantity 0 removes the line | Undefined in v1.0 |
| REQ-07 | End date stated as inclusive; 0 = unlimited for usage limits; subcategories included | Precision; see review finding RR-05 about the end date |
| REQ-09 | Exact password range 6–40, e-mail ≤ 96, trimming, telephone off by default | Values were "configured" or missing in v1.0 |
| REQ-10 | Lockout period = 1 hour after last failure | v1.0 said "a set period" (untestable) |
| REQ-12 | Stock is reduced at Pending; cart emptied; coupon use recorded | Precision |
| REQ-13 | Allowed transitions defined by the team; restock on cancel | Code allows any transition; see RR-08 |

v1.2 (19 Dec 2026) adds clarifying notes only; no rule of v1.1 is changed. Decided by the test lead on 19 Dec 2026:

| ID | Clarification | Reason |
| --- | --- | --- |
| REQ-07(e) | A guest has no customer account and so no uses: the per-customer limit does not apply to a guest (decision D2). Case TC-F4-DT-20 | The wording "the customer's uses" did not say what a guest is |
| REQ-13 | **Stock on re-opening:** when an order moves from Canceled back into the processing group, the stock of its products is subtracted again (decision D3), otherwise the stock would be wrong. **Complete to Canceled stays invalid** (decision D4): Canceled is reachable only from Pending, Processing or Shipped. That OpenCart accepts every change is DEF-002, an **accepted risk** (decision D1: standard OpenCart design, admin-only action, no customer-facing exploit; revisit if status changes are ever exposed to non-admins) | Questions left open in `defects/defect-register.md` v1.0 section 4 |
