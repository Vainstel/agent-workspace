# Doc skeletons

Copy the skeleton, delete every section you have no real content for, keep the order. `<>` marks a placeholder. Ceilings are from SKILL.md and are hard.

## Concept doc — `product.md` (≤120 lines)

Answers: what this product is, for whom, in what language, how it flows. It is the doc someone reads *first*; it never goes deep — it points.

```markdown
# <Product>

*Actualized: YYYY-MM-DD*

<Scope line: what this doc answers, and where the depth lives — "Product overview: the idea,
the domain, the main flows. Subsystem details live in docs/.">

## What it is

<3–5 lines. The product in plain words: what job it does and for whom. No adjectives,
no market positioning. A reader must be able to picture the thing after this section.>

## Users & jobs

| Actor | What they come to do |
|---|---|
| <role> | <the job, one line> |

## Domain

<The nouns the whole team and codebase use, with the one-line meaning that is NOT
obvious from the name. Skip anything self-explanatory. This section is the glossary
the rest of the docs and the code lean on — get the words right and the rest gets short.>

| Term | Meaning |
|---|---|
| <Term> | <one line> |

## Core flows

<The 2–4 flows that define the product. Numbered steps, ≤7 per flow, role-level —
no class names, no HTTP details. An ASCII diagram instead of prose when it fits.>

### <Flow name>
1. <step>
2. <step>

## Boundaries

<What the product deliberately does NOT do, and what it delegates to another system.
This is where scope creep in the docs and in the product both get stopped.>

## Where the details live

- <subject> → `docs/<aspect>.md`
- <subject> → `docs/<aspect>.md`
```

## Aspect doc — `docs/<aspect>.md` (≤150 lines)

Answers: how one subsystem/aspect works and what rules hold in it. One subject per file — if the title needs an "and", split it.

```markdown
# <Aspect>

*Actualized: YYYY-MM-DD*

<Scope line: "How refunds work. The subscription model — docs/subscriptions.md,
the Stripe integration — docs/stripe.md.">

## Model

<The entities and states this aspect works with, and how they relate. Table or a small
ASCII state diagram. Only what this doc needs — link to the glossary in product.md
instead of repeating definitions.>

## How it works

<The mechanism, in numbered steps or a diagram. Where a step is non-obvious, one line
of why. Point at the entry point in code (`path/File.kt:symbol`) instead of describing
its internals.>

## Rules & invariants

<Falsifiable statements only — things that are always true, or always forbidden.
These are the highest-value lines in the doc; an agent uses them to check its own work.>

- <rule>
- <rule>

## Edge cases & gotchas

<The traps: what surprises people, what looks like a bug and isn't, what breaks if
done in the wrong order. Concrete, one line each.>

## Pointers

- Code: `<path>` — <what's there>
- Config: `<file/system that owns the values>` — never the values themselves
- External: <dashboard/spec link>

## Not covered here

- <adjacent subject> → `<doc>`
```

## Decision record — `docs/decisions/NNN-<slug>.md` (≤60 lines)

Answers: why this way and not the other. **The one place history is allowed** — precisely so the other docs never need it.

Immutable once merged. A decision that stops holding is not edited: write a new record and mark the old one `Superseded by NNN`. The *current* behaviour it produced belongs in the aspect doc, not here.

```markdown
# NNN. <Decision, as a statement — "Renewals run through SQS, not cron">

*Decided: YYYY-MM-DD* · *Status: accepted | superseded by NNN*

## Context

<The situation and the constraint that forced a choice. 3–6 lines. No narrative of
who said what when.>

## Decision

<What we do, in 1–3 lines, imperative and concrete.>

## Why

<The reasoning that actually decided it — not a balanced survey.>

## Rejected

| Alternative | Why not |
|---|---|
| <option> | <the disqualifying reason> |

## Consequences

<What this costs us, what it now forces, what to watch. Including the unpleasant parts —
a record that lists only upsides is worthless six months later.>
```

## Placement

- `product.md` — repo root for a single-repo project; the product directory for a multi-repo product (next to its `CLAUDE.md`).
- `docs/` — aspect docs, flat. Nest only past ~10 files, and then by subject, not by doc type.
- `docs/decisions/` — records, zero-padded numbers, never renumbered.
- Workspace-level docs with no repo home (research, one-off reports) → `TMP/`, not `docs/`.
