# Reflection - Abdelrahman Ashraf Mohamed

## What I worked on

I was responsible for the browser and HTTP side of the test suite: the Playwright framework with fixtures and page objects (P3), the HTTP integration tests between Catalog, Cart and Coupons (P7), the end-to-end system tests (P8), three acceptance scenarios written in Given-When-Then form (P10) and the JMeter performance runs for search, product page, add to cart and cart page at 1, 10 and 30 users (P15).

## What I learned

Separating page objects from tests made the suite far easier to reason about. A test now reads like the requirement it checks, and a change in the storefront markup is fixed in one file. I also learned how requirement identifiers travel into tests through markers, which makes it simple to see which REQ is covered and which still depends on seed data. Writing the acceptance scenarios showed me the difference between checking a function and checking a customer need: the same checkout flow reads very differently as a scenario.

On the performance side I learned why repeated runs matter. A single run can hide variation, so reporting the average together with its spread across three runs gives a more honest picture than one number.

## What was hard

Everything that depends on the application's page structure was the hardest part, especially checkout and the administrator order history, because they involve several asynchronous steps and dialogs. Tests that need specific seeded data, such as minimum quantity, stock level and coupons, also depend on the environment owner, so coordination with teammates mattered as much as code.

## What I would do differently

I would start the framework earlier, because other team members' system and CI work depended on it, and I would agree on seed data and environment variables at the beginning of the project. I would also run the suite against the real environment from the first day instead of building much of it before I could see it work, so selector problems would surface sooner.
