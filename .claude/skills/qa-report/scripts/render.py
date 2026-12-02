#!/usr/bin/env python3
"""Render testplan.md and report.md of a QA run to self-contained HTML. Usage: render.py <run-dir>"""
import base64
import html
import os
import re
import sys

IMAGE_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp"}
MAX_EMBED_BYTES = 5 * 1024 * 1024
CASE_RE = re.compile(r"^### (TC-\d{2,}) · (\S.*?)\s*$")
FENCE_RE = re.compile(r"^(\s*)(```|~~~)\s*(.*)$")
ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
RULE_RE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
RESULT_CLASS = {"PASS": "pass", "FAIL": "fail", "BLOCKED": "blocked", "SKIPPED": "skipped", "PASS-with-notes": "notes"}

CSS = """
:root{--bg:#f6f7f9;--card:#fff;--text:#1c2330;--muted:#5d6878;--line:#dde1e7;--code:#eef0f4;--link:#1d5fc4;
--pass:#1a7f4b;--pass-bg:#e3f4ea;--fail:#b3261e;--fail-bg:#fbe6e4;--notes:#8a5a00;--notes-bg:#fbf0d3;
--blocked:#6b3fa0;--blocked-bg:#eee6f8;--skipped:#5d6878;--skipped-bg:#e9ecf0}
@media (prefers-color-scheme:dark){:root{--bg:#14171c;--card:#1c2027;--text:#e4e7ec;--muted:#9aa4b2;--line:#2e343e;
--code:#262b34;--link:#7fb0ff;--pass:#6fd39b;--pass-bg:#173626;--fail:#ff8f86;--fail-bg:#40201d;--notes:#f0c060;
--notes-bg:#3a2f12;--blocked:#c4a2f0;--blocked-bg:#2c2140;--skipped:#9aa4b2;--skipped-bg:#272c35}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:24px;line-height:1.25;margin:0 0 12px}
h2{font-size:19px;margin:32px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{font-size:16px;margin:20px 0 8px}h4{font-size:15px;margin:16px 0 6px}h5,h6{font-size:14px;margin:14px 0 6px}
p{margin:8px 0}ul,ol{margin:6px 0;padding-left:24px}li{margin:3px 0}
a{color:var(--link)}
code{background:var(--code);padding:1px 5px;border-radius:4px;font:13px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
pre{background:var(--code);padding:12px;border-radius:6px;overflow-x:auto}pre code{background:none;padding:0}
blockquote{margin:8px 0;padding:2px 12px;border-left:3px solid var(--line);color:var(--muted)}
hr{border:0;border-top:1px solid var(--line);margin:20px 0}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;margin:10px 0}
th,td{border:1px solid var(--line);padding:5px 10px;text-align:left;vertical-align:top}th{background:var(--code)}
img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:4px}
.shot{display:inline-block;margin:6px 8px 2px 0;vertical-align:top;font-size:12px;color:var(--muted)}
.shot img{display:block;margin-bottom:2px}
.missing{color:var(--fail);font-style:italic}
nav{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 16px;margin:16px 0}
nav ul{list-style:none;padding-left:0;margin:4px 0}nav ul ul{padding-left:18px;font-size:13px}
nav .tools{float:right;font-size:13px}nav button{font:inherit;color:var(--link);background:none;border:0;cursor:pointer;padding:0 0 0 10px}
.banner{border-radius:8px;padding:14px 18px;margin:16px 0;border:1px solid currentColor}
.banner h2{margin:0 0 4px;padding:0;border:0;font-size:21px;color:inherit}.banner p{color:var(--text)}
.badge{display:inline-block;font-size:12px;font-weight:600;padding:1px 8px;border-radius:10px;margin-left:6px;white-space:nowrap}
.pass{color:var(--pass);background:var(--pass-bg)}.fail{color:var(--fail);background:var(--fail-bg)}
.notes{color:var(--notes);background:var(--notes-bg)}.blocked{color:var(--blocked);background:var(--blocked-bg)}
.skipped,.prio{color:var(--skipped);background:var(--skipped-bg)}
.counter{font-size:13px;font-weight:600;padding:1px 8px;border-radius:10px;margin-left:8px;vertical-align:middle}
details.case{background:var(--card);border:1px solid var(--line);border-radius:8px;margin:10px 0;padding:0 14px}
details.case[open]{padding-bottom:10px}
details.case>summary{cursor:pointer;padding:10px 0;font-weight:600}
details.case.r-fail{border-left:4px solid var(--fail)}details.case.r-blocked{border-left:4px solid var(--blocked)}
details.case.r-notes{border-left:4px solid var(--notes)}details.case.r-pass{border-left:4px solid var(--pass)}
.cid{font:13px ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted);margin-right:6px}
footer{margin-top:40px;font-size:12px;color:var(--muted)}
@media (max-width:600px){main{padding:16px 16px 48px}nav .tools{float:none}}
"""

