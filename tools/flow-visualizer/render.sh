#!/usr/bin/env bash
# Usage: render.sh <flow.yaml> [--open] [--browser]  (model -> .drawio + html + PNG + review crops; --browser skips the PNG and writes viewer URLs)
set -euo pipefail
MODEL="${1:?usage: render.sh <flow.yaml> [--open] [--browser]}"; shift || true
OPEN=""; BROWSER=""
for a in "$@"; do case "$a" in --open) OPEN=1;; --browser) BROWSER=1;; *) echo "unknown option: $a"; exit 2;; esac; done
HERE="$(cd "$(dirname "$0")" && pwd)"
DRAWIO="${DRAWIO:-/Applications/draw.io.app/Contents/MacOS/draw.io}"

python3 -c "import yaml" 2>/dev/null || { echo "PREFLIGHT FAIL: python3 with PyYAML required (pip install pyyaml)"; exit 2; }
if [ -z "$BROWSER" ] && [ ! -x "$DRAWIO" ]; then
  echo "PREFLIGHT FAIL: draw.io Desktop not found at $DRAWIO."
  echo "  Install it: https://github.com/jgraph/drawio-desktop/releases (or set DRAWIO=<path to the binary>)."
  echo "  Browser fallback (lower quality, only with the user's consent): render.sh <model> --browser"
  exit 2
fi

[ -f "$MODEL" ] || { echo "model not found: $MODEL"; exit 2; }
OUT_DIR="$(cd "$(dirname "$MODEL")" && pwd)"
python3 "$HERE/gen_flow.py" "$MODEL"
NAME="$(python3 -c "import yaml,sys,os; m=yaml.safe_load(open(sys.argv[1])); print(m.get('name') or os.path.splitext(os.path.basename(sys.argv[1]))[0])" "$MODEL")"
DIA="$OUT_DIR/$NAME.drawio"
PNG="$OUT_DIR/$NAME.drawio.png"

if [ -n "$BROWSER" ]; then
  URLS="$OUT_DIR/$NAME.viewer-url.txt"
  python3 "$HERE/drawio_url.py" "$DIA" > "$URLS"
  echo "browser mode: no PNG. URLs in $URLS"
  echo "  viewer (screenshot this with Playwright, fullPage, viewport ~5000x2600 -> $PNG):"
  sed -n 's/^viewer: //p' "$URLS" | cut -c1-120; echo "  ..."
  exit 0
fi

rm -f "$PNG"
"$DRAWIO" -x -f png -e -s 1.5 -b 20 -o "$PNG" "$DIA" 2>&1 | grep -v -i "gpu\|os_crypt\|electron" | tail -1 || true
[ -s "$PNG" ] || { echo "RENDER FAIL: draw.io did not write $PNG (run it by hand to see why: \"$DRAWIO\" -x -f png -o out.png \"$DIA\")"; exit 1; }

# review crops: the whole image is too big to inspect at once; one crop per third (sips = macOS; elsewhere use PIL)
CROPS="$OUT_DIR/.review"; mkdir -p "$CROPS"; rm -f "$CROPS"/*.png
if command -v sips >/dev/null 2>&1; then
  W=$(sips -g pixelWidth "$PNG" | awk 'END{print $2}'); H=$(sips -g pixelHeight "$PNG" | awk 'END{print $2}')
  for i in 0 1 2; do
    cp "$PNG" "$CROPS/part$i.png"
    sips -c "$H" $((W*40/100)) --cropOffset 1 $((W*i*30/100 + 1)) "$CROPS/part$i.png" >/dev/null
  done
else
  python3 - "$PNG" "$CROPS" <<'PY' || echo "no sips and no PIL: review the full PNG instead of crops"
import sys
from PIL import Image
png, crops = sys.argv[1], sys.argv[2]
im = Image.open(png); W, H = im.size
for i in range(3):
    x = W * i * 30 // 100
    im.crop((x, 0, min(W, x + W * 40 // 100), H)).save(f"{crops}/part{i}.png")
PY
fi
W=$(python3 -c "import struct,sys; f=open(sys.argv[1],'rb'); f.seek(16); print(struct.unpack('>I', f.read(4))[0])" "$PNG")
H=$(python3 -c "import struct,sys; f=open(sys.argv[1],'rb'); f.seek(20); print(struct.unpack('>I', f.read(4))[0])" "$PNG")
echo "png: $PNG (${W}x${H}); review crops: $CROPS/part{0,1,2}.png"
[ -n "$OPEN" ] && ! command -v osascript >/dev/null 2>&1 && { echo "--open is macOS-only: open $DIA by hand"; exit 0; }
[ -n "$OPEN" ] && { osascript -e 'tell application "draw.io" to quit' 2>/dev/null; sleep 1; rm -f "$OUT_DIR"/.\$*.dtmp; open -a draw.io "$DIA"; }
exit 0
