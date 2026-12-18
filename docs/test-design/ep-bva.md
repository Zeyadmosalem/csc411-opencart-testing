# Equivalence Partitioning and Boundary Value Analysis

**Designer:** Zeyad Mohamed Salem · **Version:** 1.0 (6 Dec 2026) · **Basis:** Requirements v1.1 (black-box: expected results come from the requirements, not from the code)

Test data comes from the OpenCart 4.1.0.4 sample catalogue (e.g. *iPhone*, model `product 11`; *MacBook*, *MacBook Air*, *MacBook Pro*; *Samsung SyncMaster 941BW*, whose description contains "screen" but whose name does not; *Apple Cinema 30"*, minimum quantity 2). Confirm each item in the seeded environment before execution.

Test case ID format: `TC-<feature>-<EP|BVA>-<nn>`. Every row below becomes one parameterized automated case.

---

## 1. EP – Search keyword (REQ-01, REQ-02)

### Partitions

| Partition | Class | Description | Representative value |
| --- | --- | --- | --- |
| EP1-V1 | Valid | One word contained in a product name | `iphone` |
| EP1-V2 | Valid | Several words, all contained in the same product name | `macbook air` |
| EP1-V3 | Valid | Word contained only in a description, "search in descriptions" ticked | `screen` + ☑ |
| EP1-V4 | Valid | Keyword equal to a product's model code | `product 11` |
| EP1-V5 | Valid | Different letter case from the stored name | `IPHONE` |
| EP1-I1 | Invalid (no match) | Words that match no product | `zzqx` |
| EP1-I2 | Invalid (no match) | Several words, not all in the same name (AND mode) | `macbook banana` |
| EP1-I3 | Invalid (no match) | Word only in a description, box **not** ticked | `screen` + ☐ |
| EP1-I4 | Invalid (empty) | Empty or whitespace-only keyword | `""`, `"   "` |
| EP1-I5 | Invalid (special) | Characters with SQL/HTML meaning | `' OR 1=1 --`, `<script>` |

### Test cases

| ID | Partition | Input | Expected result | Justification |
| --- | --- | --- | --- | --- |
| TC-F1-EP-01 | EP1-V1 | `iphone` | *iPhone* is listed | Single-word name match |
| TC-F1-EP-02 | EP1-V2 | `macbook air` | *MacBook Air* listed; *MacBook* and *MacBook Pro* not listed | All words must match (AND) |
| TC-F1-EP-03 | EP1-V3 | `screen`, descriptions ☑ | *Samsung SyncMaster 941BW* listed | Description search on |
| TC-F1-EP-04 | EP1-V4 | `product 11` | *iPhone* listed | Exact model match |
| TC-F1-EP-05 | EP1-V5 | `IPHONE` | *iPhone* listed | Search is case-insensitive |
| TC-F1-EP-06 | EP1-I1 | `zzqx` | "There is no product that matches the search criteria." | No match |
| TC-F1-EP-07 | EP1-I2 | `macbook banana` | No products message | AND mode: one word unmatched |
| TC-F1-EP-08 | EP1-I3 | `screen`, descriptions ☐ | *Samsung SyncMaster 941BW* **not** listed | Description search off |
| TC-F1-EP-09 | EP1-I4 | `"   "` | No search performed, no product list, no error | Empty keyword (REQ-02) |
| TC-F1-EP-10 | EP1-I5 | `' OR 1=1 --` | No products message, no database error, input shown escaped | Input treated as text |

---

## 2. EP – Registration e-mail (REQ-09)

| Partition | Class | Description | Representative value |
| --- | --- | --- | --- |
| EP2-V1 | Valid | Well-formed, not yet registered, ≤ 96 chars | `new.user01@example.com` |
| EP2-I1 | Invalid | Well-formed but already registered | e-mail of a seeded customer |
| EP2-I2 | Invalid | Missing `@` | `new.user.example.com` |
| EP2-I3 | Invalid | Missing domain part | `newuser@` |
| EP2-I4 | Invalid | Empty | `""` |
| EP2-I5 | Invalid | Longer than 96 characters | 97-character address |

| ID | Partition | Input | Expected result |
| --- | --- | --- | --- |
| TC-F7-EP-01 | EP2-V1 | `new.user01@example.com` (all other fields valid) | Account created; "Your Account Has Been Created" page |
| TC-F7-EP-02 | EP2-I1 | seeded e-mail | Warning "E-Mail Address is already registered"; no account |
| TC-F7-EP-03 | EP2-I2 | `new.user.example.com` | E-mail field error; no account |
| TC-F7-EP-04 | EP2-I3 | `newuser@` | E-mail field error; no account |
| TC-F7-EP-05 | EP2-I4 | empty | E-mail field error; no account |
| TC-F7-EP-06 | EP2-I5 | 97 characters | E-mail field error; no account |

---

## 3. BVA – Registration first name length (REQ-09: 1–32 characters, spaces at the ends not counted)

| ID | Length | Input | Expected result |
| --- | --- | --- | --- |
| TC-F7-BVA-01 | 0 (min − 1) | `""` | First-name error; no account |
| TC-F7-BVA-02 | 1 (min) | `A` | Account created |
| TC-F7-BVA-03 | 2 (min + 1) | `Al` | Account created |
| TC-F7-BVA-04 | 31 (max − 1) | 31 × `a` | Account created |
| TC-F7-BVA-05 | 32 (max) | 32 × `a` | Account created |
| TC-F7-BVA-06 | 33 (max + 1) | 33 × `a` | First-name error; no account |
| TC-F7-BVA-07 | 0 after trimming | `"   "` | First-name error; no account |
| TC-F7-BVA-08 | 32 multibyte | 32 × `ز` | Account created (characters, not bytes, are counted) |

The same six boundaries are run for **last name** (TC-F7-BVA-09 … 14) by parameterization.

## 4. BVA – Review text length (REQ-14: 25–1000 characters)

Author `Tester` and rating 5 stay valid; only the text changes.

| ID | Length | Expected result |
| --- | --- | --- |
| TC-CAT-BVA-01 | 24 (min − 1) | Text error; review not saved |
| TC-CAT-BVA-02 | 25 (min) | "Thank you for your review" message |
| TC-CAT-BVA-03 | 26 (min + 1) | Accepted |
| TC-CAT-BVA-04 | 999 (max − 1) | Accepted |
| TC-CAT-BVA-05 | 1000 (max) | Accepted |
| TC-CAT-BVA-06 | 1001 (max + 1) | Text error; review not saved |

Extra bounded inputs in REQ-14, same technique: author 2/3/4/24/25/26 characters (TC-CAT-BVA-07 … 12); rating 0/1/5/6 sent directly in the HTTP request, since the form only offers 1–5 (TC-CAT-BVA-13 … 16).

## 5. Additional BVA (planned if time allows)

| ID range | Input | Boundaries | Requirement | Note |
| --- | --- | --- | --- | --- |
| TC-F7-BVA-15 … 20 | Password length | 5, 6, 7, 39, 40, 41 | REQ-09 | Default minimum 6 |
| TC-F7-BVA-21 … 22 | E-mail length | 96, 97 | REQ-09 | Overlaps EP2-I5 |
| TC-F3-BVA-01 … 06 | Cart quantity of *Apple Cinema 30"* (minimum 2) | −1, 0, 1, 2, 3, stock+1 | REQ-03, REQ-05, REQ-06 | Covers RR-04 and SA-09 |
| TC-F4-BVA-01 … 03 | Cart subtotal vs coupon minimum total (e.g. 100.00) | 99.99, 100.00, 100.01 | REQ-07c | Shared with Osama's decision table |
| TC-F4-BVA-04 … 07 | Today vs coupon dates | day before start, start day, end day, day after end | REQ-07b | Covers RR-05 / SA-07 |

## Coverage summary

| Technique | Inputs | Partitions / boundaries | Test cases |
| --- | --- | --- | --- |
| EP | 2 (search keyword, e-mail) | 10 + 6 partitions | 16 |
| BVA | 2 required (first name, review text) + 2 extra (last name, author) | 6 values each + special cases | 26 |
| BVA (planned) | password, e-mail length, quantity, coupon total, coupon dates | 21 values | 21 |