JS = "function tg(o){document.querySelectorAll('details.case').forEach(function(d){d.open=o})}"


class Renderer(object):
    def __init__(self, run_dir):
        self.run_dir = run_dir
        self.slugs = {}

    def slug(self, text):
        base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
        count = self.slugs.get(base, 0)
        self.slugs[base] = count + 1
        return base if count == 0 else "%s-%d" % (base, count + 1)

    def local_file(self, target):
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith(("/", "#")):
            return None
        path = os.path.normpath(os.path.join(self.run_dir, target.split("#")[0]))
        return path if os.path.isfile(path) else None

    def data_uri(self, target):
        ext = os.path.splitext(target.split("#")[0])[1].lower()
        path = self.local_file(target)
        if ext not in IMAGE_TYPES or path is None or os.path.getsize(path) > MAX_EMBED_BYTES:
            return None
        with open(path, "rb") as fh:
            return "data:%s;base64,%s" % (IMAGE_TYPES[ext], base64.b64encode(fh.read()).decode("ascii"))

    def image(self, alt, src, caption):
        uri = self.data_uri(html.unescape(src))
        if uri is None:
            return '<span class="missing">[image not embedded: %s]</span>' % src
        if caption:
            return '<span class="shot"><img src="%s" alt="%s">%s</span>' % (uri, alt, alt)
        return '<img src="%s" alt="%s">' % (uri, alt)

    def link(self, text, href):
        raw = html.unescape(href)
        scheme = re.match(r"^([a-zA-Z][a-zA-Z0-9+.-]*):", raw)
        if scheme and scheme.group(1).lower() not in ("http", "https", "mailto"):
            return text
        if not scheme and os.path.splitext(raw)[1].lower() in IMAGE_TYPES and self.local_file(raw):
            return self.image(text, href, True)
        if raw in ("testplan.md", "report.md"):
            href = raw[:-3] + ".html"
        return '<a href="%s">%s</a>' % (href, text)

    def inline(self, text):
        spans = []

        def stash(match):
            spans.append("<code>%s</code>" % html.escape(match.group(2).strip(), quote=False))
            return "\x00%d\x00" % (len(spans) - 1)

        text = re.sub(r"(`+)(.+?)\1", stash, text)
        text = html.escape(text, quote=True)
        text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: self.image(m.group(1), m.group(2), False), text)
        text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: self.link(m.group(1), m.group(2)), text)
        text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![*\w])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![*\w])", r"<em>\1</em>", text)
        return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)

    def blocks(self, lines):
        out = []
        i = 0
        n = len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
                continue
            fence = FENCE_RE.match(line)
            if fence:
                j = i + 1
                body = []
                while j < n and not lines[j].strip().startswith(fence.group(2)):
                    body.append(lines[j])
                    j += 1
                out.append("<pre><code>%s</code></pre>" % html.escape("\n".join(dedent(body)), quote=False))
                i = j + 1
                continue
            heading = HEADING_RE.match(line)
            if heading:
                level = len(heading.group(1))
                title = heading.group(2)
                out.append('<h%d id="%s">%s</h%d>' % (level, self.slug(title), self.inline(title), level))
                i += 1
                continue
            if RULE_RE.match(line):
                out.append("<hr>")
                i += 1
                continue
            if line.lstrip().startswith(">"):
                j = i
                quote = []
                while j < n and lines[j].lstrip().startswith(">"):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[j]))
                    j += 1
                out.append("<blockquote>%s</blockquote>" % self.blocks(quote))
                i = j
                continue
            if "|" in line and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1]) and "|" in lines[i + 1]:
                j = i + 2
                while j < n and lines[j].strip() and "|" in lines[j]:
                    j += 1
                out.append(self.table(lines[i], lines[i + 2:j]))
                i = j
                continue
            if ITEM_RE.match(line):
                j = self.list_end(lines, i)
                out.append(self.list(lines[i:j]))
                i = j
                continue
            j = i
            para = []
            while j < n and lines[j].strip() and not self.starts_block(lines[j]):
                para.append(lines[j].strip())
                j += 1
            if not para:
                para, j = [line.strip()], i + 1
            out.append("<p>%s</p>" % "<br>".join(self.inline(p) for p in para))
            i = j
        return "\n".join(out)

    def starts_block(self, line):
        return bool(FENCE_RE.match(line) or HEADING_RE.match(line) or ITEM_RE.match(line) or line.lstrip().startswith(">"))

    def list_end(self, lines, start):
        base = len(ITEM_RE.match(lines[start]).group(1))
        j = start + 1
        n = len(lines)
        while j < n:
            line = lines[j]
            if not line.strip():
                k = j
                while k < n and not lines[k].strip():
                    k += 1
                if k == n or indent_of(lines[k]) <= base and not ITEM_RE.match(lines[k]):
                    return j
                if indent_of(lines[k]) < base:
                    return j
                j = k
                continue
            if indent_of(line) < base:
                return j
            if indent_of(line) == base and not ITEM_RE.match(line):
                if HEADING_RE.match(line) or FENCE_RE.match(line) or line.startswith(">"):
                    return j
            j += 1
        return n

    def list(self, lines):
        first = ITEM_RE.match(lines[0])
        base = len(first.group(1))
        ordered = first.group(2)[0].isdigit()
        items = []
        out = []
        for line in lines:
            match = ITEM_RE.match(line)
            if match and len(match.group(1)) <= base:
                if items and match.group(2)[0].isdigit() != ordered:
                    out.append(self.list_html(items, ordered))
                    items, ordered = [], match.group(2)[0].isdigit()
                items.append([match.group(3), []])
            elif items:
                items[-1][1].append(line)
        out.append(self.list_html(items, ordered))
        return "\n".join(out)

    def list_html(self, items, ordered):
        tag = "ol" if ordered else "ul"
        parts = []
        for head, rest in items:
            rest = dedent(rest)
            lead = []
            while rest and rest[0].strip() and not self.starts_block(rest[0]):
                lead.append(rest.pop(0).strip())
            body = self.inline(" ".join([head] + lead))
            nested = self.blocks(rest) if any(r.strip() for r in rest) else ""
            parts.append("<li>%s%s</li>" % (body, "\n" + nested if nested else ""))
        return "<%s>\n%s\n</%s>" % (tag, "\n".join(parts), tag)

    def table(self, header, rows):
        def cells(line):
            return [c.strip() for c in line.strip().strip("|").split("|")]

        head = "".join("<th>%s</th>" % self.inline(c) for c in cells(header))
        body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % self.inline(c) for c in cells(r)) for r in rows)
        return '<div class="tablewrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, body)


