#!/usr/bin/env python3
"""flow-visualizer generator: flow.yaml -> <name>.drawio + <name>-examples.html (model format: MODEL.md).

Usage:  python3 gen_flow.py flow.yaml [--out-dir DIR]
"""
import html, math, os, pathlib, re, sys
from urllib.parse import quote

import yaml

# ---------------------------------------------------------------- constants
HEADER_W = 110          # lane header (left) width
X0, Y0 = 40, 90         # diagram origin
PAD = 16                # inner padding of a lane/phase cell
GAP_Y = 12              # vertical gap between stacked steps in one cell
GAP_X = 20              # horizontal gap between steps in one row
STEP_W = 230            # default step width
ZWSP = "​"

MARK = {  # border colour per mark
    "gap": ("#d40000", 2),
    "blocker": ("#000000", 3),
    "question": ("#e6a700", 2),
    "out_of_scope": ("#999999", 1),
    "not_expanded": ("#e67e22", 2),
    "planned": ("#2e8b57", 2),
}

STEP_STYLE = "rounded=1;absoluteArcSize=1;arcSize=24;whiteSpace=wrap;html=1;align=left;verticalAlign=top;spacing=6;fontSize=10;fillColor=#fff2cc;strokeColor=#d6b656;shadow=1;"
CALL_STYLE = "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=middle;spacing=4;fontSize=9;fontFamily=Courier New;fillColor=#ffffff;strokeColor=#9673a6;"
LINK_STYLE = "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=middle;spacingLeft=4;fontSize=8;fontStyle=2;fillColor=#f3f3f3;strokeColor=#bbbbbb;fontColor=#1a5fb4;"
BADGE_STYLE = "rounded=1;whiteSpace=wrap;html=1;align=left;verticalAlign=middle;spacingLeft=4;fontSize=8;fontStyle=2;fillColor=#eeeeee;strokeColor=#999999;dashed=1;fontColor=#555555;"

EDGE_KIND = {  # kind -> (colour, dashed)
    "sync": ("#333333", False),
    "async": ("#333333", True),
    "return": ("#666666", True),
    "internal": ("#8a7a00", False),   # service -> its own backend's internal endpoints
    "client": ("#6c4ea0", False),     # browser -> third party (e.g. a payment widget)
    "planned": ("#2e8b57", False),    # a call that will be added by the planned work
}

TAG = {"color": "#6a1b9a"}   # [[TAG]] in model text -> bold label in this colour (model key `tag_color`)

cells = []
_n = [0]
lane_of, anchor, lane_bottom = {}, {}, {}
EXAMPLES = []  # (anchor id, step label, call line, request, response)


def nid(p):
    _n[0] += 1
    return f"{p}-{_n[0]}"


def esc(s):
    return html.escape(str(s), quote=True)


def plain(t):
    return re.sub(r"<[^>]+>", "", str(t))


def wrap_url(t):
    return t.replace("/", "/" + ZWSP).replace("?", "?" + ZWSP).replace("&", "&" + ZWSP).replace("_", "_" + ZWSP)


def text_lines(t, width, font_px, mono=False):
    cw = font_px * (0.62 if mono else 0.52)
    per_line = max(8, int((width - 12) / cw))
    return sum(max(1, math.ceil(len(plain(seg)) / per_line)) for seg in str(t).split("<br>"))


def md_inline(t):
    """Tiny markdown: **bold**, `code`, newlines -> <br>. Model text is plain, so escape first."""
    t = esc(str(t).rstrip("\n"))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<font face='Courier New'>\1</font>", t)
    return tags(t).replace("\n", "<br>")


def tags(t):
    return re.sub(r"\[\[(.+?)\]\]", lambda mm: f"<b><font color='{TAG['color']}'>{mm.group(1)}</font></b>", t)


def untag(t):
    return re.sub(r"\[\[(.+?)\]\]", r"\1", t)


