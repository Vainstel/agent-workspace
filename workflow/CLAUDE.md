# workflow

Brief notes that carry a task across sessions. Keep them short: this is a log, not documentation.

- `task/<TICKET>/progress_log.md` — where the task stands: what is done, what is next, and the decisions taken on the way (one line each, with the reason). Create the directory and the file when a ticket has none; update them as the work moves. Related drafts live in the same directory (see the `TASK-123` example).
- `notes/` — the user's own notes. Open a file there only when the user points to it.

Rules for agents:

- Read `progress_log.md` of the ticket you work on, and use the ticket key to find logs of related past work, for example during a review.
- An entry records what was true when written. Before relying on it, confirm it against the current code, or the relevant commits; in the main session give that research to a subagent.
- Everything here except the skeleton is gitignored: it is personal.