def indent_of(line):
    return len(line) - len(line.lstrip(" "))


def dedent(lines):
    margins = [indent_of(l) for l in lines if l.strip()]
    cut = min(margins) if margins else 0
    return [l[cut:] for l in lines]


def split_doc(lines):
    """Split into the title, the lines before the first section, and sections made of chunks."""
    title, preamble, sections = None, [], []
    in_fence = False
    chunk = None
    for line in lines:
        if FENCE_RE.match(line):
            in_fence = not in_fence
        structural = not in_fence and not FENCE_RE.match(line)
        if structural and line.startswith("# ") and title is None and not sections:
            title = line[2:].strip()
            continue
        if structural and line.startswith("## "):
            chunk = {"case": None, "lines": []}
            sections.append({"title": line[3:].strip(), "chunks": [chunk]})
            continue
        if not sections:
            preamble.append(line)
            continue
        if structural and line.startswith("### "):
            match = CASE_RE.match(line)
            chunk = {"case": (match.group(1), match.group(2)) if match else None, "lines": [] if match else [line]}
            sections[-1]["chunks"].append(chunk)
            continue
        chunk["lines"].append(line)
    return title, preamble, sections


def field(lines, name):
    pattern = re.compile(r"^- \*\*%s:\*\*\s*(.*?)\s*$" % re.escape(name))
    for line in lines:
        if line.startswith("#### "):
            break
        match = pattern.match(line)
        if match:
            return match.group(1)
    return ""


