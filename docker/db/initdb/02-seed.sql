-- =====================================================================
-- CSC411 test data, loaded after 01-opencart-base.sql (fresh install).
-- Owner: Moustafa. Edit this file (not the base dump) to change test data,
-- then reset the database (scripts/reset-db.ps1 or scripts/reset-db.sh).
--
-- All IDs start at 1000 so they never clash with OpenCart's sample data.
-- Dates are relative to the day the data is loaded (CURDATE()), so coupon
-- date rules give the same result whenever the reset runs. Server time is UTC.
--
-- Passwords (test environment only):
--   admin (back office)        admin / admin123          (from the base dump)
--   every seeded customer      Test@1234
-- =====================================================================

SET NAMES utf8mb4;
SET @today = CURDATE();

-- ---------------------------------------------------------------------
-- Products (REQ-03 minimum, REQ-04 required option, REQ-05 tax,
-- REQ-06 stock, REQ-07g coupon restrictions)
-- No tax (tax_class_id 0) unless stated, so expected totals are simple.
-- ---------------------------------------------------------------------
INSERT INTO `oc_product`
  (`product_id`, `master_id`, `model`, `location`, `variant`, `override`, `quantity`, `stock_status_id`, `image`,
   `manufacturer_id`, `shipping`, `price`, `points`, `tax_class_id`, `date_available`, `weight`, `weight_class_id`,
   `length`, `width`, `height`, `length_class_id`, `subtract`, `minimum`, `rating`, `sort_order`, `status`,
   `date_added`, `date_modified`)
VALUES
  -- 1000: only 5 in stock (REQ-06: adding 6 flags the line out of stock)
  (1000, 0, 'CSC411-STOCK5', '', '', '', 5,    5, '', 0, 1,  50.0000, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW()),
  -- 1001: minimum quantity 3 (REQ-03)
  (1001, 0, 'CSC411-MIN3',   '', '', '', 100,  7, '', 0, 1,  10.0000, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 3, 0, 0, 1, NOW(), NOW()),
  -- 1002: required "Select" option (REQ-04); in Monitors, a subcategory of Components (REQ-07g)
  (1002, 0, 'CSC411-OPTION', '', '', '', 100,  7, '', 0, 1,  25.0000, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW()),
  -- 1003: plain product, taxable ("Taxable Goods", class 9) (REQ-05), target of the product-restricted coupon
  (1003, 0, 'CSC411-PLAIN',  '', '', '', 1000, 7, '', 0, 1, 100.0000, 0, 9, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW()),
  -- 1004: out of stock (quantity 0)
  (1004, 0, 'CSC411-EMPTY',  '', '', '', 0,    5, '', 0, 1,  20.0000, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW()),
  -- 1005: disabled product, must never appear in search (REQ-01)
  (1005, 0, 'CSC411-OFF',    '', '', '', 100,  7, '', 0, 1,  30.0000, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, NOW(), NOW()),
  -- 1006 and 1007: untaxed prices that make the coupon minimum-total boundaries reachable
  -- (TESTMIN100, TC-F4-BVA-01..03): 1006 = 99.99, 1003 = 100.00, 1003 + 1007 = 100.01
  (1006, 0, 'CSC411-9999',   '', '', '', 100,  7, '', 0, 1,  99.9900, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW()),
  (1007, 0, 'CSC411-CENT',   '', '', '', 100,  7, '', 0, 1,   0.0100, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW()),
  -- 1008: required TEXT option with a validation pattern (TC-F2-EP-06, ep-bva.md EP3-V2/I4)
  (1008, 0, 'CSC411-TEXTOPT', '', '', '', 100, 7, '', 0, 1,  15.0000, 0, 0, @today - INTERVAL 1 DAY, 1, 1, 0, 0, 0, 1, 1, 1, 0, 0, 1, NOW(), NOW());

INSERT INTO `oc_product_description`
  (`product_id`, `language_id`, `name`, `description`, `tag`, `meta_title`, `meta_description`, `meta_keyword`)
