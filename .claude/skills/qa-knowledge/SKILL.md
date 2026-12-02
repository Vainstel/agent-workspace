---
name: qa-knowledge
description: Your own QA notes per product — where the test environments are, how to check which build is deployed, which test accounts and data exist, how to create typical data, known traps and flaky spots, useful queries, what is already automated. Read at the start of every QA run (the `test-feature` skill, phase 2), and whenever the question is "where do I test this", "how do I make a test user", "which stand has this build", "is this already automated". Written to only through the `qa-retro` skill or on the user's direct request.
---

# QA knowledge

One file per product: `.claude/skills/qa-knowledge/products/<product>.md`. It holds what a tester must know to start testing that product without asking anyone. It starts empty and grows from real runs.

`<product>` is the directory name of the product in the workspace (`<org>/<product>/`), in lower case. When two orgs have a product with the same name, use `<org>-<product>.md`.

## Reading

1. Find the product of the change: the directory of its repo in the workspace.
2. Read `products/<product>.md` in this skill when it exists. No file: say so, continue with what the `CLAUDE.md` chain and the user give, and propose to create the file in the retro.
3. Treat every line as a starting point that may be old. A fact you are about to rely on (a URL, a container name, a query) is confirmed by using it: when it fails, tell the user and note it for the retro.

Read the file together with the repo's `CLAUDE.md` and `CLAUDE.local.md`. Those say how to build and run the code; this file says how to test the product.

## The file

Copy `products/_template.md` to `products/<product>.md` and keep its seven sections, in this order, with these names:

1. **Environments and how to reach them** — each stand: its purpose, address, who shares it, what must not be done there.
2. **How to check which build is deployed** — the exact request or command, and how to map the answer to a commit.
3. **Test accounts and data** — which accounts and fixtures exist and what each is for. Names of environment variables or pointers only.
4. **How to create typical test data** — the shortest reliable way to get the usual starting states.
5. **Known traps and flaky spots** — what gives false results, and how to tell.
6. **Useful queries and log locations** — ready to copy.
7. **What is already automated** — suites, what they cover, how to run or read them.

An empty section keeps its heading and a line `- nothing recorded yet`.

## What goes in

A line belongs here when all three are true:

- **Durable:** it will still be true next month. Not the state of a ticket, not who is on holiday, not "the stand is down today".
- **About testing this product:** not a build command (repo `CLAUDE.md`), not a personal setup detail (repo `CLAUDE.local.md`), not a rule of how to test in general (the `test-feature` references).
- **Not obvious from the product itself:** something you had to find out.

One fact, one line, current state only. No history ("used to be…"), no dates of discovery, no ticket keys as the subject of a line. When a fact changes, replace the line.

Size: keep a product file under about 120 lines. Past that, cut what the product now shows by itself, and move long procedures into a script under `tools/` with one pointer line here.

## Secrets never live here

This directory is tracked by git. No passwords, tokens, keys, session cookies, or personal data of real people.

- A credential is named by its variable: "admin password: `SHOP_STAGE_ADMIN_PASSWORD` in the root `.env`".
- Personal or machine-specific access notes go to the repo's `CLAUDE.local.md` (gitignored).
- Test accounts are named by login only, and only when the login is not a real person's address.
- Internal hostnames: fine when your workspace repo is private. In a public fork keep them in `CLAUDE.local.md` and point to it.

Found a secret in a product file: remove it, tell the user, and remind them that it stays in the git history until rotated.

## Writing

- The normal path is the `qa-retro` skill: it proposes lines after a run, the user approves, then the file is edited.
- On a direct request ("write down that the stage stand needs the VPN") edit the file at once, in the right section, and show the line.
- Never write during a run without one of these two. A run reads this file; the retro changes it.
- Never commit. The user reviews and commits.
