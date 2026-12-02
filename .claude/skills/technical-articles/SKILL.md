---
name: technical-articles
description: Writing technical articles, blog posts and internal write-ups that explain a pattern, technique or lesson learned. Use when asked to write an article, a post, a retro write-up or a "how we did X" document.
license: MIT
---

# Technical Articles

## Core principles

The title should BE the takeaway, not the topic. "Write context to a file, not a prompt" beats "Context management in agent workflows".

Lead with a one-sentence TL;DR (bold the insight) and, where it helps, a blockquote with the core principle. A reader should get the point in five seconds.

Code speaks louder than prose. Show real examples from a real codebase, not `foo`/`bar`. If the code is self-explanatory, don't explain it.

ASCII diagrams for architecture or flow:

```
Conversation          Spec File           Subagent
    │                    │                   │
    │  write context     │                   │
    │───────────────────>│                   │
    │                    │   read file       │
    │                    │<──────────────────│
    │                    │   fresh context   │
    │                    │──────────────────>│
```

Tables for comparisons — they respect the reader's time:

| Instead of | Do this |
| --- | --- |
| Copy-pasting context | Write to a spec file |
| Re-explaining each prompt | Pass the filename |

## Constraints

At most one or two lists of each kind per article. If you need more, it wants to be prose or a table.

Headings sparingly. Not every paragraph earns one; let the content flow.

Bold for the TL;DR only. Never inside body text.

No rigid template. Some articles want problem/solution, others just show code and explain. Structure fits the content, never the reverse.

## What makes an article good

Real code from a real codebase. A diagram that clarifies something words wouldn't. One table carrying the key comparison. Tight prose explaining WHY, since the code already shows WHAT. Thirty to eighty lines for most pieces; longer only when the material demands it.

## What makes it bad

A section skeleton that doesn't fit the subject. Bullet lists throughout. Abstract `foo`/`bar` snippets. Over-explaining obvious code. Bold scattered through paragraphs. Marketing language.

## Narrative mode (rare)

Most "journey to an insight" pieces work better punchy. Use narrative only when the discovery process itself is the insight and can't be compressed. When it fits: concrete details ("750 lines", not "a large file"), direct statements over manufactured drama, build toward the insight instead of opening with it.
