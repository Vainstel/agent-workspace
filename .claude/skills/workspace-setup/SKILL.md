---
name: workspace-setup
description: Check that this machine and this workspace are ready for work, and walk the user through whatever is missing — programs, the `.env` file, MCP servers and their authorization, the workspace structure, and what a role needs (QA, developer, DevOps). Use on a new laptop or a fresh clone, when the user says "set up my environment", "check my setup", "is everything ready", "why does the MCP not work", and at the start of a role session when the check has not been run yet.
---

# Workspace setup check

One read-only script reports the state; you then fix the gaps together with the user, one at a time. Nothing is installed or changed without the user's OK.

## 1. Run the check

```
bash .claude/skills/workspace-setup/scripts/check.sh --role <qa|dev|devops>
```

Without `--role` it checks everything. Lines start with `OK`, `MISSING` (blocks work) or `WARN` (blocks only what uses it). The script never prints a secret value, only variable names.

## 2. Check what the script cannot see

- **MCP servers.** Look at the tools you really have in this session. For each server in `.mcp.json`: connected, failed, or needs authorization. A failed or unauthorized server the role needs → tell the user to open `/mcp`, start or authorize it there, and say which one and why.
- **Trim the list.** Servers the user will not use cost context: propose removing them from `.mcp.json`.

## 3. What each role needs

- **Everyone:** git, Claude Code, Python 3, Node.js; `.env` copied from `.env.example`; `source <workspace>/tools/env.sh` in the shell profile; the workspace initialized by `/init_workspace_manager`.
- **QA (`qa_engineer`):**
  - MCP: a browser (`playwright`) for UI cases and screenshots, the issue tracker (`atlassian` or another), the git hosting (`github` or `gitlab`).
  - Product notes: `.claude/skills/qa-knowledge/products/<product>.md` filled in from `_template.md`. Without it every run asks where to test and how to check the build.
  - Docker, when stands or databases run locally.
- **Developer:** the git hosting MCP, `context7`, the IDE server (`idea`) when used, Docker for local databases; the repo's own toolchain is described in that repo's `CLAUDE.md`.
- **DevOps:** the git hosting MCP, Docker, the monitoring server (`datadog` or another); cloud CLIs are described in the product's `CLAUDE.md`.

## 4. Report and fix

Report in this shape: one line with the verdict (ready / ready for part of the work / not ready), then the gaps as bullets, each with the exact step for the user, most blocking first. Then offer to go through them one by one.

Rules:

- **Secrets are typed by the user**, into `.env`, never into the chat. If one lands in the chat, tell the user to rotate it.
- Installing a program, editing the shell profile or `.mcp.json`: show the command or the change and wait for the OK.
- After a fix, run the script again and show only what changed.
- When everything the role needs is `OK`, say so in one line and stop: no tour, no extra advice.

## When to run it without being asked

- `workspace-manager`, first-time setup: before the first question about orgs.
- A role session (`/init_qa_engineer` and the others): once, when the user gives the first task and the check has not been run in this session. Report only what blocks that task.
