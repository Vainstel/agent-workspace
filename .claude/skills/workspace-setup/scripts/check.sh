#!/usr/bin/env bash
# Usage: check.sh [--role qa|dev|devops] — reports what this machine and workspace still miss. Read-only.
set -u
role="all"
[ "${1:-}" = "--role" ] && role="${2:-all}"
ws="$(cd "$(dirname "$0")/../../../.." && pwd)"
missing=0; warn=0

ok()   { printf 'OK       %s\n' "$1"; }
miss() { printf 'MISSING  %s — %s\n' "$1" "$2"; missing=$((missing+1)); }
note() { printf 'WARN     %s — %s\n' "$1" "$2"; warn=$((warn+1)); }

need() { if command -v "$1" >/dev/null 2>&1; then ok "$1"; else miss "$1" "$2"; fi; }
nice() { if command -v "$1" >/dev/null 2>&1; then ok "$1"; else note "$1" "$2"; fi; }

echo "== Programs"
need git "install Git"
need python3 "install Python 3.9+ (QA report checker and renderer, flow visualizer)"
need node "install Node.js LTS (the playwright and gitlab MCP servers start with npx)"
need npx "comes with Node.js"
need claude "install Claude Code"
nice docker "install Docker Desktop if you use local stands, databases or the docker MCP gateway"
nice uv "install uv if you use the meeting-archive skill for recordings"
nice ffmpeg "install ffmpeg if you use the meeting-archive skill for recordings"

echo "== Secrets file"
if [ ! -f "$ws/.env" ]; then
  miss ".env" "copy .env.example to .env and fill in the values you need"
else
  ok ".env exists"
  # names only: a value is never printed
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in ''|\#*) continue;; esac
    key="${line%%=*}"; val="${line#*=}"
    case "$val" in
      ''|'<'*'>') note "$key" "still a placeholder in .env (fine if you do not use what needs it)";;
      *) if [ -z "$(printenv "$key" 2>/dev/null)" ]; then
           note "$key" "set in .env but not loaded in this shell: add 'source $ws/tools/env.sh' to your shell profile and restart the terminal"
         else ok "$key is loaded"; fi;;
    esac
  done < "$ws/.env"
fi
if git -C "$ws" check-ignore -q .env 2>/dev/null; then ok ".env is gitignored"; else miss ".env ignore rule" "add .env to .gitignore before any commit"; fi

echo "== MCP config"
if [ -f "$ws/.mcp.json" ]; then
  out="$(python3 - "$ws/.mcp.json" <<'PY'
import json, os, re, sys
try:
    servers = json.load(open(sys.argv[1], encoding="utf-8")).get("mcpServers", {})
except Exception as e:
    print("MISSING  .mcp.json — not valid JSON: %s" % e); sys.exit(0)
print("OK       .mcp.json lists: %s" % (", ".join(sorted(servers)) or "nothing"))
for name, cfg in sorted(servers.items()):
    for var in sorted(set(re.findall(r"\$\{(\w+)\}", json.dumps(cfg)))):
        if not os.environ.get(var):
            print("WARN     MCP %s — needs %s, which is not loaded (fill it in .env, or remove the server)" % (name, var))
PY
)"
  echo "$out"
  warn=$((warn + $(echo "$out" | grep -c '^WARN')))
  missing=$((missing + $(echo "$out" | grep -c '^MISSING')))
else
  miss ".mcp.json" "restore it from the template"
fi
echo "         Whether a server is connected and authorized is visible only inside Claude Code: /mcp"

echo "== Workspace"
if grep -q '^initialized: *null' "$ws/.workspace-meta.yml" 2>/dev/null; then
  note "workspace not initialized" "run /init_workspace_manager to add your org, products and repos"
else ok "workspace initialized"; fi
orgs=0
for d in "$ws"/*/; do
  n="$(basename "$d")"
  case "$n" in TMP|archive|meetings|tools|workflow|org_1|org_2|private) continue;; esac
  [ -f "$d/CLAUDE.md" ] && orgs=$((orgs+1))
done
if [ "$orgs" -gt 0 ]; then ok "$orgs org(s) with CLAUDE.md"; else note "no org yet" "only the mock skeletons and private/ exist"; fi

if [ "$role" = "qa" ] || [ "$role" = "all" ]; then
  echo "== QA"
  notes=0
  for f in "$ws"/.claude/skills/qa-knowledge/products/*.md; do
    [ -f "$f" ] || continue
    [ "$(basename "$f")" = "_template.md" ] || notes=$((notes+1))
  done
  if [ "$notes" -gt 0 ]; then ok "$notes product note file(s) in qa-knowledge"
  else note "qa-knowledge is empty" "copy products/_template.md to products/<product>.md and describe environments, build check and test data"; fi
  if python3 "$ws/.claude/skills/qa-report/scripts/check_docs.py" "$ws/.claude/skills/qa-report/references/samples" >/dev/null 2>&1; then
    ok "QA report checker runs on the sample"
  else miss "QA report checker" "python3 .claude/skills/qa-report/scripts/check_docs.py fails on the bundled sample"; fi
  echo "         A QA run also needs these MCP servers connected: a browser (playwright), the issue tracker, the git hosting."
fi

echo
echo "Result: $missing missing, $warn warning(s)."
[ "$missing" -eq 0 ]
