---
name: spec-writing
description: Write a technical specification that gives an implementer (human or agent) enough context to build a feature autonomously — motivation, documented research, design decisions with rationale, phased plan, edge cases and open questions. Use when planning a feature, recording an architecture decision, or turning business requirements into an implementation guide.
license: MIT
---

# Writing a specification

A spec gives the implementer the context to build a feature on their own. The goal is NOT to describe everything exhaustively — it's to supply enough starting context that they can research the rest and make informed decisions.

**A good spec is a launching pad, not a script.**

## Philosophy

- **Context, not instructions.** Give the why and the what; let the implementer work out the how.
- **Research, not conclusions.** Show what was explored, what exists, what doesn't.
- **Leave questions open.** The Open Questions section is a feature.
- **Enable autonomy.** An implementer reading this should be able to verify your findings and extend them.

Too prescriptive and the implementer follows it blindly, including your mistakes. Too vague and they flounder. The sweet spot: enough context to start, enough openness to own the result.

## Where it lives

If the user asks to store the spec and gives no location, put it under `TMP/` (or the repo's own docs directory when working inside a repo that has one). When a spec grows past a single file, give it a directory named `YYYYMMDD-<problem>` and number the files `001-*`, `002-*` by purpose — research notes, the spec itself, follow-ups.

Check first whether a spec for the same problem already exists. Same problem plus a minor change → update it. Genuinely new problem → new document.

## Structure

Not every spec needs every section. A small feature may skip Research Findings; a migration may be mostly Edge Cases. Use judgment.

### Header

```markdown
# <Feature name>

**Date**: YYYY-MM-DD
**Status**: Draft | In Progress | Implemented
**Author**: <name>
```

### Overview

One paragraph, maximum. What the feature does and what it enables. Be specific about the capability; don't sell it.

### Motivation

Structure as Current State → Problems → Desired State. Show the current state with **real code or configuration**, not a prose description of it. Number the problems so they can be referenced later.

### Research findings

This is where specs earn their keep. Document what you FOUND, not what you assumed:

- what comparable systems or libraries do, in a comparison table;
- what you searched for and did **not** find ("no established pattern exists" is a finding);
- links to the docs and code you actually consulted.

Close with the key finding and its implication for your design.

### Design decisions

A table, so each choice stays traceable:

| Decision | Choice | Rationale |
| --- | --- | --- |
| <decision point> | <what you chose> | <why this over the alternatives> |
| <decision point> | Deferred | <why it's out of scope for now> |

Every row needs a rationale. "Deferred" is a legitimate choice when you say why.

### Architecture

Diagrams over prose. ASCII boxes for structure, numbered steps for flows. If a paragraph is describing what a picture would show, draw the picture.

### Implementation plan

Phased, with checkboxes. Phase 1 detailed and atomic; later phases coarser — the implementer will break them down as they learn.

```markdown
### Phase 1: <name>
- [ ] **1.1** <specific, atomic task>
- [ ] **1.2** <specific, atomic task>

### Phase 2: <name>
- [ ] **2.1** <higher-level task the implementer will decompose>
```

### Edge cases

Scenarios that break the happy-path assumptions. Each one: initial condition → what happens → expected outcome (or a pointer to Open Questions).

### Open questions

This section tells the implementer "you decide". Give your recommendation, but don't close the question:

```markdown
1. **<unresolved design question>**
   - Options: (a) …, (b) …, (c) …
   - **Recommendation**: <your suggestion and why — explicitly still open>
```

### Success criteria

Checkboxes for verifiable outcomes. How do we know this is done?

### References

Files that will be touched or that hold the pattern to follow, each with one line on why it's relevant.

## Good vs bad

Good: research is documented rather than merely concluded; every decision carries a rationale; questions are left open; current state is shown as code; architecture is visual; phases are trackable.

Bad: reads like a tutorial with no room for judgment; "we'll use X" with no alternatives explored; every question closed; abstract "the system will handle Y"; a wall of prose with no table, diagram or structure.

## Checklist

```markdown
- [ ] Header (date, status, author)
- [ ] Overview — 1–2 sentences
- [ ] Motivation — current state (with code), numbered problems, desired state
- [ ] Research findings — comparison table, key finding, implication
- [ ] Design decisions — table with rationale
- [ ] Architecture — diagrams
- [ ] Implementation plan — phased checkboxes
- [ ] Edge cases
- [ ] Open questions — with recommendations
- [ ] Success criteria
- [ ] References
```
