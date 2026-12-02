# Context — TASK-123-20260115-1

- **Ticket:** TASK-123 "Promo code on the yearly plan"
- **MR:** shop-web!42 (branch `TASK-123-yearly-promo`, base `main`)
- **Product:** web shop (invented sample)

## What changes for the user

Percentage promo codes worked only on the monthly plan. After the change a customer can apply such a code to the yearly plan on the checkout page, and the order is created with the reduced amount.

## Acceptance criteria

- **AC-1:** A valid percentage code applied to the yearly plan reduces the total by the code's percentage, and the order is created with the reduced amount.
- **AC-2:** The monthly plan keeps working with promo codes as before.
- **AC-3:** An expired or unknown code is rejected with the message "This code is not valid", and the total does not change.
- **AC-4:** A code can be used once per customer. A second use is rejected with "You have already used this code".
- **AC-5:** Removing an applied code restores the full price.
- **AC-6:** The confirmation email shows the reduced amount.

## Impacted areas beyond the ticket

- `PriceCalculator` is shared by both plans: the monthly total can change by accident.
- Rounding moved from the plan price to the order total (seen in the diff, not mentioned in the ticket).
- The "code already used" check now reads orders of both plans.

## Environment and build

- Shared test stand `stage.shop.example`, API under `/api`.
- Build under test: commit `3f9c2ab`, read from `GET /api/version` before the run.

## Test data created

- Customer `qa+promo1@example.com` (id 7781), customer `qa+promo2@example.com` (id 7782).
- Codes: `SAVE20` (20%, active), `SAVE15` (15%, active), `OLD10` (10%, expired 2025-12-31).
- Orders: 58112, 58113, 58114, 58120, 58121, 58125.

## Open questions

- Fixed-amount codes on the yearly plan: the ticket does not mention them. Assumed unchanged, not tested.
