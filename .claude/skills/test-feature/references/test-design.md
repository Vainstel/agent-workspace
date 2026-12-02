# Test design

How to get from `context.md` to the cases of `testplan.md`. The format of a case is in `.claude/skills/qa-report/references/testplan-template.md`.

## 1. Start from the acceptance criteria

For each criterion write at least two cases:

- **Positive:** the criterion holds with typical, real values.
- **Negative:** the nearest input or state where it must not hold, and what the product must do instead (the exact message, code, unchanged data).

A criterion that cannot be observed ("the code is clean", "performance is fine") gets no case: it goes to "Out of scope" with the reason, or becomes an open question.

A criterion that is vague ("works correctly") is a question to the user before it is a case. Propose the concrete reading and let them confirm.

## 2. Then read the diff

The ticket says what should change; the diff says what did. Look for:

- **Shared code:** a function, query or component used by other features. Each other user is a regression neighbour.
- **Changes the ticket does not mention:** a renamed field, a moved rounding, a new default, a removed check.
- **Data shape:** new columns, new statuses, migrations. Old records must still work (see backward compatibility below).
- **Configuration and flags:** the behavior with the flag off is a case too.
- **Deleted tests or weakened assertions:** what they guarded is now unguarded.

Write what you found into `context.md` under "Impacted areas beyond the ticket", and cover each item or put it out of scope.

## 3. Pick the techniques that fit

Do not apply all of them. Pick by what the change is made of.

- **Equivalence classes** — inputs that the product treats the same way. One value per class is enough. Use for any field or parameter.
- **Boundary values** — the edges of each class: minimum, maximum, just inside, just outside, zero, empty. Use for numbers, lengths, dates, amounts, list sizes.
- **State transitions** — an object with statuses (order, subscription, document). Cover each allowed transition once and the most harmful forbidden ones.
- **Decision table** — several conditions that combine into different outcomes (plan × code type × customer type). Write the table in your notes, turn each distinct outcome into a case.
- **Pairwise** — many independent options (browser × locale × plan × payment method). Cover every pair of values, not every combination.
- **Error and timeout paths** — a dependency answers with an error, slowly, or not at all. What does the user see, and what state is left behind?
- **Permissions and roles** — each role that may, and one that may not. Check the direct request too, not only that the button is hidden.
- **Idempotency and retries** — the same request twice, a double click, a repeated webhook. One effect, not two.
- **Concurrency** — two actors on the same object at the same moment (two tabs, two users, a job and a user).
- **Localisation and time zones** — long translations, non-Latin text, right-to-left; dates around midnight, month ends, daylight saving changes, a user in another time zone than the server.
- **Backward compatibility of data** — records created before the change: do they open, calculate, migrate? Old clients against the new API.

## 4. Regression neighbours

Add a short regression pass over what stands next to the change:

- the same feature on the other plan, role, platform or entry point;
- the features that share the changed code (from step 2);
- the step before and the step after in the user's flow.

Mark these cases with `regression` in Covers. One or two steps each is enough: they answer "still works", not "works in every way".

Check "Covered by automation" first. A behavior with a solid automated test does not need a manual copy, unless the diff changed that test.

## 5. Priorities

Priority is risk: how likely the case is to fail times how much a failure costs.

- **P1** — the reason the change exists, money, data, security, or the main flow around it. A failure stops the release. Run all of them, always.
- **P2** — important secondary behavior: negative paths with a clear user impact, the nearest regression neighbours. A failure is fixed soon, and may or may not stop the release.
- **P3** — edge cases, rare combinations, cosmetics. Run when time allows; the first to be cut.

A plan where everything is P1 has no priorities. As a rough shape: a third or less of the cases are P1.

## 6. The happy path comes first

`TC-01` is the main success scenario from the first user action to the final stored result, with the tag `happy-path`. It is run first. If it fails, stop and report: the other cases stand on it.

## 7. Granularity

- **One behavior per case.** A case fails for one reason. If the title needs "and", split it.
- **Each step carries its own expected result.** `action → expected result`. An action with nothing to observe is a precondition.
- **Expected results are observable and exact:** a status code, a message text, a value in a row, a visible element. Not "works", "correct", "as expected".
- **Real values in the steps**, so that another person repeats the case without thinking.
- **Independent cases.** A case creates the state it needs or names it in Preconditions. When a case needs the result of another one, say so in Preconditions.
- **Size:** two to six steps. Longer: the first steps are probably preconditions.

## 8. What to leave out, and how to say it

Leaving things out is part of the design. Leave out:

- what the diff cannot affect, when you checked that it cannot;
- what an automated test already covers and the diff did not change;
- combinations that add no new class, boundary or state;
- what cannot be observed on the available environment (name it, with the risk).

Say it in "Out of scope", one line per item: what, and why. A reader must be able to disagree with a concrete line. "Other things were not tested" is not a line.

## Self-check before the gate

- Every criterion: a positive and a negative case, or a line in "Out of scope".
- Every item of "Impacted areas beyond the ticket": covered or out of scope.
- `TC-01` is the happy path.
- No case depends on a result that the plan does not create.
- You can explain in one sentence why each P1 is a P1.
