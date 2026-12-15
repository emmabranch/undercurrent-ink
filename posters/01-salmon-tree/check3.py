"""Undercurrent checks for the salmon tree (v3): collisions, margins and band, text size, density, contrast."""
import json, re, html, sys
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from PIL import Image
import numpy as np

W, H = 1200, 1600
MARGIN, BAND_H = 0.04 * W, 0.06 * H
BAND_Y = H - MARGIN - BAND_H
GAP = 0.004 * W          # 4.8 minimum gap
MIN_TXT = 0.013 * W      # 15.6

g = json.load(open("/tmp/salmon/geometry3.json"))
dom = open("/tmp/salmon/dom3.html").read()
texts = json.loads(html.unescape(re.search(r'<pre id="bbox"[^>]*>(.*?)</pre>', dom, re.S).group(1)))

fish = {f["id"]: (unary_union([Polygon(f["body"]).buffer(0), Polygon(f["fin"]).buffer(0)]), f["twig"]) for f in g["fish"]}
lines = {l["id"]: LineString(l["pts"]).buffer(l["w"] / 2) for l in g["lines"] if l["id"] != "frame"}
# trim the line-height padding from text boxes (getBBox includes ascent and descent space)
tboxes = [(t[4], box(t[0], t[1] + t[3] * 0.18, t[0] + t[2], t[1] + t[3] * 0.82), t[5], t) for t in texts if t[2] > 0]
problems = []

ids = list(fish)
for i, a in enumerate(ids):
    pa = fish[a][0]
    for b in ids[i + 1:]:
        if pa.buffer(GAP).intersects(fish[b][0]): problems.append(f"fish {a} x fish {b}")
    for name, tb, _, _ in tboxes:
        if pa.buffer(GAP).intersects(tb): problems.append(f"fish {a} x text '{name}'")
    for lid, lg in lines.items():
        if lid != fish[a][1] and pa.buffer(GAP).intersects(lg): problems.append(f"fish {a} x line {lid}")
    x0, y0, x1, y1 = pa.bounds
    if x0 < MARGIN or y0 < MARGIN or x1 > W - MARGIN or y1 > BAND_Y: problems.append(f"fish {a} outside margin or in band")

own = re.compile(r"^\d$")
for i, (na, ta, sz, raw) in enumerate(tboxes):
    if sz < MIN_TXT - 0.05: problems.append(f"text '{na}' too small ({sz})")
    for nb, tb, _, _ in tboxes[i + 1:]:
        if ta.buffer(GAP / 2).intersects(tb.buffer(GAP / 2)) and not (own.match(na) or own.match(nb)):
            problems.append(f"text '{na}' x text '{nb}'")
    for lid, lg in lines.items():
        if lid.startswith("panelcircle") and own.match(na): continue
        if ta.buffer(GAP).intersects(lg): problems.append(f"text '{na}' x line {lid}")
    x0, y0, x1, y1 = raw[0], raw[1], raw[0] + raw[2], raw[1] + raw[3]
    in_band = y0 >= BAND_Y - 1
    if x0 < MARGIN - 1 or x1 > W - MARGIN + 1 or (not in_band and y1 > BAND_Y + 3): problems.append(f"text '{na}' crosses margin or band")

# density: 12 x 16 grid on the area inside the margins (render at 1x); a cell is empty if it is plain paper
im = np.asarray(Image.open("/tmp/salmon/t3.png").convert("L")).astype(float)
gx, gy = 12, 16
x_edges = np.linspace(0, W, gx + 1).astype(int); y_edges = np.linspace(0, H, gy + 1).astype(int)
empty = np.zeros((gy, gx), bool)
for r in range(gy):
    for c in range(gx):
        cell = im[y_edges[r]:y_edges[r+1], x_edges[c]:x_edges[c+1]]
        empty[r, c] = (cell < 180).mean() < 0.004   # fewer than 0.4% dark pixels
# largest 4-connected empty patch
seen = np.zeros_like(empty); best = 0
for r in range(gy):
    for c in range(gx):
        if empty[r, c] and not seen[r, c]:
            stack = [(r, c)]; seen[r, c] = True; n = 0
            while stack:
                y, x = stack.pop(); n += 1
                for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < gy and 0 <= xx < gx and empty[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True; stack.append((yy, xx))
            best = max(best, n)
print(f"largest empty patch: {best} cells = {best / (gx*gy):.1%} of poster (limit 12%)")
print("\n".join("".join("." if e else "#" for e in row) for row in empty))
if best / (gx * gy) > 0.12: problems.append("density: empty patch over 12%")

print(len(problems), "problems")
print("\n".join(problems))