def vertex(cid, label, style, parent, x, y, w, h, link=None, tooltip=None, raw_label=False):
    lab = esc(label if raw_label else esc(label))   # labels are HTML inside an XML attribute
    geo = f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'
    if link or tooltip:
        attrs = f' link="{esc(link)}"' if link else ""
        attrs += f' tooltip="{esc(tooltip)}"' if tooltip else ""
        cells.append(f'<UserObject id="{cid}" label="{lab}"{attrs}><mxCell style="{style}" vertex="1" parent="{parent}">{geo}</mxCell></UserObject>')
    else:
        cells.append(f'<mxCell id="{cid}" value="{lab}" style="{style}" vertex="1" parent="{parent}">{geo}</mxCell>')


def track(lane, bottom):
    lane_bottom[lane] = max(lane_bottom.get(lane, 0), bottom)


# ---------------------------------------------------------------- model load
def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = yaml.safe_load(f)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as e:
        sys.exit(f"model: cannot read {path}: {e}")
    if not isinstance(m, dict):
        sys.exit("model: the top level must be a mapping (title, lanes, phases, steps, edges)")
    for key in ("title", "lanes", "phases", "steps"):
        if not m.get(key):
            sys.exit(f"model: missing or empty '{key}'")
    m["edges"] = m.get("edges") or []
    errors = validate(m)
    if errors:
        sys.exit("model: " + "\n       ".join(errors))
    TAG["color"] = m.get("tag_color", TAG["color"])
    return m


def validate(m):
    """Returns a list of model errors (empty = ok)."""
    err = []

    def bad_id(i):
        return not re.fullmatch(r"[\w.-]+", str(i), re.ASCII)

    def ids(key):
        seen = set()
        items = m[key] if isinstance(m[key], list) else []
        if not items:
            err.append(f"'{key}' must be a non-empty list")
        for i, it in enumerate(items):
            if not isinstance(it, dict) or "id" not in it or "title" not in it:
                err.append(f"{key}[{i}]: needs 'id' and 'title'")
            elif bad_id(it["id"]):
                err.append(f"{key}[{i}]: id may contain only letters, digits, '.', '_' and '-'")
            elif it["id"] in seen:
                err.append(f"{key}: duplicate id '{it['id']}'")
            else:
                seen.add(it["id"])
        return seen

    lanes, phases = ids("lanes"), ids("phases")
    steps, spacers = set(), set()
    for i, s in enumerate(m["steps"] if isinstance(m["steps"], list) else []):
        if not isinstance(s, dict) or any(k not in s for k in ("id", "lane", "phase")):
            err.append(f"steps[{i}]: needs 'id', 'lane' and 'phase'")
            continue
        sid, marks = s["id"], s.get("marks", [])
        if sid in steps:
            err.append(f"step {sid}: duplicate id")
        if bad_id(sid):
            err.append(f"step {sid}: id may contain only letters, digits, '.', '_' and '-'")
        steps.add(sid)
        if not isinstance(marks, list) or any(k not in MARK and k != "spacer" for k in marks):
            err.append(f"step {sid}: 'marks' must be a list of {', '.join(MARK)}, spacer")
            continue
        if "spacer" in marks:
            spacers.add(sid)
        elif "title" not in s:
            err.append(f"step {sid}: missing 'title'")
        if s["lane"] not in lanes:
            err.append(f"step {sid}: unknown lane '{s['lane']}'")
        if s["phase"] not in phases:
            err.append(f"step {sid}: unknown phase '{s['phase']}'")
        if isinstance(s.get("num"), (int, float)):
            err.append(f"step {sid}: quote 'num' (YAML reads {s['num']} as a number)")
        for c in s.get("calls") or []:
            if not isinstance(c, dict) or "line" not in c:
                err.append(f"step {sid}: every call needs 'line'")
            elif any(not isinstance(c.get(k, ""), str) for k in ("request", "response")):
                err.append(f"step {sid}: call 'request' / 'response' must be text (use a '|' block)")
    for i, e in enumerate(m["edges"] if isinstance(m["edges"], list) else []):
        if not isinstance(e, dict) or "from" not in e or "to" not in e:
            err.append(f"edges[{i}]: needs 'from' and 'to'")
            continue
        name = f"edge {e['from']} -> {e['to']}"
        for end in ("from", "to"):
            if e[end] not in steps or e[end] in spacers:
                err.append(f"{name}: '{end}' is not a step id (unknown, or a spacer)")
        if e.get("kind", "sync") not in EDGE_KIND:
            err.append(f"{name}: unknown kind '{e['kind']}' (use {', '.join(EDGE_KIND)})")
        for k in ("exit", "entry", "label_offset"):
            if k in e and not (isinstance(e[k], list) and len(e[k]) == 2):
                err.append(f"{name}: '{k}' must be a pair [x, y]")
    return err


