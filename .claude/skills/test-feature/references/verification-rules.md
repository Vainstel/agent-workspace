# Verification rules

How to execute a case and decide its result. The report format is in `.claude/skills/qa-report/references/report-template.md`.

## Verdict vocabulary

- **PASS** — every step was executed, and every actual result equals the expected one. Nothing to add.
- **FAIL** — at least one actual result differs from the expected one, and the difference was reproduced. A FAIL always has a defect block.
- **PASS-with-notes** — every expected result holds, but you saw something a reader must know: slow response, a confusing text, a warning in the log, a deviation in a detail that the case does not assert. The note says what. When the note describes wrong behavior, it is a FAIL of this or another case, not a note.
- **BLOCKED** — the case could not be executed or finished for a reason outside the case: environment, access, missing data, a defect found by another case. The reason names what is needed to unblock it.
- **SKIPPED** — a decision not to run the case: cut by priority, made pointless by a change of scope, agreed with the user. The reason says who decided and why.

Not run because you ran out of time is SKIPPED, with that reason. Not run because the stand was down is BLOCKED.

## Evidence

- **Every verdict has an artifact**, saved to `evidence/<case-id>-<n>.<ext>` at the moment of observation, not reconstructed later.
- **What counts:** the request with the response (status, body), a screenshot, a log line with its timestamp, a database row with the query that returned it.
- **What it must contain:** enough to decide the result without you. The value that was asserted, the ids, the time, the environment, the build.
- **A retest claim needs a new artifact.** "Fixed, checked again" with the old file is not evidence.
- **BLOCKED needs evidence too:** the error that blocked it.
- **Mask secrets and personal data** before saving: tokens, passwords, cookies, real names, emails, card numbers.
- Text over pictures when both are possible: a response body can be searched, a screenshot cannot. Screenshots for what only the screen shows.

## Claim discipline

- **"Saw" and "assume" are different words.** "The order amount is 80.00" means you read it. "The email should be right too" is an assumption and is written as one.
- **Never report what was not executed.** No step in the report without an action behind it; no "PASS" by analogy with a similar case; no "verified in the code" as a test result.
- **Reading the code is not testing.** It may explain a result or point to the next case. It does not replace running the case.
- **One observation, one claim.** The UI shows "Saved": this proves the message, not the saved data. Read the data.

## Negative cases: verify the right guard

A request that fails has not passed the negative case yet. Check three things:

1. **The right refusal:** the expected status code, error code and message. A 500, a timeout or a validation error about another field means the guard under test never ran.
2. **No side effect:** read the state after the refusal. Nothing created, nothing changed, nothing charged, no email queued.
3. **The positive twin works:** the same request with a valid value succeeds. Otherwise the refusal may be caused by something else (expired session, wrong URL).

## Re-read state after each mutating step

After a step that changes something, read the result from the source of truth (the API read endpoint, the database, the queue, the log), not from the response of the change itself. Then continue. Stale state from a previous case is the most common cause of a false result: check preconditions at the start of each case, do not assume them.

## Check the deployed build first

Before the first case, and again after any long pause or redeploy: read the commit or version from the running environment and compare it with the change under test. Write the value and how you read it into `context.md` and the report. When the build cannot be read, say so in the report as a limitation of every result.

## Flaky results

A result that changes between tries with the same input:

- Repeat the case three times, from clean preconditions each time.
- Report the ratio: "2 of 3 tries fail".
- Any failure in the three: the case is FAIL (or PASS-with-notes when the expected result always holds but something around it varies), with the ratio in the defect's Scope.
- Look for the variable: timing, order of cases, shared data, another user on the stand. Report it as an assumption unless you proved it.

## Broken by this change, or broken before

For every defect decide "introduced by this change": `yes`, `no` or `unknown`.

- Compare with the base branch or the previous build: a second stand, a local run of the base branch, production behavior that the user confirms, an older record in the data.
- `yes` and `no` need that comparison as evidence. Without one the answer is `unknown`; a guess from reading the diff is written as a guess.
- A defect that existed before is still reported. It does not fail the run by itself (see the verdict algorithm in the report template).

## Stop conditions

Stop executing and report at once when:

- **the environment is down or unstable** — remaining cases become BLOCKED; do not guess their results;
- **the build is wrong or was replaced during the run** — results before and after the redeploy are not one run;
- **the happy path fails** — report the defect; continue only with cases that do not depend on it, and say which ones you continued;
- **a step would be destructive or would touch production** and there is no go-ahead;
- **you found data damage or a security problem** — tell the user before anything else.

A stop is a result. Write the report for what was done, with the rest as BLOCKED or SKIPPED.

## Failed case: what to do before reporting

1. Reproduce once more from clean preconditions.
2. Narrow it down: which input, which step, which state. Find the nearest variant that works.
3. Collect what a developer needs: ids, time, request id, the log line.
4. Compare with the base build when possible.
5. Write the defect block. Do not fix the code.