def badge(text, css):
    return '<span class="badge %s">%s</span>' % (css, html.escape(text))


def render_doc(run_dir, name):
    with open(os.path.join(run_dir, name), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    try:
        return structured(Renderer(run_dir), lines, name)
    except Exception as exc:  # fall back to a flat rendering rather than lose the document
        sys.stderr.write("%s: structured rendering failed (%s), using the flat one\n" % (name, exc))
        return page(name, "<main>%s</main>" % Renderer(run_dir).blocks(lines))


def structured(r, lines, name):
    title, preamble, sections = split_doc(lines)
    is_report = name == "report.md"
    body = []
    toc = []
    for sec in sections:
        cases = [c for c in sec["chunks"] if c["case"]]
        sec_id = r.slug(sec["title"])
        heading = r.inline(sec["title"])
        if sec["title"].startswith("Verdict"):
            verdict = sec["title"].partition(":")[2].strip()
            inner = r.blocks(sec["chunks"][0]["lines"])
            body.append('<div class="banner %s" id="%s"><h2>%s</h2>%s</div>' % (RESULT_CLASS.get(verdict, "skipped"), sec_id, heading, inner))
            toc.append('<li><a href="#%s">%s</a></li>' % (sec_id, heading))
            continue
        counter = ""
        if is_report and cases:
            results = [field(c["lines"], "Result") for c in cases]
            good = sum(1 for x in results if x in ("PASS", "PASS-with-notes"))
            css = "pass" if good == len(cases) else ("fail" if "FAIL" in results else "notes")
            counter = '<span class="counter %s">%s %d/%d</span>' % (css, "✓" if good == len(cases) else "✗", good, len(cases))
        body.append('<h2 id="%s">%s%s</h2>' % (sec_id, heading, counter))
        sub = []
        for chunk in sec["chunks"]:
            if not chunk["case"]:
                body.append(r.blocks(chunk["lines"]))
                continue
            cid, ctitle = chunk["case"]
            result = field(chunk["lines"], "Result") if is_report else ""
            priority = field(chunk["lines"], "Priority")
            marks = (badge(priority, "prio") if priority else "") + (badge(result, RESULT_CLASS.get(result, "skipped")) if result else "")
            anchor = r.slug(cid)
            is_open = " open" if (not is_report or result == "FAIL") else ""
            css = " r-%s" % RESULT_CLASS[result] if result in RESULT_CLASS else ""
            body.append('<details class="case%s" id="%s"%s><summary><span class="cid">%s</span>%s%s</summary>\n%s\n</details>'
                        % (css, anchor, is_open, cid, r.inline(ctitle), marks, r.blocks(chunk["lines"])))
            sub.append('<li><a href="#%s">%s</a> %s%s</li>' % (anchor, cid, r.inline(ctitle), badge(result, RESULT_CLASS.get(result, "skipped")) if result else ""))
        toc.append('<li><a href="#%s">%s</a>%s%s</li>' % (sec_id, heading, counter, "<ul>%s</ul>" % "".join(sub) if sub else ""))
    tools = '<span class="tools"><button onclick="tg(true)">expand all</button><button onclick="tg(false)">collapse all</button></span>'
    head = "<h1>%s</h1>\n%s" % (r.inline(title or name), r.blocks(preamble))
    nav = "<nav>%s<strong>Contents</strong><ul>%s</ul></nav>" % (tools, "".join(toc))
    footer = "<footer>Rendered from <code>%s</code>. The Markdown file is the source: edit it and render again.</footer>" % html.escape(name)
    return page(title or name, "<main>%s\n%s\n%s\n%s</main>" % (head, nav, "\n".join(body), footer))


def page(title, body):
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title>\n<style>%s</style>\n'
            "<script>%s</script>\n</head>\n<body>\n%s\n</body>\n</html>\n") % (html.escape(title), CSS, JS, body)


def main(argv):
    if len(argv) != 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    run_dir = argv[1]
    done = 0
    for name in ("testplan.md", "report.md"):
        if not os.path.isfile(os.path.join(run_dir, name)):
            continue
        target = os.path.join(run_dir, name[:-3] + ".html")
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(render_doc(run_dir, name))
        print(target)
        done += 1
    if not done:
        print("%s: no testplan.md or report.md found" % run_dir)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