# ---------------------------------------------------------------- cards
def call_cards(parent, x, y, w, step, lane, html_path, html_name, label=None):
    """Request cards + link card under a step or sub-step. Returns next y."""
    yy = y
    label = label or f"{step.get('num', '')} {step['title']}".strip()
    for i, c in enumerate(step.get("calls", [])):
        cid = f"{step['id']}.call{i + 1}"
        line = str(c["line"])
        ch = 8 + 12 * text_lines(line, w - 8, 9, mono=True)
        style = CALL_STYLE + ("strokeColor=#2e8b57;strokeWidth=2;fillColor=#e8f5e9;" if c.get("planned") else "")
        vertex(cid, tags(esc(wrap_url(line))), style, parent, x, yy, w, ch, raw_label=True)
        anchor[step["id"]] = cid
        yy += ch + 2
        if c.get("request") or c.get("response"):
            lid = f"{cid}.examples"
            EXAMPLES.append((lid, untag(label), untag(line), c.get("request", ""), c.get("response", "")))
            vertex(lid, "↗ request / response example", LINK_STYLE, parent, x, yy, w, 16,
                   link=f"{pathlib.Path(html_path).as_uri()}#{quote(lid)}", tooltip=f"Opens {html_name} in the browser")
            anchor[step["id"]] = lid
            yy += 20
    if "not_expanded" in step.get("marks", []):
        bid = f"{step['id']}.more"
        vertex(bid, "⋯ not expanded — ask to go one level deeper", BADGE_STYLE, parent, x, yy, w, 16)
        anchor[step["id"]] = bid
        yy += 20
    return yy


def step_label(step):
    num = step.get("num")
    head = f"<b>{esc(num) + ' ' if num else ''}{esc(step['title']).replace('/', '/' + ZWSP)}</b>"
    body = md_inline(step.get("text", ""))
    marks = step.get("marks", [])
    extra = ""
    if step.get("gap"):
        extra += f"<br><font color='#d40000'>GAP: {md_inline(step['gap'])}</font>"
    if step.get("question"):
        extra += f"<br><font color='#b8860b'>? {md_inline(step['question'])}</font>"
    if step.get("blocker"):
        extra += f"<br><font color='#000000'><b>BLOCKER:</b> {md_inline(step['blocker'])}</font>"
    if step.get("planned"):
        extra += f"<br><font color='#2e8b57'><b>PLAN:</b> {md_inline(step['planned'])}</font>"
    if step.get("ok"):
        extra += f"<br><font color='#1f6f8b'><b>OK:</b> {md_inline(step['ok'])}</font>"
    if "out_of_scope" in marks:
        extra += "<br><font color='#777777'>out of scope</font>"
    return f"{head}<br><font style='font-size:9px'>{body}{extra}</font>"


def step_style(step):
    st = STEP_STYLE
    marks = list(step.get("marks", []))
    for k in ("gap", "question", "blocker", "planned"):
        if step.get(k) and k not in marks:
            marks.append(k)
    for k in ("blocker", "gap", "planned", "question", "not_expanded", "out_of_scope"):
        if k in marks:
            col, w = MARK[k]
            st += f"strokeColor={col};strokeWidth={w};"
            if k == "out_of_scope":
                st += "dashed=1;fillColor=#f5f5f5;"
            if k == "planned":
                st += "fillColor=#e8f5e9;"
            break
    return st


