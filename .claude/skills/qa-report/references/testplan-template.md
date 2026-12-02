# Test plan template

File: `TMP/qa-runs/<run-id>/testplan.md`. Checked by `.claude/skills/qa-report/scripts/check_docs.py`. A filled example: `.claude/skills/qa-report/references/samples/testplan.md`.

## Skeleton

````markdown
# Test Plan — <run-id> (<feature summary>)

- **Ticket:** <key, or n/a>
- **MR:** <reference, or n/a>
- **Author:** <who wrote the plan>
- **Date:** <YYYY-MM-DD>
- **Build under test:** <commit or version, and where it is deployed>

## Feature under test

<Two or three sentences: what changes for the user.>

- **AC-1:** <text of the acceptance criterion, quoted>
- **AC-2:** <…>

## Test environment

- <Stand, services, access needed. No secrets: names of variables only.>

## Common preconditions

- <What is true for every case: build check, plans, accounts, feature flags.>

## <Concern>

### TC-01 · <title: the behavior, in product words>

- **Priority:** P1
- **Covers:** AC-1
- **Tags:** happy-path, api
- **Preconditions:** <state needed by this case, or none>

1. <action> → <expected result>
2. <action> → <expected result>

## Out of scope

- <What is not tested, and why.>

## Covered by automation

- `<path/to/test_file>` — <which behavior it already checks>

## Sources

- <Ticket, MR, documents, people asked.>

## Open questions

- <Question, who was asked, whether it stops the run. Or: none.>
````

## Format rules (the checker depends on them)

- **Title:** exactly `# Test Plan — <run-id> (<feature summary>)`. The dash is an em dash. The run id has no spaces.
- **Meta lines:** the five bullets above, directly under the title, each as `- **Name:** value`. Write `n/a` when there is no ticket or MR.
- **Fixed sections**, all required, with these exact names: "Feature under test", "Test environment", "Common preconditions", "Out of scope", "Covered by automation", "Sources", "Open questions". An empty one holds a single bullet `- none`.
- **Concern sections:** every other `## ` heading. Name it after an area of behavior ("Rejected codes"), not after a test type ("Negative tests"). At least one is required.
- **Case heading:** `### TC-<nn> · <title>`: two or more digits, a middle dot `·` with a space on each side.
- **Case fields**, each on its own line, in this order:
  - `- **Priority:** P1` — one of P1, P2, P3. Meaning: `.claude/skills/test-feature/references/test-design.md`.
  - `- **Covers:** AC-1, AC-2` — criteria ids, and/or the word `regression`. Nothing else.
  - `- **Tags:** …` — free comma-separated words (`api`, `ui`, `db`, `negative`, `boundary`…). Not empty.
  - `- **Preconditions:** …` — the state this case needs, or `none`.
- **Steps:** a numbered list starting at the left margin. Every step is one line of the form `action → expected result`, with the arrow character `→`. Extra detail goes on indented lines below the step.
- **Acceptance criteria:** quoted in "Feature under test" as `- **AC-<n>:** text`, with the same numbers as in `context.md`.

## Content rules

- **No results.** No `PASS`, `FAIL`, `BLOCKED`, `SKIPPED` in capitals, no Result, Evidence, Actual or Verdict fields. Write "is rejected", not "FAIL".
- **Happy path first.** `TC-01` is the main success scenario from start to end, tagged `happy-path`. If it fails, the rest of the run is in doubt.
- **Stable ids.** A removed case leaves a hole in the numbering. A new case takes the next free number, even when it sits in an earlier section.
- **One behavior per case.** If the title needs "and", split the case. Each step carries its own expected result; a step with nothing to observe belongs in Preconditions.
- **Real values.** `SAVE20`, `$100.00`, `422`: not "a valid code", "the correct total", "an error".
- **Every criterion has a home:** a case in Covers, or a line in "Out of scope" that names it (`AC-6: …`) with the reason.
- **Covered by automation** lists existing automated tests by file name, so nobody repeats them by hand without a reason. Say when a manual case repeats one on purpose.
