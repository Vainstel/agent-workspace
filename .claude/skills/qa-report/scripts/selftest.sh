#!/usr/bin/env bash
# Self-test of check_docs.py and render.py on the sample run. Usage: selftest.sh
set -u
here="$(cd "$(dirname "$0")" && pwd)"
sample="$here/../references/samples"
py="${PYTHON:-python3}"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
fails=0

fresh() { rm -rf "$tmp/run"; cp -R "$sample" "$tmp/run"; }
edit() { "$py" - "$tmp/run/$1" "$2" "$3" <<'PY'
import sys
path, old, new = sys.argv[1:4]
text = open(path, encoding="utf-8").read()
if old not in text:
    sys.exit("selftest: pattern not found in %s: %s" % (path, old))
open(path, "w", encoding="utf-8").write(text.replace(old, new, 1))
PY
}
expect() {
  out="$("$py" "$here/check_docs.py" "$tmp/run" 2>&1)"; code=$?
  if [ "$code" -eq 1 ] && printf '%s\n' "$out" | grep -qF -- "$2"; then
    echo "ok    $1"
  else
    echo "FAIL  $1 (exit $code, wanted a finding with: $2)"; printf '%s\n' "$out" | sed 's/^/      /'; fails=$((fails + 1))
  fi
}

fresh
if "$py" "$here/check_docs.py" "$tmp/run" >/dev/null 2>&1; then echo "ok    clean sample passes"; else echo "FAIL  clean sample must pass"; fails=$((fails + 1)); fi

fresh; edit report.md "- **Result:** PASS
- **Evidence:** [HTTP exchange](evidence/TC-03-1.txt)" "- **Evidence:** [HTTP exchange](evidence/TC-03-1.txt)"
expect "missing Result" "TC-03: missing '- **Result:**"

fresh; edit report.md "## Verdict: FAIL" "## Verdict: PASS-with-notes"
expect "wrong run verdict" "stated verdict PASS-with-notes, derived verdict FAIL"

fresh; rm "$tmp/run/evidence/TC-04-1.txt"
expect "missing evidence file" "TC-04: evidence file not found: evidence/TC-04-1.txt"

fresh; edit testplan.md "### TC-05 ·" "### TC-04 ·"
expect "duplicate case id" "duplicate case id TC-04"

fresh; edit testplan.md "- **Covers:** AC-5" "- **Covers:** regression"
expect "uncovered acceptance criterion" "AC-5 from context.md is neither covered"

fresh; edit report.md "#### Defect D-1 ·" "Defect D-1 ·"
expect "FAIL without a defect block" "TC-06: FAIL without a"

fresh; edit testplan.md "1. \`DELETE /api/cart/{id}/promo\` → 200" "1. \`DELETE /api/cart/{id}/promo\` returns 200"
expect "step without an expected result" "TC-03: step must have the form"

fresh; edit testplan.md "- **Tags:** boundary, api" "- **Tags:** boundary, api
- **Result:** PASS"
expect "result inside the plan" "the plan carries no results"

fresh
if "$py" "$here/render.py" "$tmp/run" >/dev/null 2>&1 \
  && grep -q 'data:image/png;base64,' "$tmp/run/report.html" \
  && ! grep -qE '(src|href)="https?://' "$tmp/run/report.html" \
  && cmp -s "$tmp/run/report.html" "$sample/report.html" && cmp -s "$tmp/run/testplan.html" "$sample/testplan.html"; then
  echo "ok    render: image embedded, no external resources, committed sample HTML is current"
else
  echo "FAIL  render (broken output, or the sample HTML is stale: render the samples again)"; fails=$((fails + 1))
fi

if [ "$fails" -ne 0 ]; then echo "$fails self-test(s) failed"; exit 1; fi
echo "all self-tests passed"