def render_step(step, x, y, w, parent, lane, html_path, html_name):
    """Step box + cards. Returns bottom y."""
    if "spacer" in step.get("marks", []):      # invisible column filler inside a row
        return y
    label = step_label(step)
    h = 10 + 14 * text_lines(step["title"], w - 12, 10) + 12 * text_lines(label.split("<br>", 1)[1] if "<br>" in label else "", w - 12, 9) + 8
    h = max(h, step.get("min_height", 0))
    vertex(step["id"], label, step_style(step), parent, x, y, w, h, raw_label=True,
           tooltip=step.get("tooltip"))
    lane_of[step["id"]] = lane
    anchor[step["id"]] = step["id"]
    yy = y + h + 4
    yy = call_cards(parent, x, yy, w, step, lane, html_path, html_name)
    track(lane, yy)
    return yy


# ---------------------------------------------------------------- edges
def render_edge(e, lane_idx):
    src, dst = e["from"], e["to"]
    if len(str(e.get("label", "")).split()) > 5:
        sys.exit(f"edge {src} -> {dst}: label longer than 5 words; put details in a step box, not on an arrow")
    if src in lane_of and dst in lane_of and lane_idx[lane_of[src]] < lane_idx[lane_of[dst]]:
        src = anchor.get(src, src)            # downward: start from the lowest card of the step
    color, dashed = EDGE_KIND.get(e.get("kind", "sync"), EDGE_KIND["sync"])
    style = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;endArrow=classic;strokeColor={color};"
             f"fontSize=9;labelBackgroundColor=#FFFFFF;jettySize=auto;orthogonalLoop=1;")
    if dashed:
        style += "dashed=1;"
    if e.get("jump"):
        style += "jumpStyle=arc;jumpSize=8;"
    if e.get("exit"):
        style += f"exitX={e['exit'][0]};exitY={e['exit'][1]};exitDx=0;exitDy=0;"
    if e.get("entry"):
        style += f"entryX={e['entry'][0]};entryY={e['entry'][1]};entryDx=0;entryDy=0;"
    lo = e.get("label_offset", [0, 0])
    lx = e.get("label_pos")
    xattr = f' x="{lx}"' if lx is not None else ""
    cells.append(f'<mxCell id="{nid("e")}" value="{esc(esc(e.get("label", "")))}" style="{style}" edge="1" parent="1" source="{src}" target="{dst}">'
                 f'<mxGeometry{xattr} relative="1" as="geometry"><mxPoint as="offset" x="{lo[0]}" y="{lo[1]}"/></mxGeometry></mxCell>')