VALUES
  (1000, 1, 'CSC411 Limited Stock Widget', '&lt;p&gt;Only five in stock.&lt;/p&gt;',            'csc411,widget,limited', 'CSC411 Limited Stock Widget', '', ''),
  (1001, 1, 'CSC411 Minimum Three Pack',   '&lt;p&gt;Must be bought three at a time.&lt;/p&gt;', 'csc411,pack',           'CSC411 Minimum Three Pack',   '', ''),
  (1002, 1, 'CSC411 Colour Option Shirt',  '&lt;p&gt;Pick a colour before adding.&lt;/p&gt;',   'csc411,shirt',          'CSC411 Colour Option Shirt',  '', ''),
  (1003, 1, 'CSC411 Plain Taxable Item',   '&lt;p&gt;A plain taxable product.&lt;/p&gt;',        'csc411,plain',          'CSC411 Plain Taxable Item',   '', ''),
  (1004, 1, 'CSC411 Sold Out Gadget',      '&lt;p&gt;Nothing left in stock.&lt;/p&gt;',          'csc411,gadget',         'CSC411 Sold Out Gadget',      '', ''),
  (1005, 1, 'CSC411 Disabled Product',     '&lt;p&gt;Disabled; hidden from the shop.&lt;/p&gt;', 'csc411,disabled',       'CSC411 Disabled Product',     '', ''),
  (1006, 1, 'CSC411 Ninety-Nine Item',     '&lt;p&gt;Costs 99.99 (coupon minimum boundary).&lt;/p&gt;', 'csc411,boundary', 'CSC411 Ninety-Nine Item', '', ''),
  (1007, 1, 'CSC411 One Cent Item',        '&lt;p&gt;Costs 0.01 (coupon minimum boundary).&lt;/p&gt;',  'csc411,boundary', 'CSC411 One Cent Item',    '', ''),
  (1008, 1, 'CSC411 Engraved Mug',         '&lt;p&gt;Engraving code required: three capital letters, a dash, four digits (ABC-1234).&lt;/p&gt;', 'csc411,mug', 'CSC411 Engraved Mug', '', '');

INSERT INTO `oc_product_to_store` (`product_id`, `store_id`)
VALUES (1000, 0), (1001, 0), (1002, 0), (1003, 0), (1004, 0), (1005, 0), (1006, 0), (1007, 0), (1008, 0);

-- Category 20 = Desktops, 25 = Components, 28 = Monitors (child of Components)
INSERT INTO `oc_product_to_category` (`product_id`, `category_id`)
VALUES (1000, 20), (1001, 20), (1002, 28), (1003, 20), (1004, 20), (1005, 20), (1006, 20), (1007, 20), (1008, 20);

-- Product 1002: required option 5 ("Select") with values Red (39) and Blue (40)
INSERT INTO `oc_product_option` (`product_option_id`, `product_id`, `option_id`, `value`, `required`)
VALUES (1000, 1002, 5, '', 1);

INSERT INTO `oc_product_option_value`
  (`product_option_value_id`, `product_option_id`, `product_id`, `option_id`, `option_value_id`, `quantity`,
   `subtract`, `price`, `price_prefix`, `points`, `points_prefix`, `weight`, `weight_prefix`)
VALUES
  (1000, 1000, 1002, 5, 39, 100, 0, 0.0000, '+', 0, '+', 0.00000000, '+'),
  (1001, 1000, 1002, 5, 40, 100, 0, 0.0000, '+', 0, '+', 0.00000000, '+');

-- Product 1008: new text option 1000 ("Engraving code") that must match /^[A-Z]{3}-[0-9]{4}$/ (TC-F2-EP-06).
-- Own option id, so the sample "Text" option (4) is left untouched.
INSERT INTO `oc_option` (`option_id`, `type`, `validation`, `sort_order`)
VALUES (1000, 'text', '/^[A-Z]{3}-[0-9]{4}$/', 20);
INSERT INTO `oc_option_description` (`option_id`, `language_id`, `name`)
VALUES (1000, 1, 'Engraving code');
INSERT INTO `oc_product_option` (`product_option_id`, `product_id`, `option_id`, `value`, `required`)
VALUES (1001, 1008, 1000, '', 1);

-- ---------------------------------------------------------------------
-- Customers (REQ-07e/f coupons, REQ-09 duplicate e-mail, REQ-10 lockout)
-- Password for all: Test@1234
-- ---------------------------------------------------------------------
SET @pw = '$2y$10$fSxpttMt2P2JKuYEnSe9v.D8qT3tFHAi9LJvR2yMXdFXhY/ALxsC6';

INSERT INTO `oc_customer`
  (`customer_id`, `customer_group_id`, `store_id`, `language_id`, `firstname`, `lastname`, `email`, `telephone`,
   `password`, `custom_field`, `newsletter`, `ip`, `status`, `safe`, `commenter`, `token`, `code`, `date_added`)
VALUES
  -- main shopper for checkout and coupon tests; has used TESTONCEPERCUST once
  (1000, 1, 0, 1, 'Test',     'Customer', 'test.customer@example.com',     '01000000000', @pw, '', 0, '', 1, 0, 0, '', '', NOW()),
  -- second shopper (coupon per-customer limits are per person)
  (1001, 1, 0, 1, 'Second',   'Customer', 'second.customer@example.com',   '01000000001', @pw, '', 0, '', 1, 0, 0, '', '', NOW()),
  -- only for the login lockout tests (REQ-10), so lockouts never block other tests
  (1002, 1, 0, 1, 'Lockout',  'Customer', 'lockout.customer@example.com',  '01000000002', @pw, '', 0, '', 1, 0, 0, '', '', NOW()),
  -- disabled account
  (1003, 1, 0, 1, 'Disabled', 'Customer', 'disabled.customer@example.com', '01000000003', @pw, '', 0, '', 0, 0, 0, '', '', NOW());

