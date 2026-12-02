# Test Plan — TASK-123-20260115-1 (Promo code on the yearly plan)

- **Ticket:** TASK-123
- **MR:** shop-web!42
- **Author:** QA agent, reviewed by the tester
- **Date:** 2026-01-15
- **Build under test:** commit `3f9c2ab` on `stage.shop.example`

## Feature under test

A customer can apply a percentage promo code to the yearly plan. Before the change such codes worked only on the monthly plan.

- **AC-1:** A valid percentage code applied to the yearly plan reduces the total by the code's percentage, and the order is created with the reduced amount.
- **AC-2:** The monthly plan keeps working with promo codes as before.
- **AC-3:** An expired or unknown code is rejected with the message "This code is not valid", and the total does not change.
- **AC-4:** A code can be used once per customer. A second use is rejected with "You have already used this code".
- **AC-5:** Removing an applied code restores the full price.
- **AC-6:** The confirmation email shows the reduced amount.

## Test environment

- Shared test stand `stage.shop.example`, API under `/api`, payment provider in sandbox mode.
- Database read access through the stand's Docker container `shop-db`.
- Mail catcher of the stand for outgoing email.

## Common preconditions

- `GET /api/version` returns commit `3f9c2ab`.
- Plans: "Monthly, $10.00" and "Yearly, $100.00".
- Codes: `SAVE20` (20%, active), `SAVE15` (15%, active), `OLD10` (10%, expired).
- A fresh customer per case unless the case says otherwise.

## Applying a code

### TC-01 · Valid code on the yearly plan reduces the total and the order

- **Priority:** P1
- **Covers:** AC-1
- **Tags:** happy-path, api, db
- **Preconditions:** customer `qa+promo1@example.com` with no orders

1. `POST /api/cart` with plan `yearly` → 201, total `100.00`
2. `POST /api/cart/{id}/promo` with code `SAVE20` → 200, discount `20.00`, total `80.00`
3. `POST /api/orders` for the cart → 201, order amount `80.00`
4. Read the order row in table `orders` → `amount = 80.00`, `promo_code = SAVE20`, `plan = yearly`

### TC-02 · Checkout page shows the reduced total after "Apply"

- **Priority:** P1
- **Covers:** AC-1
- **Tags:** ui
- **Preconditions:** logged in as `qa+promo1@example.com`, checkout page open with the yearly plan

1. Enter `SAVE20` into "Promo code" and press "Apply" → the chip `SAVE20` appears next to the plan name
2. Look at the summary block → "Total: $80.00", the old price is struck through
3. Reload the page → the code and the total `$80.00` stay

### TC-03 · Removing the code restores the full price

- **Priority:** P2
- **Covers:** AC-5
- **Tags:** api
- **Preconditions:** a cart with the yearly plan and `SAVE20` applied

1. `DELETE /api/cart/{id}/promo` → 200, discount `0.00`, total `100.00`
2. `GET /api/cart/{id}` → no `promo_code` field, total `100.00`

## Rejected codes

### TC-04 · Expired code is rejected and the total stays

- **Priority:** P1
- **Covers:** AC-3
- **Tags:** negative, api
- **Preconditions:** a cart with the yearly plan, no code applied

1. `POST /api/cart/{id}/promo` with code `OLD10` → 422, error code `promo_invalid`, message "This code is not valid"
2. `GET /api/cart/{id}` → total `100.00`, no `promo_code` field

### TC-05 · Unknown code is rejected

- **Priority:** P2
- **Covers:** AC-3
- **Tags:** negative, ui
- **Preconditions:** checkout page open with the yearly plan

1. Enter `NOPE99` and press "Apply" → the message "This code is not valid" appears under the field within 1 second
2. Look at the summary block → "Total: $100.00", no chip

### TC-06 · Second use of the same code by the same customer is rejected

- **Priority:** P2
- **Covers:** AC-4
- **Tags:** negative, api, db
- **Preconditions:** customer `qa+promo2@example.com` has one order with `SAVE20`

1. `POST /api/cart` with plan `yearly` → 201, total `100.00`
2. `POST /api/cart/{id}/promo` with code `SAVE20` → 422, error code `promo_already_used`, message "You have already used this code"
3. `GET /api/cart/{id}` → total `100.00`, no `promo_code` field

## Regression: monthly plan and totals

### TC-07 · Monthly plan with the same code still gets the discount

- **Priority:** P1
- **Covers:** AC-2, regression
- **Tags:** api
- **Preconditions:** a fresh customer, a cart with the monthly plan

1. `POST /api/cart/{id}/promo` with code `SAVE20` → 200, discount `2.00`, total `8.00`
2. `POST /api/orders` for the cart → 201, order amount `8.00`

### TC-08 · Yearly total is rounded to cents with a 15% code

- **Priority:** P3
- **Covers:** regression
- **Tags:** boundary, api
- **Preconditions:** the yearly plan price set to `99.99` on a private copy of the plan

1. `POST /api/cart/{id}/promo` with code `SAVE15` → 200, discount `15.00`, total `84.99`

## Notifications

### TC-09 · Confirmation email shows the reduced amount

- **Priority:** P2
- **Covers:** AC-6
- **Tags:** email
- **Preconditions:** order from TC-01 exists, the mail catcher is reachable

1. Open the mail catcher and find the email for the order from TC-01 → the email exists, subject "Your order"
2. Read the amount line → "Total paid: $80.00", code `SAVE20` is named

## Out of scope

- Fixed-amount codes on the yearly plan: not touched by the diff, the ticket is silent (see Open questions).
- The real charge at the payment provider: the stand uses the sandbox, only the order amount is checked.
- Load and performance of the promo endpoint.

## Covered by automation

- `tests/pricing/test_promo_percent.py` — percentage calculation for the monthly plan, 6 cases. The yearly plan was added to the parameters in this MR.
- `e2e/checkout_promo.spec.ts` — apply and remove a code on the monthly plan in a browser.

## Sources

- Ticket TASK-123: description, acceptance criteria, 4 comments.
- MR shop-web!42: diff of `PriceCalculator`, `PromoService`, `checkout/summary` component.
- `context.md` of this run.

## Open questions

- Should fixed-amount codes work on the yearly plan? Asked the product owner, no answer yet. Does not stop the run.
