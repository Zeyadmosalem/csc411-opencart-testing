Feature: Order status workflow
  As a store administrator
  I want to move orders through their statuses
  So that customers can track their orders

  Scenario: Administrator moves a new order to Complete
    Given the shopper has 1 of the product "iPhone" in the cart
    And the shopper completes a guest checkout
    When the administrator changes the newest order to "Processing"
    And the administrator changes it to "Complete"
    Then the order history shows both changes