-- Default address for the two shoppers (Egypt / Cairo), so checkout tests can skip address entry
INSERT INTO `oc_address`
  (`address_id`, `customer_id`, `firstname`, `lastname`, `company`, `address_1`, `address_2`, `city`, `postcode`,
   `country_id`, `zone_id`, `custom_field`, `default`)
VALUES
  (1000, 1000, 'Test',   'Customer', '', '1 Test Street', '', 'Cairo', '11511', 63, 1011, '', 1),
  (1001, 1001, 'Second', 'Customer', '', '2 Test Street', '', 'Cairo', '11511', 63, 1011, '', 1);

-- ---------------------------------------------------------------------
-- Coupons (REQ-07 decision table, REQ-08 discount types)
-- Valid window for "good" coupons: 30 days ago .. 30 days ahead.
-- uses_total / uses_customer 0 = unlimited.
-- ---------------------------------------------------------------------
INSERT INTO `oc_coupon`
  (`coupon_id`, `name`, `code`, `type`, `discount`, `logged`, `shipping`, `total`, `date_start`, `date_end`,
   `uses_total`, `uses_customer`, `status`, `date_added`)
VALUES
  -- all conditions true
  (1000, 'CSC411 10% off',            'TEST10P',         'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  (1001, 'CSC411 20.00 off',          'TESTFIXED20',     'F', 20.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  (1002, 'CSC411 free shipping',      'TESTFREESHIP',    'P',  0.0000, 0, 1,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  -- (c) minimum total 100.00 (BVA rows TC-F4-BVA-01..03: subtotal 99.99 = product 1006, 100.00 = 1003, 100.01 = 1003 + 1007)
  (1003, 'CSC411 min total 100',      'TESTMIN100',      'P', 10.0000, 0, 0, 100.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  -- (a) disabled
  (1004, 'CSC411 disabled',           'TESTDISABLED',    'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 0, NOW()),
  -- (b) date window
  (1005, 'CSC411 expired yesterday',  'TESTEXPIRED',     'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today - INTERVAL 1 DAY,  0, 0, 1, NOW()),
  (1006, 'CSC411 starts tomorrow',    'TESTFUTURE',      'P', 10.0000, 0, 0,   0.0000, @today + INTERVAL 1 DAY,  @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  (1007, 'CSC411 ends today',         'TESTENDSTODAY',   'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today,                  0, 0, 1, NOW()),
  (1008, 'CSC411 starts today',       'TESTSTARTSTODAY', 'P', 10.0000, 0, 0,   0.0000, @today,                  @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  (1009, 'CSC411 no date limits',     'TESTNODATES',     'P', 10.0000, 0, 0,   0.0000, '0000-00-00',            '0000-00-00',             0, 0, 1, NOW()),
  -- (d) uses per coupon: limit 1, already used once (history below)
  (1010, 'CSC411 used up',            'TESTUSEDUP',      'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 1, 0, 1, NOW()),
  -- (e) uses per customer: limit 1, customer 1000 used it once (history below); customer 1001 has not
  (1011, 'CSC411 once per customer',  'TESTONCEPERCUST', 'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 1, 1, NOW()),
  -- (f) login required
  (1012, 'CSC411 login required',     'TESTLOGIN',       'P', 10.0000, 1, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  -- (g) restricted to product 1003
  (1013, 'CSC411 product restricted', 'TESTPRODUCT',     'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW()),
  -- (g) restricted to category Components (25); product 1002 is in its subcategory Monitors (28)
  (1014, 'CSC411 category restricted','TESTCATEGORY',    'P', 10.0000, 0, 0,   0.0000, @today - INTERVAL 30 DAY, @today + INTERVAL 30 DAY, 0, 0, 1, NOW());

INSERT INTO `oc_coupon_product` (`coupon_product_id`, `coupon_id`, `product_id`)
VALUES (1000, 1013, 1003);

INSERT INTO `oc_coupon_category` (`coupon_id`, `category_id`)
VALUES (1014, 25);

-- Earlier uses (order_id 0 = no real order behind them)
INSERT INTO `oc_coupon_history` (`coupon_history_id`, `coupon_id`, `order_id`, `customer_id`, `amount`, `date_added`)
VALUES
  (1000, 1010, 0, 1001, -1.0000, NOW()),
  (1001, 1011, 0, 1000, -1.0000, NOW());
