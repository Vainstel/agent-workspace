# Test Report — TASK-123-20260115-1 (Promo code on the yearly plan)

- **Ticket:** TASK-123
- **MR:** shop-web!42
- **Executed by:** QA agent, reviewed by the tester
- **Date:** 2026-01-15
- **Build verified:** commit `3f9c2ab` on `stage.shop.example` (`GET /api/version`, 10:05 UTC)

## Verdict: FAIL

The yearly plan takes a percentage code and the order amount is right, but a customer can use the same code twice while the first order is still unpaid (defect D-1, S2, introduced by this change). The confirmation email was not checked: the mail catcher of the stand is down.

## Summary

- **Passed:** 6
- **Passed with notes:** 1
- **Failed:** 1
- **Blocked:** 1
- **Skipped:** 0
- **Defects:**
  - D-1 · S2 · The same code is accepted twice while the first order is "pending" (TC-06)

## Feature under test

A customer can apply a percentage promo code to the yearly plan. Before the change such codes worked only on the monthly plan. Acceptance criteria AC-1 to AC-6 are quoted in [testplan.md](testplan.md).

## Test environment

- Shared test stand `stage.shop.example`, payment provider in sandbox mode.
- Build verified before the run: `GET /api/version` returned commit `3f9c2ab`, the head of the MR branch.
- Base branch build `a41d7e0` on the stand `stage-main` was used once for comparison (TC-06).

## Applying a code

### TC-01 · Valid code on the yearly plan reduces the total and the order

- **Priority:** P1
- **Covers:** AC-1
- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-01-1.txt), [order row](evidence/TC-01-2.txt)

1. `POST /api/cart` with plan `yearly` → 201, cart `c-9041`, total `100.00`
2. `POST /api/cart/c-9041/promo` with code `SAVE20` → 200, discount `20.00`, total `80.00`
3. `POST /api/orders` for the cart → 201, order 58112, amount `80.00`
4. Read the order row in table `orders` → `amount = 80.00`, `promo_code = SAVE20`, `plan = yearly`

### TC-02 · Checkout page shows the reduced total after "Apply"

- **Priority:** P1
- **Covers:** AC-1
- **Result:** PASS
- **Evidence:** [summary block after Apply](evidence/TC-02-1.png)

1. Enter `SAVE20` into "Promo code" and press "Apply" → the chip `SAVE20` appeared next to the plan name
2. Look at the summary block → "Total: $80.00", the old price is struck through
3. Reload the page → the code and the total `$80.00` stayed

### TC-03 · Removing the code restores the full price

- **Priority:** P2
- **Covers:** AC-5
- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-03-1.txt)

1. `DELETE /api/cart/c-9044/promo` → 200, discount `0.00`, total `100.00`
2. `GET /api/cart/c-9044` → no `promo_code` field, total `100.00`

## Rejected codes

### TC-04 · Expired code is rejected and the total stays

- **Priority:** P1
- **Covers:** AC-3
- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-04-1.txt)

1. `POST /api/cart/c-9045/promo` with code `OLD10` → 422, error code `promo_invalid`, message "This code is not valid"
2. `GET /api/cart/c-9045` → total `100.00`, no `promo_code` field

### TC-05 · Unknown code is rejected

- **Priority:** P2
- **Covers:** AC-3
- **Result:** PASS-with-notes
- **Notes:** the message is right, but it appears after about 3 seconds instead of 1 (3 of 3 tries). A known code answers in under 200 ms. Not a functional failure; worth a look at the lookup of unknown codes.
- **Evidence:** [network log and timing](evidence/TC-05-1.txt)

1. Enter `NOPE99` and press "Apply" → the message "This code is not valid" appeared under the field after 3.1 seconds
2. Look at the summary block → "Total: $100.00", no chip

### TC-06 · Second use of the same code by the same customer is rejected

- **Priority:** P2
- **Covers:** AC-4
- **Result:** FAIL
- **Evidence:** [HTTP exchange](evidence/TC-06-1.txt), [application log, both builds](evidence/TC-06-2.txt)

1. `POST /api/cart` with plan `yearly` → 201, cart `c-9050`, total `100.00`
2. `POST /api/cart/c-9050/promo` with code `SAVE20` → **200, discount `20.00`, total `80.00`** (expected 422 `promo_already_used`)
3. `GET /api/cart/c-9050` → total `80.00`, `promo_code = SAVE20` (expected `100.00`, no code)

#### Defect D-1 · The same code is accepted twice while the first order is "pending"

- **Severity:** S2
- **Priority:** P1
- **Steps:**
  1. Customer 7782 creates an order for the yearly plan with `SAVE20` and pays by bank transfer: order 58120 stays "pending".
  2. The same customer creates a new cart with the yearly plan.
  3. `POST /api/cart/c-9050/promo` with code `SAVE20`.
- **Expected:** 422, error code `promo_already_used`, message "You have already used this code", total stays `100.00`.
- **Actual:** 200, the discount is applied again, total `80.00`.
- **Scope:** 3 of 3 tries. Happens only while the first order is "pending"; after it becomes "paid" the second use is rejected correctly. Card payments are not affected: they become "paid" at once.
- **Introduced by this change:** yes — the base branch build `a41d7e0` rejects the same request; its usage query counts "paid" and "pending" orders, the new one counts only "paid" (see the log).

## Regression: monthly plan and totals

### TC-07 · Monthly plan with the same code still gets the discount

- **Priority:** P1
- **Covers:** AC-2, regression
- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-07-1.txt)

1. `POST /api/cart/c-9052/promo` with code `SAVE20` → 200, discount `2.00`, total `8.00`
2. `POST /api/orders` for the cart → 201, order 58121, amount `8.00`

### TC-08 · Yearly total is rounded to cents with a 15% code

- **Priority:** P3
- **Covers:** regression
- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-08-1.txt)

1. `POST /api/cart/c-9053/promo` with code `SAVE15` → 200, discount `15.00`, total `84.99`

## Notifications

### TC-09 · Confirmation email shows the reduced amount

- **Priority:** P2
- **Covers:** AC-6
- **Result:** BLOCKED
- **Reason:** the mail catcher of the stand answers 502, its container restarts in a loop. Three tries over 30 minutes.
- **Evidence:** [mail catcher response](evidence/TC-09-1.txt)

1. Open the mail catcher and find the email for order 58112 → 502 Bad Gateway, the list of emails cannot be read

## Not covered

- **AC-6, confirmation email (TC-09):** not checked. Risk: the email may still show the full price, because it is built by a separate template. Run TC-09 again when the mail catcher is back.
- **Fixed-amount codes on the yearly plan:** out of scope by the plan. Risk: low, the diff does not touch that branch of the calculator.
- **Real charge at the payment provider:** sandbox only. Risk: low, the amount sent to the provider is the order amount checked in TC-01.

## Run details

- **Executed:** 2026-01-15, 10:05–11:40 UTC, by the QA agent in the main session; API cases by request, UI cases in a browser.
- **Data created:** customers 7781, 7782; carts `c-9041` to `c-9053`; orders 58112, 58120, 58121; plan copy `yearly-qa`.
- **Cleanup:** plan copy `yearly-qa` deleted. Customers and orders left on the stand for the retest of D-1.
- **Bug report draft:** D-1, not sent to the tracker yet.