# ---------------------------------------------------------------- layout
def layout(m, html_path, html_name):
    lanes = m["lanes"]
    phases = m["phases"]
    lane_idx = {l["id"]: i for i, l in enumerate(lanes)}
    # group steps per (lane, phase); place rows
    groups = {}
    for s in m["steps"]:
        groups.setdefault((s["lane"], s["phase"]), []).append(s)
    # phase widths: explicit or computed from the widest row in any lane
    phase_w = {}
    for p in phases:
        wmax = 0
        for l in lanes:
            rows = {}
            for s in groups.get((l["id"], p["id"]), []):
                rows.setdefault(s.get("row", s["id"]), []).append(s)
            for r in rows.values():
                wmax = max(wmax, sum(st.get("width", STEP_W) for st in r) + GAP_X * (len(r) - 1))
        phase_w[p["id"]] = p.get("width") or (wmax + 2 * PAD if wmax else 200)
    phase_x = {}
    x = X0 + HEADER_W
    for p in phases:
        phase_x[p["id"]] = x
        x += phase_w[p["id"]]
    total_w = x - X0

    note_h = {}
    # steps (coordinates relative to the lane container)
    for l in lanes:
        for p in phases:
            steps = groups.get((l["id"], p["id"]), [])
            if not steps:
                continue
            rows, order = {}, []
            for s in steps:
                key = s.get("row", s["id"])
                if key not in rows:
                    order.append(key)
                rows[key] = rows.get(key, []) + [s]
            yy = PAD + note_h.get((l["id"], p["id"]), 0)
            for key in order:
                r = rows[key]
                yy += max(st.get("y_offset", 0) for st in r)   # extra space above the row, e.g. room for an arrow label
                xx = phase_x[p["id"]] - X0 + PAD
                bottom = yy
                for s in r:
                    w = s.get("width", STEP_W)
                    b = render_step(s, xx, yy, w, f"lane-{l['id']}", l["id"], html_path, html_name)
                    bottom = max(bottom, b)
                    xx += w + GAP_X
                yy = bottom + GAP_Y
    # lanes / headers (prepended so parents precede children)
    head = []
    y = Y0
    lane_y = {}
    for l in lanes:
        h = max(l.get("min_height", 120), lane_bottom.get(l["id"], 0) + PAD)
        lane_y[l["id"]] = (y, h)
        y += h
    total_h = y - Y0
    sub = m.get("subtitle", "")
    head.append(f'<mxCell id="title" value="{esc(esc(m["title"] + (" — " + sub if sub else "")))}" style="text;html=1;fontSize=13;fontStyle=1;align=left;verticalAlign=middle;" vertex="1" parent="1"><mxGeometry x="{X0}" y="10" width="{max(900, total_w)}" height="30" as="geometry"/></mxCell>')
    for p in phases:
        head.append(f'<mxCell id="ph-{p["id"]}" value="{esc(esc(p["title"]))}" style="text;html=1;fontSize=12;fontStyle=1;align=center;verticalAlign=middle;fillColor=#f0f0f0;strokeColor=#b3b3b3;rounded=1;" vertex="1" parent="1"><mxGeometry x="{phase_x[p["id"]] + 6}" y="{Y0 - 40}" width="{phase_w[p["id"]] - 12}" height="30" as="geometry"/></mxCell>')
    for l in lanes:
        ly, h = lane_y[l["id"]]
        fill = l.get("color", "#f5f5f5")
        head.append(f'<mxCell id="lane-{l["id"]}" value="{esc(esc(l["title"]))}" style="swimlane;horizontal=0;whiteSpace=wrap;startSize={HEADER_W};html=1;fontSize=12;fontStyle=1;fillColor={fill};strokeColor=#999999;collapsible=0;swimlaneFillColor=#ffffff;" vertex="1" parent="1"><mxGeometry x="{X0}" y="{ly}" width="{total_w}" height="{h}" as="geometry"/></mxCell>')
        head.append(f'<mxCell id="bg-{l["id"]}" value="" style="rounded=0;html=1;fillColor={fill};strokeColor=none;opacity=35;movable=0;resizable=0;selectable=0;" vertex="1" parent="lane-{l["id"]}"><mxGeometry x="{HEADER_W}" y="0" width="{total_w - HEADER_W}" height="{h}" as="geometry"/></mxCell>')
    seps = []
    for p in phases[1:]:
        px = phase_x[p["id"]]
        seps.append(f'<mxCell id="sep-{p["id"]}" style="endArrow=none;dashed=1;dashPattern=4 6;strokeColor=#9e9e9e;strokeWidth=1;opacity=55;html=1;movable=0;selectable=0;" edge="1" parent="1">'
                    f'<mxGeometry relative="1" as="geometry"><mxPoint x="{px}" y="{Y0 - 40}" as="sourcePoint"/><mxPoint x="{px}" y="{Y0 + total_h}" as="targetPoint"/></mxGeometry></mxCell>')
    cells[:0] = head + seps

    for e in m["edges"]:
        render_edge(e, lane_idx)

    legend = m.get("legend") or (
        "<b>Legend</b><br>Yellow box = step (phase.step). White monospace card = request. Blue italic link = request/response example in the HTML companion. "
        "Boxes in one row joined by arrows = stages of one request, in order (numbered x.y.1, x.y.2…). Grey dashed verticals = phase boundaries. Red border = gap (change needed), green border = planned change (new or modified step), yellow = open question, black = blocker, grey dashed = out of scope, "
        "⋯ badge = not expanded (ask to go deeper). Blue OK line = already works for the case in question; a step with no mark is unchanged. A red GAP with a green PLAN under it = the problem and its planned fix. Solid arrow = sync call, dashed = async / returned data, olive = internal endpoints of the same platform, purple = browser → third party.")
    if m.get("legend_extra"):
        legend += "<br>" + md_inline(m["legend_extra"])
    legend_h = max(110, 16 + 12 * text_lines(legend, 460 - 12, 9))
    vertex("legend", legend, "text;html=1;fontSize=9;align=left;verticalAlign=top;whiteSpace=wrap;fillColor=#ffffff;strokeColor=#b3b3b3;rounded=1;absoluteArcSize=1;arcSize=16;spacing=8;", "1",
           X0 + total_w - 460, Y0 + total_h + 20, 460, legend_h, raw_label=True)
    return total_w, total_h


