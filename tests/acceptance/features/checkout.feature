Feature: Placing an order
  As a shopper
  I want to check out as a guest
  So that the store receives my order and starts processing it

  Scenario: Shopper places an order and the administrator sees it as pending
    Given the shopper has 1 of the product "iPhone" in the cart
    When the shopper completes a guest checkout
    Then the shopper sees the order confirmation
    And the store administrator sees the newest order with status "Pending"
