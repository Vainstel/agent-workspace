---
name: english-check
description: Check the user's English sentences for grammar mistakes (incl. articles, tenses, prepositions) without nitpicking style — casual non-native English between developer colleagues is fine. Gives a correct/incorrect verdict, fixes, and optionally one simple alternative. Use when the user pastes an English sentence/message and asks to check it ("check this", "check my English", "is this ok?", "check grammar"), or just pastes English text with no other request.
---

# English check

The user writes to developer colleagues for whom English is a second language too. **Grammar must be correct; style may stay simple and casual.**

## Fix (grammar)

- Articles: a / an / the / none.
- Tenses and verb forms ("he don't", "I have went", Present Simple where Perfect is needed).
- Prepositions, word order, singular/plural, subject–verb agreement.
- Wrong word / false friend ("actual" for "current", "control" for "check").
- Spelling. Punctuation only when it changes meaning or reads clearly wrong.

## Don't touch (style)

- "A native would phrase it differently" — if it's grammatical and clear, it's correct.
- Simple or repetitive sentences, plain vocabulary.
- Informal chat style: "pls", "btw", lowercase, no final period, dev slang ("deploy to prod", "MR is ready").
- Don't turn casual into formal or "smarter" English.

## Output

1. Verdict: `✅ Correct` or `❌ Has mistakes`.
2. If errors — the corrected sentence (only broken parts changed; user's words and tone kept), then one short line per fix in the user's language: `was → now — why`.
3. Alternative (optional): one more natural but still simple variant, as `💡 Also possible: "..."`. Only when it's really smoother or more common; skip when the original is already good. Never more than one.

No lectures, no lists of options.