# ---------------------------------------------------------------- outputs
def write_drawio(path, name):
    xml = (f'<mxfile host="flow-visualizer" agent="claude-code"><diagram id="{esc(name)}" name="{esc(name)}">'
           '<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0" background="#ffffff">'
           '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')
    with open(path, "w", encoding="utf-8") as f:
        f.write(xml)
    import xml.dom.minidom
    xml.dom.minidom.parse(path)


def write_html(path, m, drawio_name):
    h = html.escape
    toc = "".join(f'<li><a href="#{h(a)}">{h(lbl)}</a><br><code>{h(call.splitlines()[0][:90])}</code></li>' for a, lbl, call, _, _ in EXAMPLES)
    body = []
    for a, lbl, call, req, resp in EXAMPLES:
        body.append(f'<section id="{h(a)}"><h2>{h(lbl)}</h2><p class="call"><code>{h(call)}</code></p>')
        if req:
            body.append(f'<h3>Request</h3><pre>{h(req)}</pre>')
        if resp:
            body.append(f'<h3>Response</h3><pre>{h(resp)}</pre>')
        body.append('<p class="top"><a href="#top">↑ top</a></p></section>')
    intro = h(m.get("subtitle", ""))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{h(m['title'])} — request / response examples</title>
<style>
body{{margin:0;font:14px/1.45 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#1d1d1f;background:#fff;display:grid;grid-template-columns:320px 1fr;min-height:100vh}}
nav{{border-right:1px solid #ddd;padding:16px;position:sticky;top:0;height:100vh;overflow:auto;background:#fafafa}}
nav h1{{font-size:14px;margin:0 0 12px}} nav ol{{padding-left:18px;margin:0}} nav li{{margin:0 0 8px}} nav a{{color:#1a5fb4;text-decoration:none}} nav code{{font-size:11px;color:#666}}
main{{padding:16px 32px 64px;max-width:1100px}}
section{{border-top:1px solid #ddd;padding:16px 0 8px;scroll-margin-top:12px}} section:target{{background:#fffbe6}}
h2{{font-size:16px;margin:0 0 6px}} h3{{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:#666;margin:14px 0 4px}}
p.call code{{font-size:12px}} pre{{background:#f6f6f6;border:1px solid #ddd;border-radius:6px;padding:10px 12px;font:12px/1.4 Menlo,Consolas,monospace;overflow:auto;white-space:pre-wrap;word-break:break-word}}
p.top{{text-align:right;font-size:12px}} p.top a{{color:#666;text-decoration:none}} .note{{color:#666;font-size:12px}}
</style></head><body>
<nav><h1 id="top">{h(m['title'])} — examples</h1><p class="note">Companion to {h(drawio_name)}. {intro} Values are illustrative; shapes come from the code. <b>(approx)</b> = not read field by field. Generated — edit the flow model, not this file.</p><ol>{toc}</ol></nav>
<main>{''.join(body)}</main></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    model_path = os.path.abspath(sys.argv[1])
    out_dir = os.path.abspath(sys.argv[sys.argv.index("--out-dir") + 1]) if "--out-dir" in sys.argv else os.path.dirname(model_path)
    m = load(model_path)
    os.makedirs(out_dir, exist_ok=True)
    name = m.get("name") or os.path.splitext(os.path.basename(model_path))[0]
    drawio_path = os.path.join(out_dir, f"{name}.drawio")
    html_name = f"{name}-examples.html"
    html_path = os.path.join(out_dir, html_name)
    m["subtitle"] = m.get("subtitle", "") + " Generated from the flow model: edit the model, not this file."
    tw, th = layout(m, html_path, html_name)
    write_drawio(drawio_path, name)
    write_html(html_path, m, os.path.basename(drawio_path))
    print(f"{drawio_path}  cells={len(cells)}  size={tw}x{th}")
    print(f"{html_path}  examples={len(EXAMPLES)}")


if __name__ == "__main__":
    main()
