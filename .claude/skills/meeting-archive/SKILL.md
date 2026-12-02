---
name: meeting-archive
description: Archive a meeting and write its summary into `meetings/` at the workspace root. Input is either a video/audio recording (transcribed via OpenAI, speaker-diarized) or a ready transcript (Teams .docx export, .vtt, .txt/.md). Use whenever the user drops a recording or a transcript and asks for a summary, "summarize this meeting", "save the transcript", "archive the meeting", or asks what was said on some meeting.
---

# Meeting archive

Two folders at the workspace root. Their content is gitignored (company-internal); only the empty skeleton is tracked:

- `meetings/` — one summary per meeting (`.md`).
- `meetings/transcriptions/` — the full normalized transcript the summary was made from.

Same base name for both: `YYYY-MM-DD-<topic-slug>.md`, date = **the day the meeting took place**, slug = short English kebab-case (`2026-01-15-release-planning-sync.md`).

## Date

Priority: (1) date inside the transcript (Teams header "January 15, 2026", file name like `...-20260115_135847-...`), (2) the recording's creation metadata (`ffprobe -show_entries format_tags=creation_time`, or `mdls -name kMDItemContentCreationDate` on macOS), (3) file mtime. If only (3) was available, say so in the summary header ("date taken from the file, not from the recording").

## Workflow

1. **Get the transcript.**
   - Video/audio → `source tools/env.sh && uv run .claude/skills/meeting-archive/scripts/transcribe.py "<file>" -o TMP/meeting-archive` (needs `ffmpeg`, `uv`, `OPENAI_API_KEY`; add `-l <code>` to fix the language, `--limit <sec>` for a test run). The key lives in the workspace root `.env` (gitignored; template: `.env.example`) and is loaded by `source tools/env.sh` — if it is missing, stop and ask the user to set it. The result is `TMP/meeting-archive/<file-stem>.txt`, one line per utterance; speakers come out as `A:`, `B:` — rename to real names only if the user tells you who is who. Then normalize the `.txt` with the script below.
   - Ready transcript → normalize directly: `python3 -I .claude/skills/meeting-archive/scripts/clean_transcript.py "<src>" -o meetings/transcriptions/<name>.md --title "<title>" --date YYYY-MM-DD`. It strips Teams ids and entities, keeps speaker + timestamp per line.
   - The source file stays where the user put it; nothing else is copied into `meetings/`.
2. **Read the whole transcript** (it is in your context after step 1, or read the saved file). Transcripts are automatic: expect typos in names and terms, mis-heard product names; resolve them from context, flag what stays unclear.
3. **Write the summary** to `meetings/<name>.md`. Keep the headings below as they are; write the body in the user's language. Header, then content:

   ```markdown
   # <Title>

   - Date: YYYY-MM-DD
   - Participants: ...
   - Source: `meetings/transcriptions/<name>.md` (from <docx|video|vtt>, N min)

   ## Summary
   ## Decisions
   ## Q&A
   ## Next steps and open questions
   ```
   Lists over prose, bold key terms, names of decisions and owners where they were said. No invented facts: if the transcript is ambiguous, write "unclear from the recording".
4. **Report** to the user with the two paths and the summary itself. Do not touch any `CLAUDE.md`: if a meeting changes how a team works, propose the one-line addition and let the user approve it.

## Reading the archive

Only when the task needs it. Start with the summary; open the transcript only when the summary leaves something unclear — it is long and automatic, so names and terms may be mis-recognized. Always compare the meeting date with today: a decision from months ago may be outdated — say so and verify or mark it as questionable instead of applying it as current truth.
