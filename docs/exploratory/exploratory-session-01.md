# Exploratory testing - session 01

| | |
| --- | --- |
| Tester | Osama Rafat Saad. The checks were first run through the browser with the help of Claude (an AI assistant); Osama then repeated EX-01 to EX-06 and EX-08 by hand on the storefront and wrote down what he saw. EX-07 (hand-made HTTP requests) was run only by Claude. The column "Run by" says who ran each one. |
| Date / time | 18 Dec 2026, about 14:15 - 14:30 (Cairo) |
| Environment | Docker test environment, OpenCart 4.1.0.4, freshly reset database, guest and a new customer account |
| Charter | Explore the customer account (register, validation), the product search and the cart quantity field, looking for anything that behaves in a surprising way. Areas without a formal test design: REQ-01, REQ-02, REQ-03. |
| Time box | 20 minutes |

## What was tried and what happened

| # | Area | Action | Result | Verdict | Run by |
| --- | --- | --- | --- | --- | --- |
| EX-01 | Register | Empty form; then no Privacy Policy consent | One message per field (names 1-32, valid e-mail, password 6-40); "You must agree to the Privacy Policy" | As expected | Osama |
| EX-02 | Register | Password with 5 and with 6 characters | 5 rejected, 6 accepted, account created | As expected (boundary 6) | Osama |
| EX-03 | Register | Second account with the same e-mail written in capitals | "E-Mail Address is already registered!" | As expected | Osama |
| EX-04 | Search | `'` and a word that does not exist | "There is no product that matches", no error page | As expected | Osama |
| EX-05 | Search | `%` | Returns every product: the `%` works as a wildcard | Observation, Minor, not registered as a defect | Osama |
| EX-06 | Cart | Quantity `-1` typed in the cart page, and `-1` added from the product page | The product is removed / nothing is added, no message; the cart ends empty | Observation (same as quantity 0) | Osama |
| EX-07 | Cart | Add request (HTTP) with quantity 0, abc, 2.5 and -1 on a line that already exists | 0 and abc add nothing but still answer "Success"; 2.5 becomes 2; -1 **lowered** the existing quantity by one | Open question, not registered (see below) | Claude (HTTP requests) |
| EX-08 | Cart | Quantity 999999 | Accepted with "Success"; the cart marks the line with `***`; Checkout sends the shopper back to the cart | Acceptable: stock is enforced at checkout | Osama |

## Result

No new defect was registered. EX-05 and EX-07 are the two things worth discussing:

- EX-05: searching for `%` lists the whole catalogue. Harmless, but it is a change of meaning of the typed character.
- EX-07: the add-to-cart request treats a non-positive quantity as valid and answers "Success". Through the normal screens a negative quantity only removes the line (EX-06), so the shopper does not see a wrong total. The lowering of an existing line by `-1` can only be reached with a hand-made request. The requirement (REQ-03) does not say what quantity must be accepted, so this stays a question for the test lead, not a defect.

Not covered in this session: login with a wrong password, password change, address book, wish list.
