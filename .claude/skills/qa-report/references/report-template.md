# Test report template

File: `TMP/qa-runs/<run-id>/report.md`. Checked by `.claude/skills/qa-report/scripts/check_docs.py`. A filled example: `.claude/skills/qa-report/references/samples/report.md`.

## Skeleton

````markdown
# Test Report — <run-id> (<feature summary>)

- **Ticket:** <key, or n/a>
- **MR:** <reference, or n/a>
- **Executed by:** <who or what ran the cases>
- **Date:** <YYYY-MM-DD>
- **Build verified:** <commit or version, where, and how it was read>

## Verdict: PASS | FAIL | PASS-with-notes | BLOCKED

<One paragraph: the main reason, in product words.>

## Summary

- **Passed:** <n>
- **Passed with notes:** <n>
- **Failed:** <n>
- **Blocked:** <n>
- **Skipped:** <n>
- **Defects:**
  - D-1 · S2 · <title> (TC-06)

## Feature under test

<Short, may link to the plan.>

## Test environment

- <Stand, and the build that was really deployed: commit and how it was checked.>

## <Concern>

### TC-01 · <title copied from the plan>

- **Priority:** P1
- **Covers:** AC-1
- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-01-1.txt), [order row](evidence/TC-01-2.txt)

1. <action as executed, with real ids> → <actual result>

### TC-06 · <title copied from the plan>

- **Priority:** P2
- **Covers:** AC-4
- **Result:** FAIL
- **Evidence:** [HTTP exchange](evidence/TC-06-1.txt)

1. <action> → **<actual result>** (expected <expected result>)

#### Defect D-1 · <what is wrong and where, in product words>

- **Severity:** S2
- **Priority:** P1
- **Steps:**
  1. <step with real values>
  2. <step>
- **Expected:** <…>
- **Actual:** <…>
- **Scope:** <how often, which inputs, what is not affected>
- **Introduced by this change:** yes — <how you know>

## Not covered

- **<what>:** <why it was not checked>. Risk: <what can go wrong because of it>.

## Run details

- **Executed:** <dates and times, who or what executed>
- **Data created:** <ids of accounts, orders, records>
- **Cleanup:** <what was removed, what was left and why>
````

## Format rules (the checker depends on them)

- **Title and run id** match the plan: `# Test Report — <run-id> (<feature summary>)`.
- **Verdict heading:** `## Verdict: <value>`, followed by a paragraph.
- **Required sections:** "Summary", "Feature under test", "Test environment", "Not covered", "Run details".
- **Summary:** the five count lines exactly as in the skeleton, and every defect id.
- **Cases:** every case of the plan appears once, in the same concern section, with the same id, title and Priority.
- **Result:** `- **Result:** <value>`, one of `PASS`, `FAIL`, `BLOCKED`, `SKIPPED`, `PASS-with-notes`. Meanings: `.claude/skills/test-feature/references/verification-rules.md`.
  - `PASS-with-notes` also needs `- **Notes:** …`.
  - `BLOCKED` and `SKIPPED` also need `- **Reason:** …`.
- **Evidence:** links of the form `[name](evidence/<case-id>-<n>.<ext>)`. Required for every result except `SKIPPED`; the file must exist.
- **Steps:** `action → actual result`. Required for `PASS`, `PASS-with-notes` and `FAIL`. Where the actual result differs from the expected one, make it bold and add the expected one in brackets.
- **Defect:** `#### Defect D-<n> · <title>` inside the case that found it, with all seven fields. Steps of the defect are an indented list under `- **Steps:**`. "Introduced by this change" starts with `yes`, `no` or `unknown`. Defect ids are unique in the report.
- **Re-run:** the case shows the latest state only, plus `- **Re-run:** <one line: why it was run again and what changed>`.

## Run verdict: the algorithm

Take the first rule that matches.

1. **FAIL** — a P1 case has the result `FAIL`, or any defect has severity S1 or S2 and "Introduced by this change" is not `no`.
2. **BLOCKED** — a P1 case has the result `BLOCKED`, or no case at all was executed (every case is `BLOCKED` or `SKIPPED`).
3. **PASS-with-notes** — any case has a result other than `PASS`. This covers: a failed P2 or P3 case with an S3 or S4 defect, a serious defect that existed before the change, a blocked or skipped case, a case passed with notes.
4. **PASS** — every case is `PASS`.

The verdict speaks about the change under test. A serious defect that was there before the change does not fail the run by itself, but it is still reported and listed in the Summary.

## Severity and priority

Two independent fields. Severity is the damage; priority is how soon it must be fixed. A typo on the main page is S4 and may be P1.

- **Severity** (impact on the user or the data):
  - **S1** — data loss or corruption, wrong money, security hole, or the feature cannot be used at all.
  - **S2** — a main scenario gives a wrong result or fails, and there is no reasonable way around it.
  - **S3** — a secondary scenario is wrong, or a main one has an acceptable way around it.
  - **S4** — cosmetic: text, layout, a confusing but harmless detail.
- **Priority** (your proposal; the team decides):
  - **P1** — fix before this change is released.
  - **P2** — fix soon, the release may go without it.
  - **P3** — fix when convenient.

## Content rules

- **State what was done and seen**, with real ids and values. No advice on the code and no review comments: a one-line cause found on the way goes into the defect's Scope or "Introduced by this change" as a hint.
- **Nothing that was not executed.** A step you did not perform is not in the list. A case you did not run is `SKIPPED`.
- **Not covered** names every gap with its risk: blocked and skipped cases, things out of scope, criteria that could not be observed.
- **Bug report drafts** for the tracker are built from the defect blocks in the "Bug report (QA)" shape of `.claude/docs/answer-style.md`. They are drafts: the user sends them.
