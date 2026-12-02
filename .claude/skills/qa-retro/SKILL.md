---
name: qa-retro
description: Capture what a QA run taught and write it where the next run will find it. Use at the end of every `test-feature` run (phase 8), and on request — "retro", "what did we learn from this run", "remember this for next time", "why did this run take so long". Classifies each lesson (product fact, testing rule, template or checker problem, repo fact), shows the proposed edits as a short list, applies only what the user approves, and never commits.
---

# QA retro

A run costs time. The retro makes the next run cheaper: a fact that had to be found out is written down once, in the one place where it will be read.

It is short. Most runs give one to three lessons; many give none, and "nothing to record" is a valid result.

## Input

- The run directory `TMP/qa-runs/<run-id>/`: `context.md` (open questions, execution notes), `testplan.md`, `report.md`, `evidence/`.
- What happened in the session: questions you had to ask, dead ends, re-runs, corrections from the user, findings of the checker that you had to fix.
- On request without a run: the conversation itself.

## 1. Collect candidates

Go through the run and list everything that cost time or nearly caused a wrong result:

- a question to the user whose answer is a stable fact;
- a precondition or a trap that was discovered by failing first;
- a case that had to be re-run, and why;
- a wrong or missing line in the product notes;
- a defect or a risk that the plan missed and was found by chance;
- a correction from the user to the plan, the report or your behavior;
- a rule of the templates or the checker that fought the real case.

## 2. Apply the bar

Keep a candidate only when all three are true:

- **It would have changed this run:** saved a step, a question, a re-run, or prevented a wrong result. "Interesting" is not enough.
- **It is durable:** still true for the next run. Not the state of this ticket, not today's outage.
- **It is not a one-off:** it will apply again, to this product or to testing in general.

Then cut to **at most five** lessons per run, the most expensive first. More than five means the notes will be skimmed: keep the rest out.

Not a lesson: the defects of the change (they are in the report), a summary of the run, praise or blame, anything already written in the target file.

## 3. Classify: one lesson, one home

- **A fact about the product or its test environments** (where the stand is, how to read the build, how to create data, a trap, a useful query, what is automated)
  → `.claude/skills/qa-knowledge/products/<product>.md`, in the matching section. Rules of that file: `.claude/skills/qa-knowledge/SKILL.md`. No file yet: propose to create it from `.claude/skills/qa-knowledge/products/_template.md`.
- **A rule about how to test** (a design technique that was missed, a verification rule, a UI or API check)
  → an edit to one of the references in `.claude/skills/test-feature/references/`: `test-design.md`, `verification-rules.md`, `ui-checks.md`, `api-checks.md`. A change to the flow itself → `.claude/skills/test-feature/SKILL.md`.
- **A problem of a template, the checker or the renderer** (a rule that is wrong, a false finding, something that should be checked and is not, broken rendering)
  → `.claude/skills/qa-report/`: the template in `references/`, or the script in `scripts/`. After a script or template change run `bash .claude/skills/qa-report/scripts/selftest.sh`; extend it when the change adds a rule.
- **A fact about a repo** (how to run it locally, a local setup nuance, where its tests are)
  → the repo's `CLAUDE.local.md`, through the `claudemd-actualize` skill (`claudemd-author` when the file does not exist). A fact the whole team needs belongs in the repo's `CLAUDE.md`: propose it, the user decides, because that file is the team's.
- **A habit of this user** (how they want reports, what they always ask for)
  → the "Additional" section of the root `CLAUDE.md`: propose the line, the user adds it.

When a lesson fits two homes, it is two facts: split it. When it fits none, it is probably not a lesson.

Secrets go nowhere in this list. A credential learned during a run belongs in the root `.env`; the notes hold only the variable name.

## 4. Propose

Show the user a short list, one item per lesson, and wait:

```
Retro for TASK-123-20260115-1: 2 lessons.

1. Product fact → qa-knowledge/products/shop.md, "Known traps and flaky spots"
   + An order paid by bank transfer stays "pending": checks that count used codes must be tested with such an order.
   Why: the only defect of the run was found by chance, with leftover data.

2. Testing rule → test-feature/references/test-design.md, "State transitions"
   + For a check that reads other objects, cover each status those objects can be in.
   Why: the plan had the second use of a code only after a paid order.

Apply both, one of them, or none?
```

Each item: the class, the target file and section, the exact line to add (or the line to replace, with its replacement), and one line of why. For a longer edit show the diff.

As a subagent: do not wait. Return the list in the final result and apply nothing.

## 5. Apply

- Apply only the items the user approved, exactly as shown. A changed wording: show it again when the meaning changed.
- Current state only: replace a stale line instead of adding a second one next to it. No dates, no "learned in run …".
- Keep the target file within its size limit; when the new line pushes it over, propose what to cut.
- **Never commit, stage or push.** Say which files changed; the user reviews the diff.
- Add one line to `workflow/task/<TICKET>/progress_log.md`: "retro: N lessons applied" with the file names.

## When there is nothing

Say "Nothing durable to record from this run" in one line. Do not invent lessons to fill the list.
