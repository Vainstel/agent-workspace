---
name: qa-report
description: Templates, checker and HTML renderer for the two documents of a QA run — `testplan.md` and `report.md` in `TMP/qa-runs/<run-id>/`. Use right after writing a test plan, right after writing a test report, and after any later touch-up of either file ("check the plan", "render the report", "validate the QA docs", "the report does not render"). The run flow itself is the `test-feature` skill.
---

# QA report

Two Markdown documents per run, both in the run directory `TMP/qa-runs/<run-id>/`:

- `testplan.md` — what will be checked. Written before execution. Template: `references/testplan-template.md`.
- `report.md` — what was checked and what was found. Same cases, plus results and evidence. Template: `references/report-template.md`.

The Markdown files are the source. The HTML files are generated from them and never edited by hand.

A complete example run lives in `references/samples/` (`context.md`, `testplan.md`, `report.md`, `evidence/`, the rendered `testplan.html` and `report.html`). Read it before writing your first plan or report: it is faster than reading the rules.

## Commands

Run from the workspace root. Both scripts need only Python 3.9+ and no packages.

```bash
python3 .claude/skills/qa-report/scripts/check_docs.py TMP/qa-runs/<run-id>
python3 .claude/skills/qa-report/scripts/render.py TMP/qa-runs/<run-id>
```

- `check_docs.py` — validates `testplan.md` and, when it exists, `report.md`. Prints findings as `file:line: message` and exits with 1 when there is at least one. Exit 0 means the documents are consistent, not that the testing is good.
- `render.py` — writes `testplan.html` and `report.html` next to the Markdown. One file each, no external requests, light and dark theme; images from `evidence/` are embedded, text evidence is linked relatively, so send the HTML together with the `evidence/` folder when someone needs the text artifacts.
- `scripts/selftest.sh` — checks the two scripts against the sample run. Run it after changing a script or a template: `bash .claude/skills/qa-report/scripts/selftest.sh`.

## When to run

1. **After writing or changing `testplan.md`:** checker, fix every finding, render.
2. **After writing or changing `report.md`:** checker, fix every finding, render.
3. **After any later touch-up** (a re-run of a case, a corrected title, a new evidence file): both again. A stale HTML next to a newer Markdown is a defect of the run.

Fix the document, not the checker. If a finding looks wrong, the format rule is probably broken in a way that is hard to see: compare with the sample. If the rule itself is wrong for your case, tell the user and note it for the `qa-retro` skill.

## Document rules in short

Test plan:

- The plan carries **no results**: no verdict words, no evidence, no "actual". It must stay valid if the run never happens.
- One `## <Concern>` section per area of behavior; cases live only inside such sections.
- A case is `### TC-<nn> · <title>` with the fields **Priority**, **Covers**, **Tags**, **Preconditions**, then numbered steps. Every step is `action → expected result`.
- The first case is the happy path and carries the tag `happy-path`.
- Case ids are stable: never renumber, never reuse the id of a removed case.
- Every acceptance criterion from `context.md` is covered by a case or named in "Out of scope". Every cited criterion is quoted in the plan.

Test report:

- The same concern sections, the same case ids, titles and priorities, copied exactly from the plan.
- Every case has a **Result** from the fixed vocabulary: `PASS`, `FAIL`, `BLOCKED`, `SKIPPED`, `PASS-with-notes`. A case that was not run is `SKIPPED` with a reason, never deleted.
- Every case except `SKIPPED` links at least one file in `evidence/`, and the file exists.
- A `FAIL` contains a defect block inside the case that found it. Severity and priority are separate fields.
- The run verdict in `## Verdict: …` is derived from the case results by the algorithm in `references/report-template.md`. The checker computes it again and compares.
- The report states what was done and seen. Review comments on the code do not belong in it.

## Evidence files

- Name: `evidence/<case-id>-<n>.<ext>`, for example `evidence/TC-04-1.txt`, `evidence/TC-02-1.png`. `<n>` counts the artifacts of one case.
- Text artifacts (`.txt`, `.json`, `.log`) start with one line: the case, the environment, the time, the build.
- Images: `.png`, `.jpg`, `.gif` or `.webp`. Link them like any other evidence; the renderer embeds them into the HTML.
- Old artifacts of a re-run case stay in the folder; the report links the latest ones.

## Typical findings and the fix

- `TC-04: step must have the form 'action → result'` — the step has no arrow or one side is empty. Add the expected result, or move the step to Preconditions.
- `AC-5 from context.md is neither covered by a case nor listed in 'Out of scope'` — add a case with `AC-5` in Covers, or a line in "Out of scope" that names `AC-5` and the reason.
- `the plan carries no results` — a verdict word in capitals or a Result field got into the plan. Reword it ("is rejected").
- `TC-03: title differs from the plan` — the title was edited in one file only. Change the plan first, then copy.
- `TC-07 is not in the plan` — a case invented during execution. Add it to `testplan.md` with the next free id, then report it.
- `TC-02: evidence file not found` — the link and the file name differ, or the artifact was never saved. Never fix this by deleting the link: capture the artifact again.
- `stated verdict PASS-with-notes, derived verdict FAIL (…)` — the message names the case or defect that decides. Change the verdict, not the case result.
- `Summary: Passed says 6, the cases give 5` — recount after every change of a result.

## Adding a case or a re-run later

- A new case: plan first (next free id), checker, then the report.
- A re-run: replace the case's result, steps and evidence with the latest state, keep the old evidence files, add `- **Re-run:** …` with one line of why. Then recount the Summary and derive the verdict again.

## What the checker does not see

It checks form and consistency. It cannot tell whether a case is worth running, whether the evidence really proves the result, or whether a step was executed at all. Those are covered by the rules in `.claude/skills/test-feature/references/verification-rules.md`.
