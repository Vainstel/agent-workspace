# agent-workspace

A template for a **Claude Code entry-point workspace**: one directory that holds all your organizations, products and repositories, with layered `CLAUDE.md` context files, authoring skills, and a manager agent that helps you set everything up and keep it all up to date.

The story and reasoning behind it — in the article: [One Entry Point for Your Coding Agent](https://dev.to/vains/one-entry-point-for-your-coding-agent-organizing-multi-repo-multi-product-context-52nd).

## Structure

The point: an agent started here quickly finds what it needs to work on, orients itself across the tree, and understands how the repos of a product relate to each other and how products relate between themselves — no repeated intro prompts to bring it up to speed each session.

![Workspace structure](TMP/workspace-structure.png)

Context is layered — the agent reads the `CLAUDE.md` chain top-down along its task path and finds the right depth at the right place, with nothing duplicated:

- **Workspace level** — single global `CLAUDE.md`: base agent rules, independent of any company.
- **Organization level** — one directory + `CLAUDE.md` per org; `private/` (personal projects) is an org too.
- **Product level** — `CLAUDE.md` per product: what it is, repo map, how services talk. A single-repo product may sit directly under an org (no product layer).
- **Repo level** — each repository's own `CLAUDE.md`, self-contained, living inside that repo's git (not tracked here). Optionally a personal, gitignored `CLAUDE.local.md` next to it for env-specific details.

The one key rule: **every fact lives on exactly one level** — how services relate goes to the product file, build commands go to the repo file. Nothing is duplicated, so nothing goes stale in two places at once.

To the right of the tree sit the helper dirs: `.claude/` (skills, commands, agents, docs), `.mcp.json`, `tools/`, `workflow/` (task logs and notes), `meetings/` (meeting archive), `TMP/`, `archive/`.

## Quick start

1. Clone this template (or "Use this template") and open it in Claude Code.
2. Copy `.env.example` to `.env`, fill in the tokens you need, and add `source <workspace>/tools/env.sh` to your shell profile. Trim `.mcp.json` to the servers you really use.
3. Run **`/init_workspace_manager`** (or just say "set up my workspace") — it walks you through initializing orgs/products and integrating existing repos (local paths or GitHub/GitLab URLs).
4. Once you have real content, let the agent delete the `org_1/` and `org_2/` mock skeletons.
5. Open the root `CLAUDE.md` and adjust "How to talk to me" and "Additional" to yourself.

## What's inside

- `CLAUDE.md` — workspace-level rules, the agent's starting point: the level structure, ground rules, code habits and how answers should look.
- `.claude/agents/` + `.claude/commands/` — role personas, each with an `init_<role>` command that activates it as the main agent; the same files work as subagents.
  - `workspace-manager` — sets up and maintains the structure.
  - `developer_backend`, `developer_frontend`, `developer_ios`, `developer_ios_backend`, `developer_android`, `devops` — developer personas; adjust the stack lists.
  - `qa_engineer` — QA persona: risk-based verification of a ticket or merge request; runs the `test-feature` flow.
  - `qa-worker` — subagent that executes one group of test cases and returns verdicts with evidence.
  - `code_reviewer` — reviews local changes before a push.
  - `flow-visualizer` — draws a swimlane diagram of a flow across services from a YAML model (with `tools/flow-visualizer/`).
- `.claude/skills/`
  - `claudemd-author` / `claudemd-actualize` — create and refresh `CLAUDE.md` / `CLAUDE.local.md` at every level.
  - `workspace-update` — refreshes the workspace itself from this template.
  - `workspace-setup` — checks that the machine and the workspace are ready (programs, `.env`, MCP servers, what a role needs) and walks you through the gaps. Say "check my setup" on a new laptop.
  - `test-feature` — the QA run flow: context → test plan → approval → execution with evidence → report → retro, all in `TMP/qa-runs/<run-id>/`.
  - `qa-report` — test plan and report templates, a checker (`check_docs.py`), an HTML renderer (`render.py`) and a complete sample run.
  - `qa-knowledge` — your own QA notes per product (environments, build check, test data, traps); starts as a template.
  - `qa-retro` — writes down what a run taught, after your approval.
  - `meeting-archive` — turns a recording or a transcript into an archived transcript plus a summary in `meetings/`.
  - `project-docs`, `spec-writing`, `technical-articles` — small, current, non-duplicated docs, specs and write-ups.
  - `english-check` — grammar check of an English message, without nitpicking style.
- `.claude/docs/answer-style.md` — structures and examples for reports, explanations, choices, bug reports and questions to a product owner.
- `.mcp.json` — default MCP servers (docker, context7, playwright, atlassian, github, gitlab, idea, datadog) with no secrets inside; trim to what you use.
- `.env.example` — placeholders for tokens and API keys; the real `.env` is gitignored.
- `tools/` — small standalone scripts (`env.sh` loads `.env`).
- `workflow/` — per-task progress logs and decision records, so a task survives between sessions.
- `meetings/` — meeting summaries and transcripts (content gitignored).
- `TMP/` — scratch space; default place for generated docs, scripts, reports and screenshots.
- `archive/` — retired projects and materials.
- `org_1/`, `org_2/` — mock skeletons: the standard org → product → repo shape and the single-repo exception. Delete after setup.
- `private/` — personal-projects org (kept; flexible nesting).
- `.workspace-meta.yml` — template provenance (source, version, initialized date).

This workspace repo tracks **only** the `CLAUDE.md` files down to product level plus the helper dirs; repository contents are gitignored (see `.gitignore` for the per-org block pattern). Personal content (`workflow/`, `meetings/`, `TMP/`, `archive/`, `.env`) is gitignored too.

## Maintaining

- **`claudemd-author`** — creates `CLAUDE.md` at any level (and `CLAUDE.local.md`) with the fixed per-level section structure, stamped `*Actualized: YYYY-MM-DD*`.
- **`claudemd-actualize`** — refreshes an existing file against reality since its date stamp (commits, code, your org's docs via MCP): removes stale, inserts current truth, updates the stamp.
- **`workspace-update`** — refreshes the workspace itself from this template (skills, commands, agents, base instructions) without touching your content; conflicts are shown, never auto-resolved.

All context-file work goes through these skills, so the structure stays consistent no matter who runs it.
