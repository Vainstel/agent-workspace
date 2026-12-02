#!/usr/bin/env python3
"""Validate testplan.md and report.md of a QA run. Usage: check_docs.py <run-dir>"""
import os
import re
import sys

PLAN_META = ["Ticket", "MR", "Author", "Date", "Build under test"]
PLAN_HEAD = ["Feature under test", "Test environment", "Common preconditions"]
PLAN_TAIL = ["Out of scope", "Covered by automation", "Sources", "Open questions"]
REPORT_SECTIONS = ["Summary", "Feature under test", "Test environment", "Not covered", "Run details"]
RESULTS = ["PASS", "FAIL", "BLOCKED", "SKIPPED", "PASS-with-notes"]
VERDICTS = ["PASS", "FAIL", "PASS-with-notes", "BLOCKED"]
COUNT_LABELS = [
    ("Passed", "PASS"),
    ("Passed with notes", "PASS-with-notes"),
    ("Failed", "FAIL"),
    ("Blocked", "BLOCKED"),
    ("Skipped", "SKIPPED"),
]
DEFECT_FIELDS = ["Severity", "Priority", "Steps", "Expected", "Actual", "Scope", "Introduced by this change"]

TITLE_RE = re.compile(r"^# Test (Plan|Report) — (\S+) \((.+)\)\s*$")
CASE_RE = re.compile(r"^### (TC-\d{2,}) · (\S.*?)\s*$")
DEFECT_RE = re.compile(r"^#### Defect (D-\d+) · (\S.*?)\s*$")
FIELD_RE = re.compile(r"^- \*\*([A-Za-z][A-Za-z -]*):\*\*\s*(.*)$")
STEP_RE = re.compile(r"^\d+\.\s+(.*)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
EVIDENCE_RE = re.compile(r"\]\((evidence/[^)\s]+)\)")
AC_DEF_RE = re.compile(r"^\s*(?:[-*>]|\d+\.)\s+\**(AC-\d+)\b")
RESULT_WORD_RE = re.compile(r"\b(PASS|PASSED|FAIL|FAILED|BLOCKED|SKIPPED)\b")
RESULT_FIELD_RE = re.compile(r"\*\*(Result|Evidence|Actual|Verdict)[^*]*:\*\*")


class Case(object):
    def __init__(self, cid, title, line, section):
        self.id, self.title, self.line, self.section = cid, title, line, section
        self.fields, self.steps, self.defects, self.evidence = {}, [], [], []


class Defect(object):
    def __init__(self, did, title, line):
        self.id, self.title, self.line, self.fields = did, title, line, {}


class Doc(object):
    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8") as fh:
            self.lines = fh.read().splitlines()
        self.title = None
        self.meta = {}
        self.sections = []
        self.cases = []
        self.findings = []
        self.prose = []
        self._parse()

    def add(self, line, message):
        self.findings.append((line, message))

    def section(self, name):
        for sec in self.sections:
            if sec["name"] == name:
                return sec
        return None

    def section_text(self, name):
        sec = self.section(name)
        return "\n".join(self.lines[sec["start"]:sec["end"]]) if sec else ""

    def _parse(self):
        in_fence = False
        case = None
        defect = None
        for idx, raw in enumerate(self.lines):
            no = idx + 1
            if FENCE_RE.match(raw):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            self.prose.append((no, raw))
            if raw.startswith("# "):
                if self.title is None:
                    self.title = (no, TITLE_RE.match(raw))
                continue
            if raw.startswith("## "):
                if self.sections:
                    self.sections[-1]["end"] = idx
                self.sections.append({"name": raw[3:].strip(), "line": no, "start": idx + 1, "end": len(self.lines)})
                case = defect = None
                continue
            if raw.startswith("### "):
                defect = None
                match = CASE_RE.match(raw)
                if match and self.sections:
                    case = Case(match.group(1), match.group(2), no, self.sections[-1]["name"])
                    self.cases.append(case)
                else:
                    case = None
                    if raw.startswith("### TC"):
                        self.add(no, "malformed case heading, expected '### TC-<nn> · <title>'")
                continue
            if raw.startswith("#### ") and case is not None:
                match = DEFECT_RE.match(raw)
                if match:
                    defect = Defect(match.group(1), match.group(2), no)
                    case.defects.append(defect)
                elif raw.startswith("#### Defect"):
                    self.add(no, "malformed defect heading, expected '#### Defect D-<n> · <title>'")
                continue
            field = FIELD_RE.match(raw)
            if case is None:
                if field and not self.sections:
                    self.meta[field.group(1).strip()] = (field.group(2).strip(), no)
                continue
            for link in EVIDENCE_RE.findall(raw):
                case.evidence.append((link, no))
            if field:
                target = defect.fields if defect is not None else case.fields
                target[field.group(1).strip()] = (field.group(2).strip(), no)
            elif defect is None:
                step = STEP_RE.match(raw)
                if step:
                    case.steps.append((step.group(1), no))


def check_title(doc, kind):
    if doc.title is None:
        doc.add(1, "missing title '# Test %s — <run-id> (<feature summary>)'" % kind)
        return None
    line, match = doc.title
    if not match or match.group(1) != kind:
        doc.add(line, "title must be '# Test %s — <run-id> (<feature summary>)'" % kind)
        return None
    return match.group(2), match.group(3)


def check_steps(doc, case, required):
    if required and not case.steps:
        doc.add(case.line, "%s: no numbered steps" % case.id)
    for text, line in case.steps:
        parts = text.split("→")
        if len(parts) < 2 or not parts[0].strip() or not parts[-1].strip():
            doc.add(line, "%s: step must have the form 'action → result'" % case.id)


def check_unique_ids(doc):
    seen = {}
    for case in doc.cases:
        if case.id in seen:
            doc.add(case.line, "duplicate case id %s (first at line %d)" % (case.id, seen[case.id]))
        else:
            seen[case.id] = case.line


def read_context_acs(run_dir):
    path = os.path.join(run_dir, "context.md")
    if not os.path.isfile(path):
        return None
    found = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            match = AC_DEF_RE.match(raw)
            if match and match.group(1) not in found:
                found.append(match.group(1))
    return found


def check_plan(doc, run_dir):
    ident = check_title(doc, "Plan")
    for name in PLAN_META:
        if name not in doc.meta:
            doc.add(2, "missing meta line '- **%s:** …' under the title" % name)
    names = [sec["name"] for sec in doc.sections]
    for name in PLAN_HEAD + PLAN_TAIL:
        if name not in names:
            doc.add(1, "missing section '## %s'" % name)
    fixed = set(PLAN_HEAD + PLAN_TAIL)
    if not doc.cases:
        doc.add(1, "no test cases found ('### TC-<nn> · <title>')")
    check_unique_ids(doc)
    for case in doc.cases:
        if case.section in fixed:
            doc.add(case.line, "%s: cases belong in a concern section, not in '## %s'" % (case.id, case.section))
        priority = case.fields.get("Priority", ("", case.line))
        if priority[0] not in ("P1", "P2", "P3"):
            doc.add(priority[1], "%s: Priority must be P1, P2 or P3" % case.id)
        for name in ("Covers", "Tags", "Preconditions"):
            if not case.fields.get(name, ("", 0))[0]:
                doc.add(case.line, "%s: missing or empty field '- **%s:** …'" % (case.id, name))
        check_steps(doc, case, True)
    if doc.cases:
        first = doc.cases[0]
        tags = [t.strip() for t in first.fields.get("Tags", ("", 0))[0].split(",")]
        if "happy-path" not in tags:
            doc.add(first.line, "%s: the first case must be the happy path (tag 'happy-path')" % first.id)
    check_ac_coverage(doc, run_dir)
    check_no_results(doc)
    return ident


def check_ac_coverage(doc, run_dir):
    covered = {}
    for case in doc.cases:
        value, line = case.fields.get("Covers", ("", case.line))
        for token in [t.strip() for t in value.split(",") if t.strip()]:
            if re.match(r"^AC-\d+$", token):
                covered.setdefault(token, line)
            elif token != "regression":
                doc.add(line, "%s: Covers accepts AC-<n> or 'regression', got '%s'" % (case.id, token))
    quoted = set()
    for no, raw in doc.prose:
        quoted.update(re.findall(r"\*\*(AC-\d+):?\*\*", raw))
    for ac, line in sorted(covered.items()):
        if ac not in quoted:
            doc.add(line, "%s is cited but not quoted in the plan ('- **%s:** <text>')" % (ac, ac))
    context_acs = read_context_acs(run_dir)
    if context_acs is None:
        doc.add(1, "context.md not found next to the plan: acceptance criteria coverage cannot be checked")
        return
    out_of_scope = doc.section_text("Out of scope")
    for ac in context_acs:
        if ac not in covered and not re.search(r"\b%s\b" % re.escape(ac), out_of_scope):
            doc.add(1, "%s from context.md is neither covered by a case nor listed in 'Out of scope'" % ac)
    for ac, line in sorted(covered.items()):
        if ac not in context_acs:
            doc.add(line, "%s is cited but not defined in context.md" % ac)


def check_no_results(doc):
    for no, raw in doc.prose:
        text = re.sub(r"`[^`]*`", "", raw)
        if RESULT_FIELD_RE.search(text):
            doc.add(no, "the plan carries no results: remove the Result/Evidence/Actual/Verdict field")
        else:
            word = RESULT_WORD_RE.search(text)
            if word:
                doc.add(no, "the plan carries no results: remove the result word '%s'" % word.group(1))


def first_word(value):
    return re.split(r"[\s,;:—-]", value.strip(), maxsplit=1)[0]


def derive_verdict(cases, priorities):
    results = [c.fields.get("Result", ("", 0))[0] for c in cases]
    for case, result in zip(cases, results):
        if result == "FAIL" and priorities.get(case.id) == "P1":
            return "FAIL", "%s is a failed P1 case" % case.id
        for defect in case.defects:
            severity = first_word(defect.fields.get("Severity", ("", 0))[0])
            introduced = first_word(defect.fields.get("Introduced by this change", ("", 0))[0])
            if severity in ("S1", "S2") and introduced != "no":
                return "FAIL", "%s is %s and not marked as pre-existing" % (defect.id, severity)
    for case, result in zip(cases, results):
        if result == "BLOCKED" and priorities.get(case.id) == "P1":
            return "BLOCKED", "%s is a blocked P1 case" % case.id
    if not any(r in ("PASS", "PASS-with-notes", "FAIL") for r in results):
        return "BLOCKED", "no case was executed"
    for case, result in zip(cases, results):
        if result != "PASS":
            return "PASS-with-notes", "%s is %s" % (case.id, result or "without a result")
    return "PASS", "every case is PASS"


def check_defect(doc, case, defect, seen):
    if defect.id in seen:
        doc.add(defect.line, "duplicate defect id %s (first at line %d)" % (defect.id, seen[defect.id]))
    seen.setdefault(defect.id, defect.line)
    for name in DEFECT_FIELDS:
        if name not in defect.fields:
            doc.add(defect.line, "%s: missing field '- **%s:** …'" % (defect.id, name))
    allowed = {
        "Severity": ("S1", "S2", "S3", "S4"),
        "Priority": ("P1", "P2", "P3"),
        "Introduced by this change": ("yes", "no", "unknown"),
    }
    for name, values in allowed.items():
        if name in defect.fields and first_word(defect.fields[name][0]) not in values:
            doc.add(defect.fields[name][1], "%s: %s must start with one of %s" % (defect.id, name, ", ".join(values)))


def check_report(doc, plan, run_dir, plan_ident):
    ident = check_title(doc, "Report")
    if ident and plan_ident and ident != plan_ident:
        doc.add(doc.title[0], "run id and feature summary must match the plan title")
    verdict_sec = None
    for sec in doc.sections:
        if sec["name"].startswith("Verdict"):
            verdict_sec = sec
            break
    stated = None
    if verdict_sec is None:
        doc.add(1, "missing section '## Verdict: PASS | FAIL | PASS-with-notes | BLOCKED'")
    else:
        stated = verdict_sec["name"].partition(":")[2].strip()
        if stated not in VERDICTS:
            doc.add(verdict_sec["line"], "verdict must be one of %s" % ", ".join(VERDICTS))
            stated = None
        if not any(l.strip() for l in doc.lines[verdict_sec["start"]:verdict_sec["end"]]):
            doc.add(verdict_sec["line"], "the verdict needs a one-paragraph reason")
    names = [sec["name"] for sec in doc.sections]
    for name in REPORT_SECTIONS:
        if name not in names:
            doc.add(1, "missing section '## %s'" % name)
    check_unique_ids(doc)
    plan_cases = {}
    for case in plan.cases:
        plan_cases.setdefault(case.id, case)
    report_ids = set(c.id for c in doc.cases)
    for case in plan.cases:
        if case.id not in report_ids:
            doc.add(1, "%s from the plan is missing in the report (not run = SKIPPED with a reason)" % case.id)
    priorities = {}
    defect_ids = {}
    for case in doc.cases:
        planned = plan_cases.get(case.id)
        if planned is None:
            doc.add(case.line, "%s is not in the plan: add it to testplan.md first" % case.id)
        else:
            if planned.title != case.title:
                doc.add(case.line, "%s: title differs from the plan ('%s')" % (case.id, planned.title))
            if planned.section != case.section:
                doc.add(case.line, "%s: must stay in section '## %s' as in the plan" % (case.id, planned.section))
            plan_priority = planned.fields.get("Priority", ("", 0))[0]
            priorities[case.id] = plan_priority
            priority = case.fields.get("Priority")
            if priority is None or priority[0] != plan_priority:
                doc.add(case.line, "%s: Priority must be copied from the plan (%s)" % (case.id, plan_priority))
        check_case_result(doc, case, run_dir, defect_ids)
    check_summary(doc, defect_ids)
    if stated is not None and doc.cases:
        derived, why = derive_verdict(doc.cases, priorities)
        if derived != stated:
            doc.add(verdict_sec["line"], "stated verdict %s, derived verdict %s (%s)" % (stated, derived, why))


def check_case_result(doc, case, run_dir, defect_ids):
    result = case.fields.get("Result")
    if result is None:
        doc.add(case.line, "%s: missing '- **Result:** …'" % case.id)
        return
    value, line = result
    if value not in RESULTS:
        doc.add(line, "%s: Result must be one of %s" % (case.id, ", ".join(RESULTS)))
        return
    if value != "SKIPPED" and not case.evidence:
        doc.add(case.line, "%s: %s without an evidence link '[name](evidence/…)'" % (case.id, value))
    for link, link_line in case.evidence:
        if not os.path.isfile(os.path.join(run_dir, link)):
            doc.add(link_line, "%s: evidence file not found: %s" % (case.id, link))
    if value == "FAIL" and not case.defects:
        doc.add(case.line, "%s: FAIL without a '#### Defect D-<n> · <title>' block" % case.id)
    if value == "PASS-with-notes" and not case.fields.get("Notes", ("", 0))[0]:
        doc.add(case.line, "%s: PASS-with-notes needs '- **Notes:** …'" % case.id)
    if value in ("BLOCKED", "SKIPPED") and not case.fields.get("Reason", ("", 0))[0]:
        doc.add(case.line, "%s: %s needs '- **Reason:** …'" % (case.id, value))
    check_steps(doc, case, value in ("PASS", "PASS-with-notes", "FAIL"))
    for defect in case.defects:
        check_defect(doc, case, defect, defect_ids)


def check_summary(doc, defect_ids):
    sec = doc.section("Summary")
    if sec is None:
        return
    text = doc.section_text("Summary")
    actual = {}
    for case in doc.cases:
        value = case.fields.get("Result", ("", 0))[0]
        actual[value] = actual.get(value, 0) + 1
    for label, result in COUNT_LABELS:
        match = re.search(r"^- \*\*%s:\*\*\s*(\d+)\s*$" % re.escape(label), text, re.M)
        if not match:
            doc.add(sec["line"], "Summary: missing count line '- **%s:** <n>'" % label)
        elif int(match.group(1)) != actual.get(result, 0):
            doc.add(sec["line"], "Summary: %s says %s, the cases give %d" % (label, match.group(1), actual.get(result, 0)))
    for did in sorted(defect_ids):
        if not re.search(r"\b%s\b" % re.escape(did), text):
            doc.add(sec["line"], "Summary: defect %s is not listed" % did)


def main(argv):
    if len(argv) != 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    run_dir = argv[1]
    plan_path = os.path.join(run_dir, "testplan.md")
    report_path = os.path.join(run_dir, "report.md")
    if not os.path.isfile(plan_path):
        print("%s: not found" % plan_path)
        return 2
    plan = Doc(plan_path)
    plan_ident = check_plan(plan, run_dir)
    docs = [plan]
    if os.path.isfile(report_path):
        report = Doc(report_path)
        check_report(report, plan, run_dir, plan_ident)
        docs.append(report)
    total = 0
    for doc in docs:
        for line, message in sorted(set(doc.findings)):
            print("%s:%d: %s" % (doc.path, line, message))
            total += 1
    if total:
        print("%d finding(s)" % total)
        return 1
    print("OK: %s" % ", ".join("%s (%d cases)" % (os.path.basename(d.path), len(d.cases)) for d in docs))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
