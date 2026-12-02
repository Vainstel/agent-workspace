---
name: project-docs
description: How to write and maintain project documentation that stays small, current and non-duplicated — the product/business-idea doc, deep-dive docs on a single aspect (billing model, auth flow, domain), and deciding what belongs in CLAUDE.md instead. Fixed skeletons, per-doc size budgets, a no-history rule and a mechanical cut pass. Use when asked to write, restructure or trim any project doc ("describe the project", "write a product doc", "write a doc about X", "split this across the docs"), or when a doc has grown into a wall of text, repeats itself or reads like a changelog. For the per-level structure of CLAUDE.md files use claudemd-author.
license: MIT
---

# Project documentation

Docs here are read by agents and by the team, both under a token/attention budget. So the unit of quality is not completeness — it's **signal per line**. Two rules produce most of the value:

> **One fact, one home.** Every fact lives in exactly one doc; everywhere else links to it.
> **Current state only.** A doc describes how things *are*, never how they became that way.

## Step 1 — route the fact, don't just write it

Before writing anything, decide where each fact belongs. Most bloat is misplacement, not verbosity.

| The fact is… | Home |
|---|---|
| Derivable from the code in under a minute (signatures, structure, obvious flow) | **Nowhere.** Skip it. |
| An operating rule for anyone working in this repo/product (conventions, build, gotchas) | **CLAUDE.md** at the right level → `claudemd-author` |
| Personal, machine-specific setup | **CLAUDE.local.md** → `claudemd-author` |
| What the product is, for whom, the domain language, the main flows | **Concept doc** (`product.md`) — below |
| One subsystem or aspect in depth (billing model, auth, event contract, pricing rules) | **Aspect doc** (`docs/<aspect>.md`) — below |
| Why an approach was chosen, what was rejected | **Decision record** — below (the only place history is allowed) |
| Status, progress, what changed, what's blocked | **Not a doc.** → the ticket's progress log (`workflow/task/<TICKET>/progress_log.md`) or the tracker, never a project doc |
| What a ticket must deliver / how it will be tested | **Not a doc.** → the ticket itself, or a spec → `spec-writing` |

If a fact already lives somewhere, do **not** restate it — link (`see docs/billing.md#refunds`). Duplication is what makes docs rot: two copies drift, and neither is trustworthy afterwards.

CLAUDE.md vs a doc, when it's close: CLAUDE.md answers *"how do I work here"* and is loaded into every session, so it pays a permanent context cost — keep it a short index of durable rules. A doc answers *"how does this thing work"*, is read on demand, and is where the depth goes. When CLAUDE.md starts explaining a subsystem, extract the subsystem into a doc and leave one pointer line.

## Step 2 — pick the shape and its budget

Three shapes, fixed skeletons, hard ceilings. Read `references/templates.md` for the full skeletons before writing.

| Shape | File | Answers | Ceiling |
|---|---|---|---|
| **Concept** | `product.md` (or `docs/overview.md`) | What this is, for whom, in what language, how it flows | **120 lines** |
| **Aspect** | `docs/<aspect>.md` | How this one part works, and its rules | **150 lines** |
| **Decision** | `docs/decisions/NNN-<slug>.md` | Why this way and not the other | **60 lines** |

Ceilings are hard: over the limit means the doc has more than one subject — split it, don't shrink the font. Most docs should land well under. A short doc that is true beats a thorough one nobody trusts.

Every doc opens with an H1, the stamp `*Actualized: YYYY-MM-DD*`, and a **scope line**: one sentence saying what this doc answers and where the neighbouring subjects live. The scope line is what keeps the next writer from dumping unrelated material in.

## Step 3 — write to the invariants

**Present tense, no history.** No changelogs, no "it used to be X, now it is Y", no "recently migrated", no "will be added in Q3", no migration notes once the migration is done. If the old behaviour still matters, it's not history — describe the current rule that covers it. Delete stale content outright; git remembers.

**Falsifiable over flattering.** "Refunds are proportional and issued within the current period only" is checkable. "Refunds are handled robustly" is noise. If a sentence can't be wrong, cut it.

**Nouns before prose.** Domain objects and states go in a table or a glossary list; flows go in numbered steps or a small ASCII diagram; rules go in short bullets. Reserve paragraphs for the *why* — that's the one thing tables can't carry.

**Point at code, don't transcribe it.** One pointer (`payments/RefundService.kt:calculate`) beats a paragraph that goes stale on the next refactor. Never paste code that exists in the repo; paste only contracts that don't (an external payload, a wire format).

**No volatile values.** Schedules, limits, feature flags, prices, credentials — name the config file or system that owns them, never the value.

**No meta.** No "this document describes…", no owners, no TODO/TBD, no status badges, no philosophy or mission sections.

**Say what's out of scope.** A closing "Not covered here" with links prevents the doc from growing tentacles into subjects that already have homes.

## Step 4 — the cut pass (mandatory)

Never ship the first draft. Run the linter, then the human pass:

```bash
.claude/skills/project-docs/scripts/doc-lint.sh <file.md> [concept|aspect|decision]
```

It flags: over-budget length, missing stamp/scope line, history and hedging markers, TODOs, duplicate headings, wall-of-text paragraphs. It is a hint generator, not an authority — a flagged line may be fine; an unflagged doc may still be bloated.

Then read the draft once against these, cutting as you go:

- Any sentence that restates the heading it sits under.
- Any adjective doing the work of a fact ("robust", "flexible", "modern", "seamless").
- Any list item that repeats a neighbour with different words.
- Any explanation an agent gets free from the code.
- Any paragraph over ~5 lines — split it or turn it into bullets.
- Any fact that also appears in another doc — keep the better home, link from the other.

Target: the cut pass removes 20–40% of a first draft. If it removed nothing, you didn't do it.

## Anti-patterns, with the fix

```
✗ "Originally subscriptions renewed once a month, but after TASK-123
   we moved to flexible periods, and now the period is set in the term."
✓ "The renewal period is set in `term.period`."

✗ "The service is designed to be highly scalable and reliable,
   leveraging a modern event-driven architecture."
✓ "Renewals run off the `billing.renewal` SQS queue; a failed attempt
   is retried 3× with backoff, then parked in the DLQ."

✗ A 40-line section re-describing the class hierarchy of `checkout/`.
✓ "Entry point: `checkout/CheckoutController.kt`. Flow: cart → quote → order."

✗ product.md explaining the refund formula in detail.
✓ product.md: "Refunds are proportional — see docs/billing.md#refunds."
```

## Maintaining an existing doc

Editing beats rewriting: keep what's still true, surgically delete what isn't, add what's now missing — same discipline as `claudemd-actualize`. Verify every claim the doc makes (a named file, flag or rule is a claim it exists — grep it) before preserving it. Bump the stamp only when you actually reconciled the doc with reality, not on a typo fix. If the doc has drifted past its ceiling, the fix is a split along subject lines, never a compression of everything into denser prose.

## Process

1. Route each fact (Step 1). Say out loud which ones you're dropping.
2. Read the neighbours — CLAUDE.md on the path, existing docs in `docs/` — so you know what's already covered.
3. Verify against the code/repo (and the org's wiki/chat via MCP if it has them). Don't transcribe unverified external docs.
4. Pick the shape, copy the skeleton from `references/templates.md`, fill only the sections you have real content for.
5. Run the cut pass (Step 4).
6. Stamp with today's date; add links from and to the neighbouring docs.
7. Ripple: if the new doc absorbed material from CLAUDE.md or another doc, delete it there and leave one link.
