# tools

*Actualized: 2026-12-02*

Small standalone scripts useful to the user or to agents — utilities that don't belong to any product. Examples of what lives here: a query runner for a data warehouse, one-off admin helpers, environment switchers.

Rules:
- One subdirectory (or single file) per tool, with a one-line usage comment at the top of each script.
- No credentials in scripts: read them from the root `.env` (gitignored) through environment variables.
- Agents: check here before writing a new helper — it may already exist.

## Tools here

- `env.sh` — loads the root `.env` into the shell: add `source <workspace>/tools/env.sh` to your shell profile. On macOS `tools/env.sh --launchctl` pushes the same variables into launchd for GUI apps. `.mcp.json` and the skills refer to these variables as `${VAR}`, never as literals. Start from `.env.example`.
- `flow-visualizer/` — swimlane flow diagram plus an HTML page of request/response examples from one YAML model (`render.sh <flow.yaml> [--open] [--browser]`; format in `MODEL.md`, sample in `examples/`); driven by the `flow-visualizer` agent. Needs Python 3 with PyYAML and draw.io Desktop (set `DRAWIO=<binary>` outside macOS).
