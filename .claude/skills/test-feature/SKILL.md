---
name: test-feature
description: The QA run flow — verify a ticket or a merge request from inputs to a signed-off report, in eight phases with a file as the output of each. Use for "test this ticket", "QA this MR", "verify TASK-123", "check this PR before release", "write a test plan for …", "continue the QA run", or any request to check that a change does what was asked and breaks nothing around it. Documents are checked and rendered by the `qa-report` skill; product notes come from `qa-knowledge`; lessons go to `qa-retro`.
---

# Test a feature

One run verifies one change. Everything the run produces lives in one directory, so a run can be stopped and continued by reading its files.

- **Run id:** `<TICKET>-<YYYYMMDD>-<n>`, for example `TASK-123-20260115-1`. No ticket: a short slug instead (`promo-yearly-20260115-1`). `<n>` grows when the same ticket is run again on the same day.
- **Run directory:** `TMP/qa-runs/<run-id>/`
  - `context.md` — what is tested, on what, with which data
  - `testplan.md`, `testplan.html` — the plan
  - `evidence/` — one artifact per observation
  - `report.md`, `report.html` — the result

`TMP/` is scratch and gitignored: copy a report elsewhere if it must survive.

## Phases

Each phase has an input, an output file and an exit condition. Do not start a phase before the previous one has reached its exit.

### 1. Inputs

- **Input:** a ticket key or URL, and/or an MR/PR link, or a free description.
- **Do:** fetch the ticket (description, acceptance criteria, comments, linked tickets) and the change (description, diff, changed files) through the connected MCP servers. A needed server is missing or not authorized: stop and ask the user to enable it. Do not continue from memory or from the title alone.
- **Output:** the run directory, with the raw facts at the top of `context.md`.
- **Exit:** you can name the change, its repo(s) and the build that should contain it.

### 2. Context

- **Input:** the ticket, the diff, the repos.
- **Do:** read the `CLAUDE.md` chain of every touched repo (and `CLAUDE.local.md`). Read the product notes: `.claude/skills/qa-knowledge/products/<product>.md`, when the file exists. Read the diff for what it touches beyond the ticket.
- **Output:** `context.md` with these sections: "What changes for the user"; "Acceptance criteria" as `- **AC-1:** …`, `- **AC-2:** …` (number them yourself when the ticket does not; keep the ticket's wording); "Impacted areas beyond the ticket"; "Environment and build"; "Test data created" (filled in phase 5); "Open questions".
- **Exit:** every acceptance criterion has a number, and every open question is either answered or marked as not stopping the run.

### 3. Test plan

- **Input:** `context.md`.
- **Do:** design the cases by `references/test-design.md`. Write `testplan.md` by `.claude/skills/qa-report/references/testplan-template.md`. Then run the checker and the renderer of the `qa-report` skill.
- **Output:** `testplan.md`, `testplan.html`.
- **Exit:** the checker prints `OK`.

### 4. Approval gate

- **As the main agent:** show the plan summary and wait for the user's OK. The summary: the number of cases by priority, the concern sections, what is out of scope, the open questions, the environment you intend to use, any destructive step. Give the path to `testplan.html`.
- **As a subagent:** do not wait and do not ask. Continue only with read-only, non-destructive checks; return the plan and the questions in the final result.
- **Exit:** the user's OK (with their changes applied to the plan and the checker green again), or the subagent limits accepted.

### 5. Environment and data

- **Input:** the approved plan; the environment from `qa-knowledge`, `CLAUDE.local.md` or the user's words (a local stand in Docker, a shared test stand).
- **Do:**
  - There is no provisioning automation here. When nothing says where to test, ask.
  - **Verify the build first:** read the deployed commit or version and compare it with the change. A wrong build: stop; testing it proves nothing.
  - Create the test data. Write every created id into `context.md` at the moment you create it.
  - Never use production. A destructive step (deleting data, restarting a shared service, changing shared settings) needs the user's explicit go-ahead for that step.
- **Output:** `context.md` updated: environment, verified build, data ids.
- **Exit:** the build is confirmed and the preconditions of the plan hold.

### 6. Execution

- **Input:** the plan, the prepared environment.
- **Do:** run the happy-path case first. Then per case: perform the steps, save evidence to `evidence/<case-id>-<n>.<ext>` (request and response, screenshot, log line, database row), set a verdict. Rules: `references/verification-rules.md`.
  - UI: the Playwright MCP server, or the `agent-browser` CLI when it is installed. Checklist: `references/ui-checks.md`.
  - API: curl or another HTTP client. Checklist: `references/api-checks.md`.
  - Database and logs: through Docker, read-only unless the case says otherwise.
  - Independent groups of cases may go to the `qa-worker` subagent (`.claude/agents/qa-worker.md`), one group per worker. Give it the run directory, the case ids, the environment, the data and the access notes. It returns verdicts and evidence paths; you write the report. Groups that share data or change the same state stay sequential.
- **Output:** files in `evidence/`, and a verdict with actual results for every case (keep working notes in `context.md` under "Execution notes" until the report exists).
- **Exit:** every case has a verdict, or a stop condition from the verification rules was hit and reported.

### 7. Report

- **Input:** verdicts and evidence.
- **Do:** write `report.md` by `.claude/skills/qa-report/references/report-template.md`; run the checker and the renderer. Then answer the user in the "Report after finished work" shape of `.claude/docs/answer-style.md`: the verdict and the main reason, what was checked, what was not, the paths to `report.html` and `report.md`, the next step. Write one bug report draft per defect in the "Bug report (QA)" shape of the same file.
- **Output:** `report.md`, `report.html`, the drafts in the chat. Add one line to `workflow/task/<TICKET>/progress_log.md`: the run id, the verdict, the defects.
- **Exit:** the checker prints `OK`. Nothing is posted to the tracker or the merge request until the user says "send" for the final text.

### 8. Retro

Hand off to the `qa-retro` skill: what this run taught, and where it should be written down.

## Shortcuts

- **The environment is already known** (the user named it, or the product notes describe it): do not ask again; phases 1–4 as usual, phase 5 starts at the build check.
- **A plan already exists** in the run directory and the user approved it: run the checker on it and start at phase 5.
- **"Just write the plan":** stop after phase 3 and show the summary of phase 4.
- **A free description with no ticket:** write the acceptance criteria yourself from the description, and have the user confirm them at the gate.

## Resuming an interrupted run

Read the run directory, in this order, and continue from the first missing piece:

1. No `context.md` or no numbered criteria in it → phase 2.
2. No `testplan.md`, or the checker fails on it → phase 3.
3. A plan, no evidence → the gate (ask whether the plan was approved), then phase 5. **Check the build again**: the stand may have been redeployed.
4. Evidence for some cases → phase 6, from the first case without evidence. Do not trust verdicts that have no artifact.
5. `report.md` exists but the checker fails → phase 7.

## Invariants

- No test without a verified build. No verdict without an artifact.
- The plan is written and approved before execution; a case invented during execution is added to the plan first.
- Report only what was executed. "Saw" and "assume" stay separate.
- Never production. Destructive steps only after an explicit go-ahead.
- Every id you create is written down; cleanup is reported, not assumed.
- No secrets in any file of the run: mask tokens, passwords and personal data in evidence.
- Drafts only: the user sends comments, bug reports and status changes. When you ask whether to send something, say in brackets what the action does and where it goes, in a few words: "Send the bug report? (creates a new issue in Jira project ABC)", "Post the verdict? (adds a comment to TASK-123)". No tracker connected: say that the text is for copying by hand.
- You do not fix product code during a run.
