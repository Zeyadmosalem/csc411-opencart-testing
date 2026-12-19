# ATDD acceptance cases for the TDD feature "a coupon is valid on every day of its date window".
# Written before any code (spec part E). Requirement REQ-07(b); team decision of 6 Dec: the end
# date is inclusive (review finding RR-05, defect DEF-001).
# Data: seed coupons in docker/db/initdb/02-seed.sql, product 1003 "CSC411 Plain Taxable Item" (100.00).
# How they are run: scripts/confirm-def-001.sh applies each coupon over HTTP (cart/coupon) on the
# patched build; results in test-results/confirmation/DEF-001-confirmation.txt (all four pass).
# On the released 4.1.0.4, TC-F4-ATDD-01 fails: that is DEF-001. They have no pytest-bdd step
# definitions (tests/acceptance/test_acceptance.py binds only the other three features); the CI
# stack runs the unpatched shop, where ATDD-01 would fail. The released-build failure is covered
# in CI by TC-F4-BVA-06 (strict xfail) and TC-F4-CT-15 (known-defect stage).

Feature: Coupon date window
  As a shopper
  I want a coupon to work on every day from its start date to its end date
  So that I get the discount the shop advertised, including on the last day

  Background:
    Given the test database has been reset
    And my cart holds 1 x "CSC411 Plain Taxable Item" with a subtotal of 100.00

  # TC-F4-ATDD-01
  Scenario: A coupon can be used on its last day
    Given the coupon "TESTENDSTODAY" gives 10 % off and its end date is today
    When I apply the coupon "TESTENDSTODAY"
    Then the coupon is accepted
    And the totals show a coupon discount of -10.00

  # TC-F4-ATDD-02
  Scenario: A coupon can be used on its first day
    Given the coupon "TESTSTARTSTODAY" gives 10 % off and its start date is today
    When I apply the coupon "TESTSTARTSTODAY"
    Then the coupon is accepted
    And the totals show a coupon discount of -10.00

  # TC-F4-ATDD-03
  Scenario: A coupon cannot be used the day after its end date
    Given the coupon "TESTEXPIRED" ended yesterday
    When I apply the coupon "TESTEXPIRED"
    Then I see the warning "Coupon is either invalid, expired or reached its usage limit!"
    And no coupon discount is shown

  # TC-F4-ATDD-04
  Scenario: A coupon without dates can be used on any day
    Given the coupon "TESTNODATES" has no start date and no end date
    When I apply the coupon "TESTNODATES"
    Then the coupon is accepted
    And the totals show a coupon discount of -10.00
