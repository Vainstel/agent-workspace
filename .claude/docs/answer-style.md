# Answer style — structures and examples

Companion to "How to talk to me" in the root `CLAUDE.md`. Pick the structure that fits the message. The examples are in English; answer in the language the user writes in.

## Structures

### Report after finished work

1. Result in one sentence: what is done and whether it works.
2. What was checked and how (tests, build, manual run).
3. What is not done or needs attention.
4. Next step or the decision the user must make.

```
Done: the discount now applies to yearly plans too, the build and unit tests are green.

- **Changed:** `PriceCalculator.kt` — removed the check for the monthly period.
- **Checked:** unit tests of the billing module, by hand on the local stand.
- **Not checked:** E2E, they run in CI.

I need your decision: enable it for everyone at once, or behind a setting?
```

### Explaining how something works

1. One sentence with the main idea.
2. The mechanism as a short chain, in prose.
3. One concrete example with real names and values.
4. Where to look in the code.

```
Access is granted not at the moment of payment, but when the webhook from the payment provider arrives.

The user pays, the provider sends the `invoice.paid` event, we find the subscription
by `provider_subscription_id` and only then create the access record. This is why
there can be a pause of a few seconds between payment and access.

Example: subscription S-123 was paid at 10:00:02, access appeared at 10:00:05.

Code: `PaymentWebhookHandler.kt:84`.
```

### Choice between options

1. Recommendation first, with the main reason.
2. Each option: what it is, plus, minus. Sub-bullets, not a table.
3. What changes if the user picks another one.

```
I recommend option 1: it does not touch the database schema.

- **1. A flag in the application settings**
  - plus: no migration, can be switched off in a minute
  - minus: one more setting that must be removed later
- **2. A new column in `plan`**
  - plus: the data shows who is on the new behavior
  - minus: a migration on a big table

If you need a report on customers on the new behavior, then option 2.
```

### Problem investigation

1. The cause in one sentence, and how sure you are.
2. Evidence: what you saw and where.
3. What is only an assumption.
4. Fix or next check.

```
Cause: the renewal job fails on subscriptions with no payment method. I am sure, I reproduced it.

- **Saw:** 14 `NullPointerException` errors in the logs over the night, all on `paymentMethod`.
- **Checked:** in all 14 subscriptions the user had deleted the card.
- **Assume:** before release 4.2 such subscriptions were skipped; I did not compare the code.

The fix is small: skip such subscriptions and write a warning to the log. Should I do it?
```

### Bug report (QA)

1. Title: what is wrong and where, in product words.
2. Steps with real values, expected result, actual result.
3. Evidence: environment, build, ids, screenshot or log line.
4. How often it happens, and what is not affected.

```
Yearly plan: the promo code is accepted, but the total does not change

- **Steps:** open the offer page → choose "Yearly, $100" → enter the code `SAVE20` → Apply.
- **Expected:** total $80. **Actual:** "Code applied", total stays $100.
- **Where:** stage, build 4.2.1, user `qa+promo@example.com`, order 58112.
- **Scope:** 5 of 5 tries. The monthly plan with the same code works.
```

### Question to the user

One question, with the context needed to answer it and your own suggestion.

```
The ticket does not say what to do with subscriptions that are already active.
I suggest we leave them alone and change only new ones. OK?
```

### Question to a product owner or analyst (chat)

The reader is not in the code and answers in a minute, so the message must let them reply with one digit. Draft only; the user sends it.

**Head message** — everything needed to decide:

1. Title: id, then the question itself or its topic, in product words. Mark a blocker (`Blocker for release 1`).
2. `For:` who decides and their role; `FYI:` who should only know.
3. Scenario: one concrete customer and what they do. Real values ("3 months at $10, then free forever"), not an abstract rule.
4. Contrast in two bullets: what the product does today and what the change would do.
5. The question in one sentence.
6. `Options:` in bold on its own line, with an empty line before it. Then each option on its own line, indented and numbered ①②③. Each says what happens for the customer and who does the work. "Known limitation" is a valid option.
7. `Recommendation:` in bold on its own line, with an empty line before it: one option, with a short reason when it is not obvious.
8. If the work does not wait for the answer, say so.

**First reply in the thread** — the evidence, as bullets:

- what was checked and how (environment, date, ids)
- code places and ticket numbers
- the cost of each option, and what is live on production today
- earlier decisions this one depends on

**After the answer:**

- A reply that rests on a wrong assumption: say what was checked and where, then ask the same question again in one sentence.
- A follow-up question offers a ready split or proposal and ends with "OK with that?".
- Close with the decision and the ticket that takes it.

Short form, when the scenario fits in the title:

```
Q-12 · Gift cards: may a customer pay for delivery with a gift card?
For: @product-owner (product)

**Options:**
  ① yes, the card covers the whole order including delivery
  ② no, delivery is always paid by bank card

**Recommendation:** ①

Details in thread 👇
```

Full form, when the reader needs the scenario to understand the options:

```
Q-15: what does the customer see when one item of the order is out of stock @product-owner

A customer orders three books. At payment time one of them is no longer in stock.
• Today the whole order is refused with "Something went wrong", and the cart is emptied.
• The change can keep the cart and tell the customer which book is missing.
What should happen with the other two books?

**Options:**
  ① the customer chooses: buy the two books now, or wait for all three
  ② we sell the two books at once and refund the third

**Recommendation:** ①, the customer is not charged for an order they did not expect.
```

What to keep out of the head message: class and method names, long history, more than four options, two questions in one message (split them into two ids).

## Before and after

**Answer first**

- Bad: "I studied the code, looked at three files, compared them with the documentation and in the end found that the error is in the date parser."
- Good: "The error is in the date parser: it does not understand the time zone. Found in `DateUtils.kt:40`."

**Invented labels**

- Bad: "Fixed W2 in the fallback branch, P1 remains."
- Good: "Fixed the repeated sending of the email when the first request failed. One problem remains: duplicates on timeout."

**Reasoning cut into fragments**

- Bad: "Cache → stale → 404 → restart."
- Good: "The cache kept the old address of the service, so requests got 404. After the restart the cache was refreshed."

**Facts mixed with guesses**

- Bad: "The problem is in the network."
- Good: "The logs show timeouts to the database, this I saw. That the cause is the network, I only assume: other services worked with the database at the same time."

**Filler**

- Bad: "Great question! Let's figure it out. ... So, to sum up everything said above..."
- Good: the answer at once, and only the next step at the end.
