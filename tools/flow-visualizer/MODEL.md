# flow.yaml — the model behind a flow-visualizer diagram

The model is the single source of truth. `gen_flow.py` turns it into `<name>.drawio` and
`<name>-examples.html`; `render.sh` adds the PNG (`--browser` writes `<name>.viewer-url.txt`
instead, for the browser fallback). Nobody edits the generated files. Outputs land next to the
model; by default the model lives in `TMP/diagrams/<TICKET>/` under the workspace root
(gitignored), e.g. `TMP/diagrams/TASK-123/`. See the agent definition
(`.claude/agents/flow-visualizer.md`) for the rule. A complete small model: `examples/sample-flow.yaml`.

```yaml
name: shop-purchase-flow             # file basename (default: the yaml basename)
title: Web shop purchase flow
subtitle: as of 2026-01-15 (TASK-123). Red border = where a multi-period plan breaks today.
tag_color: "#6a1b9a"                 # optional: colour of [[KEY]] tags
legend_extra: "**Ticket keys**: [[TASK-123]] = this ticket."   # optional: appended to the legend
# legend: "<b>Legend</b><br>..."     # optional: replaces the generated legend text (raw HTML)

lanes:                               # one per service, top to bottom; order = reading order
  - { id: web, title: "Web app (browser)", color: "#dae8fc" }
  - { id: api, title: "Storefront API",    color: "#d5e8d4" }
  - { id: psp, title: "Payment provider",  color: "#e6dcf5", min_height: 120 }

phases:                              # vertical bands, left to right = time
  - { id: p1, title: "1. Choose a plan" }          # width is computed; `width:` overrides
  - { id: p2, title: "2. Pay" }

steps:
  - id: web.pay                      # stable id: <lane>.<slug>; edges and anchors use it
    lane: web
    phase: p2
    num: "2.1"                       # phase.step, shown in bold
    title: Pay
    text: |                          # plain English, business purpose first; **bold** and `code` allowed
      Only the plan id leaves the browser.
      Gets back orderId + clientSecret.
    width: 360                       # optional (default 230)
    row: r1                          # optional: steps sharing a row value sit side by side
    y_offset: 20                     # optional: empty space above the step's row, in px
    min_height: 90                   # optional: box is at least this tall, in px
    tooltip: "shown on hover"        # optional
    marks: [not_expanded]            # gap | question | blocker | out_of_scope | not_expanded | planned | spacer
    gap: "ORDER_TYPE_NOT_SUPPORTED unless one-time"    # red text + red border (change needed here)
    question: "who owns the billing part?"             # yellow text + yellow border (open question)
    blocker: "feature flag is off in prod"             # black border (blocks the ticket)
    planned: "accept multi-period plans; add periods[]"  # green border + green fill (will be added / changed)
    ok: "discount rules do not depend on the plan type"  # blue OK text, no border change (already works)
    calls:                           # one white monospace card per outbound request
      - line: "POST /api/orders  {planId, locale}"
        planned: true                # optional: green card (a request the planned work adds)
        request: |                   # pre-formatted; goes to the HTML companion
          POST /api/orders
          { "planId": "PLAN_M", ... }
        response: |
          { "orderId": "ORD1", "clientSecret": "cs_..." }

edges:
  - { from: web.pay, to: api.order, label: REST POST }                  # kind: sync (default)
  - { from: psp.events, to: api.complete, label: queue, kind: async }
  - { from: api.plans, to: web.plans, label: "plans[]", kind: return }
  - { from: api.order, to: api.consents, kind: internal, exit: [0.4, 0], entry: [0.5, 1] }
  - { from: api.order, to: psp.schedule, label: schedule, kind: planned }
  - { from: web.pay, to: psp.session, label: "confirm()", kind: client, jump: true,
      label_pos: 0.2, label_offset: [0, 12] }
```

Rules the generator applies for you:
- Box height follows the text; lane height follows its content; phase width follows the widest row.
- Phase boundaries get a faint grey dashed vertical line across all lanes (always on, not movable).
- An edge that goes *down* (to a lower lane) starts from the lowest card of the source step
  (request card / link card / badge), so arrows never cut through the cards.
- Edge `kind` sets colour and dashing: sync solid black, async dashed black, return dashed grey,
  internal olive (same platform's internal endpoints), client purple (browser → third party),
  planned green (a call the planned work adds).
- `exit` / `entry` are draw.io fractions (x, y on the box edge). Use them to route a transit arrow
  through an empty corridor beside boxes it is not connected to; `jump: true` draws an arc where two
  lines must cross; `label_pos` (-1..1 along the edge) and `label_offset` (px) move a label off a line.
- Request cards (and their example links) always sit under the step that *makes* the request; the
  receiving step in another lane has no cards.
- A request handled in several stages is a **chain**: ordinary steps in one `row`, numbered
  `3.3`, `3.3.1`, `3.3.2`…, joined by sync edges, each with its own cards. No umbrella box above
  them. Give them widths that line up with the receiver boxes in the lanes above/below (use a
  `spacer` step there), so arrows are straight verticals.
- A call with `planned: true` gets a green request card (a request the planned work adds).
- `y_offset: N` on a step adds N px of empty space above its row (room for an arrow label between lanes).
- `[[KEY]]` anywhere in step text, mark lines (gap/planned/question/blocker/ok) or a call `line`
  renders KEY bold in the tag colour (top-level `tag_color`, default dark purple `#6a1b9a`), e.g. a
  ticket key per change. Top-level `legend_extra` (same markup) is appended to the generated
  legend; the legend grows to fit.
- Marks: `gap` red, `planned` green (a step or call the planned work adds or changes; use
  `kind: planned` on new edges), `blocker` black, `question` yellow, `not_expanded` orange + badge,
  `out_of_scope` grey dashed, `spacer` = invisible column filler.
- Edge labels are at most 5 words (the generator refuses longer ones): a protocol ("REST POST"), an
  event name, a short verb. Everything else is text in a step box. There are no free-floating notes.
- Any step with request/response examples gets a blue link card; the examples live only in the HTML.
- The link cards carry an absolute `file://` path to the HTML companion (draw.io Desktop does not
  open relative links), so a diagram that was moved or cloned to another machine must be regenerated.
- The model is checked before anything is written: a missing key, a duplicate or unknown id (lane,
  phase, step, edge end), an unknown mark or edge kind, or an unquoted numeric `num` stops the run
  with a `model: ...` message. Ids may contain only letters, digits, `.`, `_` and `-`.
- All model text is plain text: `<`, `&` and quotes are shown as typed (only `**bold**`, `` `code` ``
  and `[[KEY]]` are markup). `gen_flow.py <model> --out-dir DIR` writes the outputs elsewhere.

## Limitations

- No automatic arrow routing: an edge between stacked boxes or across lanes runs straight through
  whatever is in between until you set `exit` / `entry` (that is what the review loop is for).
- Box height is estimated from character counts, so a box can come out a line too tall or too short.
- A long word without spaces (or `/`, `_` in a call line) does not wrap and overflows its box: widen the step.
- An edge to or from a `spacer` is rejected; a spacer only reserves a column.
- `render.sh` cuts review crops only by width (three overlapping thirds); `--open` and the default
  draw.io path are macOS-only (elsewhere set `DRAWIO`, crops need `sips` or Pillow).
- `--open` quits a running draw.io Desktop first, so save other open diagrams before using it.
- The `--browser` path sends nothing to a server, but it loads the viewer page from `viewer.diagrams.net`.
