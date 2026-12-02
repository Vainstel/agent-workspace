#!/usr/bin/env bash
# Hint generator for the project-docs cut pass. Flags likely bloat; never rewrites.
# Usage: doc-lint.sh <file.md> [concept|aspect|decision]
set -uo pipefail

file=${1:-}
shape=${2:-aspect}

if [[ -z $file || ! -f $file ]]; then
  echo "usage: doc-lint.sh <file.md> [concept|aspect|decision]" >&2
  exit 2
fi

case $shape in
  concept)  limit=120 ;;
  aspect)   limit=150 ;;
  decision) limit=60  ;;
  *) echo "unknown shape: $shape (concept|aspect|decision)" >&2; exit 2 ;;
esac

issues=0
flag() { printf '%s\n' "$1"; issues=$((issues + 1)); }

lines=$(wc -l <"$file" | tr -d ' ')
[[ $lines -gt $limit ]] && flag "SIZE     $lines lines > $limit for '$shape' — split by subject, don't compress"

head -6 "$file" | grep -qE '^\*(Actualized|Decided): [0-9]{4}-[0-9]{2}-[0-9]{2}' \
  || flag "STAMP    no '*Actualized: YYYY-MM-DD*' in the first 6 lines"

# Scope line: prose between the stamp and the first H2.
awk '/^## /{exit} /^[^#*|>[:space:]-]/{n++} END{exit !(n>0)}' "$file" \
  || flag "SCOPE    no scope line between the stamp and the first section"

grep -nEi '(previously|originally|used to be|historically|as of |we (recently|now) |migrated from|legacy behaviou?r|will be (added|implemented)|in the future|is planned|deprecated since)' "$file" \
  | while IFS= read -r l; do echo "HISTORY  $l"; done | grep . && issues=$((issues + 1))

grep -nEi '(TODO|TBD|FIXME|WIP|\?\?\?)' "$file" \
  | while IFS= read -r l; do echo "META     $l"; done | grep . && issues=$((issues + 1))

grep -nEi '(robust|seamless|cutting.edge|state of the art|best.in.class|highly (scalable|reliable|performant)|leverag(e|ing)|flexibl[ey]|modern)' "$file" \
  | while IFS= read -r l; do echo "FLUFF    $l"; done | grep . && issues=$((issues + 1))

grep -nEi '^\s*(the following|this (document|doc|page) (describes|covers|explains))' "$file" \
  | while IFS= read -r l; do echo "META     $l — drop self-description, keep the scope line"; done | grep . && issues=$((issues + 1))

dupes=$(grep -E '^#{2,4} ' "$file" | sort | uniq -d)
[[ -n $dupes ]] && flag "DUPE     repeated headings:"$'\n'"$dupes"

# Paragraphs longer than 5 non-empty prose lines (skips lists, tables, code fences).
awk '
  /^```/ { infence = !infence; next } infence { next }
  /^[[:space:]]*([-*|>#0-9]|$)/ { if (run > 5) print "WALL     lines " start "-" NR-1 ": " run " prose lines — bullets or split"; run = 0; next }
  { if (run == 0) start = NR; run++ }
  END { if (run > 5) print "WALL     lines " start "-" NR ": " run " prose lines — bullets or split" }
' "$file" | grep . && issues=$((issues + 1))

if [[ $issues -eq 0 ]]; then
  echo "clean ($lines/$limit lines) — still do the human cut pass"
fi
exit 0
