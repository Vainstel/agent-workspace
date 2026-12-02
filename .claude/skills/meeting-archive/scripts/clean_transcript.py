#!/usr/bin/env python3
"""Normalize a meeting transcript (Teams .docx export, .vtt, .txt/.md) into readable Markdown."""
import argparse
import html
import re
import sys
import zipfile
from pathlib import Path

TEAMS_LINE = re.compile(r"^(?:\d{12})?(.+?)\s{2,}(\d{1,2}:\d{2}(?::\d{2})?)(.*)$")
TEAMS_WEB = re.compile(r"^(.+?) (?:(\d+) hours? )?(?:(\d+) minutes? )?(?:(\d+) seconds?)$")
VTT_TS = re.compile(r"^(\d{2}:\d{2}:\d{2})\.\d{3} --> ")
VTT_SPK = re.compile(r"^<v ([^>]+)>(.*)</v>$")
GLUED = re.compile(r"([.!?])(?=([^\W\d_]))")


def read_docx(path: Path) -> list[str]:
    xml = zipfile.ZipFile(path).read("word/document.xml").decode()
    xml = re.sub(r"</w:p>", "\n", xml)
    return html.unescape(re.sub(r"<[^>]+>", "", xml)).splitlines()


def parse_teams(lines: list[str]) -> tuple[list[str], list[str]]:
    header, body = [], []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        m = TEAMS_LINE.match(line)
        if m:
            name, ts, text = m.group(1).strip(), m.group(2), m.group(3).strip()
            text = GLUED.sub(lambda g: g.group(1) + " " if g.group(2).isupper() else g.group(1), text)
            body.append(f"**{name}** `{ts}` {text}")
        elif "started transcription" in line or "stopped transcription" in line:
            continue
        elif not body:
            header.append(re.sub(r"^\d{12}", "", line))
    return header, body


def parse_teams_web(lines: list[str]) -> tuple[list[str], list[str]]:
    """Teams web copy: 'Name M minutes S seconds' line followed by the utterance."""
    body, cur = [], None
    for raw in lines:
        line = raw.strip()
        if not line or "transcription" in line:
            continue
        if m := TEAMS_WEB.match(line):
            h, mi, s = (int(x or 0) for x in m.groups()[1:])
            cur = (m.group(1).strip(), f"{h*60+mi}:{s:02d}")
        elif cur and not re.fullmatch(r"\d+:\d{2}|[A-Z]", line):
            name, ts = cur
            if body and body[-1][0] == name:
                body[-1][2] += " " + line
            else:
                body.append([name, ts, line])
            cur = None
    return [], [f"**{n}** `{t}` {x}" for n, t, x in body]


def parse_vtt(lines: list[str]) -> tuple[list[str], list[str]]:
    body, ts = [], ""
    for line in lines:
        line = line.strip()
        if m := VTT_TS.match(line):
            ts = m.group(1)
        elif line and not line.startswith(("WEBVTT", "NOTE")) and not line.isdigit():
            if m := VTT_SPK.match(line):
                body.append(f"**{m.group(1)}** `{ts}` {m.group(2).strip()}")
            else:
                body.append(f"`{ts}` {line}")
    return [], body


def parse_plain(lines: list[str]) -> tuple[list[str], list[str]]:
    body = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if m := re.match(r"^([^\W\d_][\w .\-]{0,40}?):\s+(.*)$", line):
            body.append(f"**{m.group(1)}** {m.group(2)}")
        else:
            body.append(line)
    return [], body


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("src", type=Path)
    p.add_argument("-o", "--out", type=Path, required=True, help="target .md path")
    p.add_argument("--title", required=True)
    p.add_argument("--date", required=True, help="YYYY-MM-DD of the meeting")
    a = p.parse_args()

    ext = a.src.suffix.lower()
    if ext == ".docx":
        header, body = parse_teams(read_docx(a.src))
    elif ext == ".vtt":
        header, body = parse_vtt(a.src.read_text(errors="replace").splitlines())
    else:
        lines = a.src.read_text(errors="replace").splitlines()
        head = [l.strip() for l in lines[:40]]
        if sum(bool(TEAMS_WEB.match(l)) for l in head) >= 3:
            header, body = parse_teams_web(lines)
        elif any(TEAMS_LINE.match(l or "x") for l in head):
            header, body = parse_teams(lines)
        else:
            header, body = parse_plain(lines)
    if not body:
        sys.exit(f"no transcript lines recognized in {a.src}")

    meta = [f"# {a.title}", "", f"- Date: {a.date}", f"- Source: `{a.src.name}`"]
    meta += [f"- {h}" for h in header if h and h != a.title]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(meta) + "\n\n---\n\n" + "\n\n".join(body) + "\n")
    print(f"saved: {a.out} ({len(body)} lines)", file=sys.stderr)


if __name__ == "__main__":
    main()
