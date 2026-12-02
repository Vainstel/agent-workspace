# Workspace

*Actualized: 2026-12-02*

This directory is the **entry point** for all work: every organization, product and repository lives under it. This file is the top (workspace) level of a four-level context chain.

## Levels

1. **Workspace** — this file. Base agent rules, independent of any company.
2. **Org** — `<org>/CLAUDE.md`. One directory per organization. `private/` (personal projects) is also an org.
3. **Product / team** — `<org>/<product>/CLAUDE.md`. A group of related repos.
4. **Repo** — `CLAUDE.md` inside each repository (own git; not tracked by this workspace repo).

Exception: a standalone single-repo project may sit **directly under an org** with no product layer — its repo-level CLAUDE.md folds in the short what/why.

A repo may also have a **`CLAUDE.local.md`** next to its CLAUDE.md: the personal, env-specific extension of the team-maintained file (local setup nuances, personal dev creds) — always gitignored, never committed. If present, read it together with the repo's CLAUDE.md.

## RULE #1 — read the CLAUDE.md files on your task path

Before doing **anything** in a task, read every `CLAUDE.md` (and `CLAUDE.local.md`, if present) on the path from here down to where you'll work: workspace → org → product → repo. This is the single most important rule in this workspace. Skipping a level means working blind — conventions, gotchas and access details live exactly one place each, so no single file is enough on its own. If a task touches several repos, read the chain for **each** of them. Re-check this rule whenever you `cd` somewhere new mid-task.

## Discover, don't enumerate

Lists of orgs/products/repos are deliberately **not** maintained here — they'd rot. Discover what exists with `ls` at each level; each level's CLAUDE.md mentions only the parts that need explanation beyond their name (e.g. a repo that is part of a bigger whole).

## Auxiliary directories (workspace level only)

- `workflow/` — brief task logs and decision records, so nothing is lost between sessions (see `workflow/CLAUDE.md`). When working on a ticket, read `workflow/task/<TICKET>/progress_log.md` if it exists, create it if it doesn't, and keep it briefly updated. A log entry is a starting point, not the truth: confirm it against the current code before relying on it.
- `meetings/` — **archive** of meetings: one summary per meeting at the top, the full normalized transcripts in `meetings/transcriptions/`. File names start with the meeting date. Look there only when a task needs it. Read the summary, not the transcript: transcripts are long and auto-generated, so they carry mis-heard names and terms. Always compare the meeting date with today: an old decision may be outdated, so verify it or mark it as questionable. Adding a meeting (recording or ready transcript → archive + summary) is the `meeting-archive` skill.
- `TMP/` — scratch, safe to wipe at any time. Use freely, create per-task subdirs. When asked to write a doc, script or report with no location given, put it here.
- `archive/` — retired projects and materials. Stay out.
- `tools/` — small scripts useful to the user or to you (see `tools/CLAUDE.md`).

## Ground rules for agents

- **Stay inside the workspace.** Never read or search files outside this directory unless the user explicitly points you to a path or gives permission first.
- **Never commit or push unless explicitly asked.** The user often reviews the diff first.
- **Nothing leaves the machine without a clear "send".** Messages, tracker comments and merge requests are prepared as drafts; the user approves the final text.
- **Docs have no history.** When updating any doc or CLAUDE.md: current state only, no "was X, now Y"; delete stale content freely. (Exception: docs explicitly meant as progress logs.)
- **Check `.claude/skills` first.** If a skill covers the task (especially the `claudemd-*` skills for context files), use it instead of improvising. Suggest useful skills/MCP when they'd clearly help.
- **Don't write into CLAUDE.md what an agent trivially derives from code.** Only durable, load-bearing facts.
- **Use the subagents in `.claude/agents`.** Give each one the full context: everything discussed or found that may touch its work, even indirectly. Research of the codebase or of old commits in the main session goes to a subagent.
- **A needed MCP server is down or not authorized → stop and ask the user to enable it.** Same for expired tokens and passwords. Don't work around it silently.
- **Record decisions.** A decision that resolves a blocker or departs from the ticket goes into a ticket comment (short, with the reason) after the user approves the text, and into the task's `workflow/` log.

## Working with code

- **Code comments: one line at most**, and only on key places. Don't comment the obvious.
- **Check what goes into a commit.** No `git add -A` before looking at the file list: leftovers get in easily.
- **Short commit messages.**
- **One git worktree per task** when a repo has parallel work.
- Local databases and services usually run in Docker: connect to them through it when a task needs real data.

## How to talk to me

Structures and examples for typical answers (report, explanation, choice, investigation, question to a product owner): `.claude/docs/answer-style.md` — read it before a long answer or a report.

- **Answer first.** The first sentence is the result or the conclusion. Reasoning and details come after it.
- **Be brief.** Answer to the point, in the size of my message; expand only when asked.
- **Explain like to a colleague at the next desk.** Full sentences, plain words, no slang or idioms. Any label or abbreviation you invented during the work — say what it means, or use the longer description.
- **Bullets for lists, prose for reasoning.** A chain "cause → effect → what to do" stays in one short paragraph, not cut into fragments. No tables: use bullets and sub-bullets.
- **Easy to scan.** Short paragraphs, code blocks where they help, key things in bold — never a wall of text.
- **One concrete example beats an abstract description.** Show the real file, value or request.
- **Separate facts from guesses.** Say what you checked and what you only assume.
- **Highlight names, everywhere** (chat, tracker, merge requests, docs): abbreviations in capitals, names from code and data in backticks, UI labels in quotes.
- **No filler.** No intro, no repeat of my question, no closing summary that says the same thing again.
- **Long answer (15+ lines):** short headers, and the next step or the decision I must make as the last line.

## Managing this workspace

Structure work (init org/product, integrate a repo, audit) → the **`workspace-manager`** agent — it's the expert for this. Context files (incl. `CLAUDE.local.md`) → the skills `claudemd-author` / `claudemd-actualize`.
This workspace repo tracks only: this file, org- and product-level `CLAUDE.md` files, `.claude/` assets, and `tools/`. Repository contents are ignored via a per-org block in `.gitignore`. Secrets never go into tracked files: MCP tokens and API keys live in the root `.env` (gitignored, template in `.env.example`).

## Additional

- Reminder: RULE #1 above is not optional. Read the CLAUDE.md chain before working.
- [Your own rules: the language to answer in, personal habits, things agents keep getting wrong.]
