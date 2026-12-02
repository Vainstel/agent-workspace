#!/bin/sh
# Loads workspace .env into the shell (`source tools/env.sh`) or into launchd for all GUI apps (`tools/env.sh --launchctl`).
_src="$0"; [ -n "$ZSH_VERSION" ] && _src="${(%):-%x}"
case "$_src" in */env.sh) _ws="$(cd "$(dirname "$_src")/.." && pwd)";; *) _ws="$HOME/agent-workspace";; esac
_env="$_ws/.env"
if [ ! -f "$_env" ]; then echo "no $_env" >&2; return 1 2>/dev/null || exit 1; fi
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in ''|\#*) continue;; esac
  key="${line%%=*}"; val="${line#*=}"
  if [ "$1" = "--launchctl" ]; then launchctl setenv "$key" "$val"; echo "launchctl setenv $key"; else export "$key=$val"; fi
done < "$_env"
unset _src _ws _env key val line
