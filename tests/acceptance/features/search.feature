Feature: Product search
  As a shopper
  I want to search the catalogue by keyword
  So that I can quickly find the product I want to buy

  Scenario: Shopper finds a product by its name
    Given the shopper is on the store front page
    When the shopper searches for "iphone"
    Then the results include the product "iPhone"
