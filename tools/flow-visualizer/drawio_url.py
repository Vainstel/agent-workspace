#!/usr/bin/env python3
"""Build diagrams.net URLs that carry a .drawio file in the hash fragment (no upload, no draw.io Desktop).

Usage: drawio_url.py <file.drawio> [--viewer|--editor]   (default: both, one per line, "viewer: ..." / "editor: ...")
Encoding is the one draw.io uses for "#R": base64(deflate-raw(urlencode(xml))), then urlencoded again.
"""
import base64
import sys
import urllib.parse
import zlib


def encode(xml: str) -> str:
    comp = zlib.compressobj(9, zlib.DEFLATED, -15)
    raw = comp.compress(urllib.parse.quote(xml, safe="~()*!.'").encode()) + comp.flush()
    return urllib.parse.quote(base64.b64encode(raw).decode(), safe="")


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    payload = encode(open(sys.argv[1], encoding="utf-8").read())
    viewer = f"https://viewer.diagrams.net/?lightbox=1&highlight=0000ff&nav=1&layers=1&border=20#R{payload}"
    editor = f"https://app.diagrams.net/?grid=0&pv=0&border=10&edit=_blank#R{payload}"
    mode = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "--viewer":
        print(viewer)
    elif mode == "--editor":
        print(editor)
    else:
        print(f"viewer: {viewer}\neditor: {editor}")
    if len(payload) > 1_500_000:
        print(f"WARNING: payload is {len(payload)} chars; browsers may refuse URLs above ~2 MB", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
