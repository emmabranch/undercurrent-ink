"""
The Salmon Tree: Fraser River Conservation Units as a data-art poster (v2).

Each fish is one Conservation Unit (CU) in the Fraser region.
  shape  = species (tail on the twig, swimming upstream)
  length = median annual spawners counted across surveyed streams, 1995 to 2024 (log scale)
  colour = trend class 1995 to 2024, after multiple-comparison adjustment (as in the BC Salmon Explorer app)
Roots = Fraser streams with a spawner estimate, each year 1995 to 2024.

Data: Pacific Salmon Foundation cleaned NuSEDS v4 (Carturan and Peacock 2026), CC BY 4.0,
derived from Fisheries and Oceans Canada NuSEDS. Trends from bc-salmon-explorer/data/cu_trends.rds.
Branch layout is schematic, not to scale.

Writes tree.html and geometry.json (fish polygons and line obstacles) for the collision check.
"""
import math, csv, json
from svgpathtools import parse_path

W, H = 1200, 1600
MARGIN = 0.04 * W            # 48: outer margin, all sides
BAND_H = 0.06 * H            # 96: colophon band height
BAND_Y = H - MARGIN - BAND_H  # 1456: top of colophon band
MIN_TXT = 0.013 * W          # 15.6: minimum text size
YEAR, POSTER_LICENCE = "2026", "CC BY-NC 4.0"   # poster number is set from the data below (rules 4a and 4b)
PAPER, INK, MUTED = "#F3EEE3", "#111111", "#5A544A"
RED, PINK, PALE = "#C1002D", "#FF89A5", "#FDA4A4"
TREND = {"Declining": "#D93A16", "No clear trend": "#8C8373", "Increasing": "#2340FF"}

cus = {int(float(r["cuid"])): r for r in csv.DictReader(open("/tmp/salmon/fraser_cus.csv"))}
roots = [(int(r["year"]), int(r["streams_counted"])) for r in csv.DictReader(open("/tmp/salmon/fraser_roots.csv"))]

# ---- fish shapes: tail at x=0, snout at x=1, centreline y=0 ------------------
FISH = {
    "Sockeye": "M0,-0.17 L0.17,-0.03 C0.28,-0.12 0.38,-0.33 0.55,-0.33 C0.72,-0.33 0.86,-0.2 1,-0.03 "
               "L0.95,0.04 C0.84,0.13 0.6,0.16 0.42,0.12 C0.3,0.1 0.22,0.06 0.17,0.03 L0,0.17 L0.06,0 Z",
    "Chinook": "M0,-0.15 L0.14,-0.02 C0.3,-0.13 0.55,-0.18 0.78,-0.12 C0.9,-0.09 0.97,-0.04 1,0 "
               "C0.97,0.05 0.86,0.1 0.7,0.11 C0.5,0.13 0.3,0.09 0.14,0.02 L0,0.15 L0.05,0 Z",
    "Coho":    "M0,-0.21 L0.2,-0.03 C0.3,-0.25 0.62,-0.3 0.84,-0.16 C0.94,-0.09 1,-0.02 1,0 "
               "C0.96,0.1 0.72,0.22 0.47,0.2 C0.34,0.18 0.25,0.1 0.2,0.03 L0,0.21 L0.08,0 Z",
    "Chum":    "M0,-0.24 L0.2,-0.03 C0.32,-0.15 0.58,-0.2 0.8,-0.13 C0.92,-0.08 0.98,-0.03 1,0 "
               "C0.96,0.06 0.8,0.13 0.6,0.13 C0.42,0.13 0.28,0.08 0.2,0.03 L0,0.24 L0.13,0 Z",
}
DORSAL = {
    "Sockeye": "M0.5,-0.31 L0.6,-0.42 L0.64,-0.32 Z",
    "Chinook": "M0.48,-0.16 L0.56,-0.27 L0.6,-0.16 Z",
    "Coho":    "M0.5,-0.26 L0.58,-0.37 L0.63,-0.25 Z",
    "Chum":    "M0.5,-0.18 L0.58,-0.29 L0.62,-0.17 Z",
}

def sample(d, n=60):
    p = parse_path(d)
    return [(p.point(i / n).real, p.point(i / n).imag) for i in range(n + 1)]

FISH_PTS = {k: sample(FISH[k], 80) for k in FISH}
DORSAL_PTS = {k: sample(DORSAL[k], 12) for k in DORSAL}

geom = {"fish": [], "lines": []}   # for the collision check

def place(pts, x, y, s, angle):
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    m = -1 if ca < -0.05 else 1   # mirrored, as in fish()
    return [(x + s * (px * ca - m * py * sa), y + s * (px * sa + m * py * ca)) for px, py in pts]

def fish(species, x, y, length, angle, fill, tag=None, twig=None):
    """One fish with its tail at (x, y), pointing along angle (degrees)."""
    s = length
    sy = -s if math.cos(math.radians(angle)) < -0.05 else s   # keep left-facing fish belly-down
    g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle:.1f}) scale({s:.2f},{sy:.2f})">'
    g += f'<path d="{DORSAL[species]}" fill="{fill}" stroke="{INK}" stroke-width="1.2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>'
    g += f'<path d="{FISH[species]}" fill="{fill}" stroke="{INK}" stroke-width="1.4" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>'
    if species == "Chum":   # calico bars
        g += '<path d="M0.45,-0.15 L0.42,0.12 M0.58,-0.16 L0.55,0.13 M0.7,-0.13 L0.68,0.11" stroke="#111" stroke-opacity="0.55" stroke-width="1" vector-effect="non-scaling-stroke" fill="none"/>'
    if species == "Chinook":  # back spots
        for sx, sy in [(0.25, -0.05), (0.35, -0.08), (0.45, -0.11), (0.55, -0.1), (0.65, -0.08)]:
            g += f'<circle cx="{sx}" cy="{sy}" r="0.012" fill="{INK}" fill-opacity="0.7"/>'
    if s >= 18:
        g += f'<circle cx="0.86" cy="-0.04" r="0.025" fill="{INK}"/>'
    g += "</g>"
    if tag is not None:
        geom["fish"].append({"id": tag, "body": place(FISH_PTS[species], x, y, s, angle),
                             "fin": place(DORSAL_PTS[species], x, y, s, angle), "twig": twig})
    return g

def Y(y):
    """Map the v2 layout (1700 tall) onto the v3 frame (1600 tall, with a colophon band)."""
    return 205 + (y - 200) * 0.84

def fish_len(v):
    """Length in px from median spawners, log10 scale (values under 10 drawn at the minimum)."""
    v = max(float(v), 10.0)
    return 21 + (math.log10(v) - 1) * 15.5   # 10 -> 22 px, 1,000,000 -> 104.5 px

# ---- tree layout (schematic) ------------------------------------------------
# nodes: name -> (x, y, parent)
N = {
    "mouth":      (600, Y(1270), None),
    "j_lower":    (600, Y(1150), "mouth"),
    "j_canyon":   (604, Y(1000), "j_lower"),
    "j_lytton":   (598, Y(900), "j_canyon"),
    "j_mid":      (592, Y(760), "j_lytton"),
    "j_quesnel":  (596, Y(630), "j_mid"),
    "j_pg":       (590, Y(480), "j_quesnel"),
    "j_thompson": (750, Y(860), "j_lytton"),
    "j_kamloops": (900, Y(760), "j_thompson"),
    "j_nechako":  (470, Y(420), "j_pg"),
}
# label, from node, cluster point, fan start/end angle (deg, screen), twig radius, cuids, label (dx, dy, anchor)
G = [
    ("Lower Fraser",          "j_lower",    (300, Y(1145)), (125, 255), 70, [302, 303, 304, 306, 307, 701, 750], (24, 24, "start")),
    ("Pitt",                  "j_lower",    (715, Y(1080)), (-45, -5), 40, [305, 715, 742], (20, 24, "start")),
    ("Harrison and Lillooet", "j_lower",    (880, Y(1160)), (-30, 45), 54, [713, 714, 716, 745], (-14, 28, "end")),
    ("Chilliwack",            "j_lower",    (770, Y(1235)), (0, 40), 38, [711, 712], (-16, 26, "end")),
    ("Fraser Canyon",         "j_canyon",   (418, Y(915)),  (195, 250), 44, [308, 718, 705], (18, 24, "start")),
    ("Lower Thompson",        "j_thompson", (830, Y(930)),  (-70, -20), 38, [317, 707], (-14, 26, "end")),
    ("South Thompson",        "j_kamloops", (1015, Y(910)), (-10, 45), 48, [313, 314, 708, 740], (-24, -22, "end")),
    ("Shuswap",               "j_kamloops", (1010, Y(680)), (-45, 20), 50, [315, 316, 738, 739], (-12, 30, "end")),
    ("Adams",                 "j_kamloops", (1000, Y(560)), (-95, -45), 42, [333, 760, 761], (-22, 30, "end")),
    ("North Thompson",        "j_kamloops", (865, Y(595)),  (-115, -65), 42, [318, 319, 709, 752], (-14, 26, "end")),
    ("Seton and Anderson",    "j_mid",      (700, Y(735)),  (-60, -15), 36, [719, 729], (-4, 26, "middle")),
    ("Middle Fraser",         "j_mid",      (300, Y(780)),  (135, 235), 62, [309, 310, 311, 749, 753], (22, 24, "start")),
    ("Quesnel",               "j_quesnel",  (700, Y(560)),  (-95, -70), 30, [728], (-4, 26, "middle")),
    ("Chilcotin",             "j_quesnel",  (380, Y(590)),  (170, 205), 42, [721, 734], (20, 24, "start")),
    ("Stuart",                "j_nechako",  (290, Y(470)),  (155, 225), 42, [731, 732], (20, 24, "start")),
    ("Nechako",               "j_nechako",  (430, Y(350)),  (-170, -120), 40, [725, 727], (16, 24, "start")),
    ("Upper Fraser",          "j_pg",       (690, Y(325)),  (-95, -55), 34, [312], (14, 24, "start")),
    ("Bowron",                "j_pg",       (800, Y(380)),  (-80, -60), 32, [735], (-4, 26, "middle")),
]

down = {k: 0 for k in N}
def add_up(node, n):
    while node:
        down[node] += n
        node = N[node][2]
for g in G:
    add_up(g[1], len(g[5]))

def bw(n):
    return 1.6 + 1.25 * math.sqrt(n)

def curve(x0, y0, x1, y1):
    return (f"M{x0:.1f},{y0:.1f} C{x0 + (x1-x0)*0.15:.1f},{y0 + (y1-y0)*0.7:.1f} "
            f"{x1 - (x1-x0)*0.55:.1f},{y1 - (y1-y0)*0.05:.1f} {x1:.1f},{y1:.1f}")

def line_obstacle(d, width, tag):
    geom["lines"].append({"id": tag, "pts": sample(d, 40), "w": width})

out = []
el = out.append

el(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
 <filter id="grain" x="0" y="0" width="100%" height="100%">
   <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>
   <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.2  0 0 0 0.22 0"/>
 </filter>
 <filter id="mottle" x="0" y="0" width="100%" height="100%">
   <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="3" seed="3"/>
   <feColorMatrix values="0 0 0 0 0.55  0 0 0 0 0.45  0 0 0 0 0.3  0 0 0 0.10 0"/>
 </filter>
</defs>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<rect width="{W}" height="{H}" filter="url(#mottle)"/>

''')
for d in [f"M{MARGIN},{MARGIN} L{W-MARGIN},{MARGIN} L{W-MARGIN},{BAND_Y} L{MARGIN},{BAND_Y} Z"]:
    line_obstacle(d, 2, "frame")   # invisible: margin and top of colophon band

# ---- title -------------------------------------------------------------------
N_CU = len(cus)
POSTER_NO = N_CU   # No. 52: one per Conservation Unit on the tree
N_DEC = sum(r["trend_class"] == "Declining" for r in cus.values())
el(f'<text x="64" y="128" font-family="Cinzel" font-weight="700" font-size="80" fill="{RED}" letter-spacing="4">THE SALMON TREE</text>')
el(f'<text x="66" y="172" font-family="Cormorant" font-weight="600" font-size="30" fill="{INK}">Spawner trends in {N_CU} Fraser River Conservation Units, 1995 to 2024</text>')
el(f'<text x="66" y="206" font-family="Cinzel" font-weight="700" font-size="19" fill="{RED}" letter-spacing="1.5">{N_DEC} OF {N_CU} SHOW A STATISTICALLY SIGNIFICANT DECLINE</text>')

# ---- roots: streams counted each year --------------------------------------
mx, my = N["mouth"][0], N["mouth"][1]
a0, a1, scale, ref = 38, 142, 0.3, 400
for i, (yr, n) in enumerate(roots):
    a = math.radians(a1 - (a1 - a0) * i / (len(roots) - 1))   # 1995 left, 2024 right
    L = n * scale
    x2, y2 = mx + L * math.cos(a), my + L * math.sin(a)
    d = f"M{mx},{my} Q{mx + L*0.35*math.cos(a):.1f},{my + L*0.6*math.sin(a):.1f} {x2:.1f},{y2:.1f}"
    el(f'<path d="{d}" stroke="{RED}" stroke-opacity="0.75" stroke-width="1.3" fill="none"/>')
    el(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="2.6" fill="{RED}"/>')
    line_obstacle(d, 2, f"root{yr}")
    y_first, y_last = roots[0][0], roots[-1][0]
    y_peak = max(roots, key=lambda t: t[1])[0]
    if yr in (y_first, y_peak, y_last):
        anchor = "end" if yr == y_first else "start" if yr == y_last else "middle"
        lx = x2 + (-10 if yr == y_first else 10 if yr == y_last else 0)
        ly = y2 + (6 if yr != y_peak else 26)
        lab = f"{yr}: {n} streams" + (" (peak)" if yr == y_peak else "")
        el(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" font-family="Space Mono" font-size="16" fill="{INK}">{lab}</text>')
el(f'<text x="{mx}" y="{my + 206}" text-anchor="middle" font-family="Cinzel" font-weight="700" font-size="20" fill="{RED}" letter-spacing="3">TO THE SEA</text>')
el(f'<text x="{mx}" y="{my + 230}" text-anchor="middle" font-family="Cormorant" font-style="italic" font-size="18" fill="{INK}">Roots: Fraser streams with a spawner count, each year</text>')

# ---- branches ---------------------------------------------------------------
for k, (x, y, p) in N.items():
    if p is None:
        continue
    d = curve(N[p][0], N[p][1], x, y)
    el(f'<path d="{d}" stroke="{RED}" stroke-width="{bw(down[k]):.1f}" fill="none" stroke-linecap="round"/>')
    line_obstacle(d, bw(down[k]), f"branch:{k}")
el(f'<path d="M{mx},{my} L{mx},{N["j_lower"][1]}" stroke="{RED}" stroke-width="{bw(52):.1f}" stroke-linecap="round"/>')

fish_svg, twig_svg, labels = [], [], []
for label, frm, (cx, cy), (aa, ab), R, ids, loff in G:
    fx, fy = N[frm][0], N[frm][1]
    d = curve(fx, fy, cx, cy)
    el(f'<path d="{d}" stroke="{RED}" stroke-width="{bw(len(ids)):.1f}" fill="none" stroke-linecap="round"/>')
    line_obstacle(d, bw(len(ids)), f"branch:{label}")
    k = len(ids)
    ids_sorted = sorted(ids, key=lambda i: float(cus[i]["med_spawners_1995_2024"]))
    order = []
    for j, i in enumerate(ids_sorted):        # biggest fish in the middle of the fan
        if j % 2 == 0: order.append(i)
        else: order.insert(0, i)
    # widen the fan (and lengthen twigs) until no two fish in this group overlap
    from shapely.geometry import Polygon
    def trial(aa, ab, R):
        polys, spots = [], []
        for j, cid in enumerate(order):
            a = (aa + ab) / 2 if k == 1 else aa + (ab - aa) * j / (k - 1)
            ar = math.radians(a)
            tx, ty = cx + R * math.cos(ar), cy + R * math.sin(ar)
            r = cus[cid]; L = fish_len(r["med_spawners_1995_2024"])
            polys.append(Polygon(place(FISH_PTS[r["species"]], tx, ty, L, a)).buffer(0).union(
                Polygon(place(DORSAL_PTS[r["species"]], tx, ty, L, a)).buffer(0)))
            spots.append((cid, tx, ty, a, L))
        ok = all(not polys[i].buffer(7).intersects(polys[j]) for i in range(k) for j in range(i + 1, k))
        return ok, spots
    for step in range(40):
        ok, spots = trial(aa, ab, R)
        if ok: break
        mid, half = (aa + ab) / 2, (ab - aa) / 2
        half = min(half + 3, 110)
        aa, ab, R = mid - half, mid + half, R + 2
    for cid, tx, ty, a, L in spots:
        twig = f"M{cx},{cy} L{tx:.1f},{ty:.1f}"
        twig_svg.append(f'<path d="{twig}" stroke="{RED}" stroke-opacity="0.8" stroke-width="1"/>')
        line_obstacle(twig, 1, f"twig:{cid}")
        r = cus[cid]
        fish_svg.append(fish(r["species"], tx, ty, L, a, TREND[r["trend_class"]], tag=cid, twig=f"twig:{cid}"))
    print(f"{label}: fan {aa:.0f} to {ab:.0f}, R {R}")
    twig_svg.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{RED}"/>')
    labels.append((label, cx, cy, loff))
out += twig_svg + fish_svg
# place each tributary label at the first candidate spot that touches no fish, line, or earlier label
from shapely.geometry import Polygon as _P, LineString as _L, box as _box
_obst = [_P(f["body"]).buffer(4) for f in geom["fish"]] + [_P(f["fin"]).buffer(4) for f in geom["fish"]]
_obst += [_L(l["pts"]).buffer(l["w"] / 2 + 3) for l in geom["lines"]]
_placed = []
CANDS = [(-30, -14, "end"), (30, -14, "start"), (0, 28, "middle"), (0, -14, "middle"), (18, 24, "start"), (-18, 24, "end"), (16, -10, "start"),
         (-16, -10, "end"), (0, 44, "middle"), (24, 6, "start"), (-24, 6, "end"), (0, -30, "middle")]
CANDS += [(dx, dy, anc) for dy in (-46, -30, 0, 30, 46, 62) for dx, anc in ((-40, "end"), (-60, "end"), (0, "middle"), (40, "start"))]
FORCE = {"Lower Thompson": (-6, 30, "middle"), "South Thompson": (-6, 34, "end")}
for label, cx, cy, pref in labels:
    w = len(label) * 8.4
    for dx, dy, anchor in ([FORCE[label]] if label in FORCE else [pref] + CANDS):
        x0 = cx + dx - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        bb = _box(x0, cy + dy - 12, x0 + w, cy + dy + 3)
        if not any(bb.intersects(o) for o in _obst + _placed):
            break
    else:
        print("no clean spot for", label)
    _placed.append(bb.buffer(2))
    el(f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anchor}" font-family="Cormorant" font-style="italic" font-weight="600" font-size="17" fill="{INK}">{label}</text>')

# ---- notable fish: three callouts, numbers generated from the data -----------
def pct_txt(cid):
    r = cus[cid]; p = float(r["pct_change"])
    word = "up" if p > 0 else "down"
    return f"{word} {abs(round(p))}% a year"
def med_txt(cid):
    return f"{round(float(cus[cid]['med_spawners_1995_2024']), -2):,.0f}"
largest = max(cus, key=lambda c: float(cus[c]["med_spawners_1995_2024"]))
steepest = min(cus, key=lambda c: float(cus[c]["pct_change"]))
big_up = max((c for c in cus if cus[c]["trend_class"] == "Increasing"), key=lambda c: float(cus[c]["med_spawners_1995_2024"]))
DISPLAY = {701: "Lower Fraser chum", 745: "Harrison River sockeye", 713: "Harrison downstream sockeye"}
NOTES = [
    (largest,  DISPLAY.get(largest, cus[largest]["cu_name"]),   f"Largest run, {pct_txt(largest)}"),
    (big_up,   DISPLAY.get(big_up, cus[big_up]["cu_name"]),     f"Largest increasing run, {pct_txt(big_up)}"),
    (steepest, DISPLAY.get(steepest, cus[steepest]["cu_name"]), f"Steepest decline, {pct_txt(steepest)}"),
]
import math as _m
for n, (cid, title, line) in enumerate(NOTES, 1):
    f = next(f for f in geom["fish"] if f["id"] == cid)
    poly = _P(f["body"])
    c = poly.centroid
    best = None
    for rr in (0, 8, 16, 26):
        for ang in range(0, 360, 20):
            for step in range(1, 200):
                px = c.x + step * _m.cos(_m.radians(ang)); py = c.y + step * _m.sin(_m.radians(ang))
                if not poly.buffer(15 + rr).contains(_P([(px, py), (px+0.1, py), (px, py+0.1)])):
                    break
            dot = _P([(px + 13 * _m.cos(t / 8 * _m.pi), py + 13 * _m.sin(t / 8 * _m.pi)) for t in range(16)])
            if not any(dot.intersects(o) for o in _obst + _placed):
                best = (px, py); break
        if best: break
    px, py = best
    _placed.append(_P([(px + 15 * _m.cos(t / 8 * _m.pi), py + 15 * _m.sin(t / 8 * _m.pi)) for t in range(16)]))
    el(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="12" fill="{PAPER}" stroke="{INK}" stroke-width="1.4"/>')
    el(f'<text x="{px:.1f}" y="{py + 6:.1f}" text-anchor="middle" font-family="Cinzel" font-weight="700" font-size="17" fill="{INK}">{n}</text>')

px0, py0 = 862, 250
el(f'<text x="{px0}" y="{py0}" font-family="Cinzel" font-weight="700" font-size="20" fill="{RED}" letter-spacing="2">NOTABLE FISH</text>')
yy = py0 + 36
for n, (cid, title, line) in enumerate(NOTES, 1):
    el(f'<circle cx="{px0 + 11}" cy="{yy - 6}" r="11" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>')
    line_obstacle(f"M{px0},{yy-6} A11,11 0 1 0 {px0+22},{yy-6} A11,11 0 1 0 {px0},{yy-6}", 3, f"panelcircle{n}")
    el(f'<text x="{px0 + 11}" y="{yy}" text-anchor="middle" font-family="Cinzel" font-weight="700" font-size="16" fill="{INK}">{n}</text>')
    el(f'<text x="{px0 + 30}" y="{yy}" font-family="Cormorant" font-weight="700" font-size="17" fill="{INK}">{title}</text>')
    el(f'<text x="{px0 + 30}" y="{yy + 20}" font-family="Cormorant" font-style="italic" font-size="17" fill="{INK}">{line}</text>')
    yy += 52

# ---- key ---------------------------------------------------------------------
KY = 1236          # top row of the key
hx = 64
el(f'<text x="{hx}" y="{KY}" font-family="Cinzel" font-weight="700" font-size="20" fill="{RED}" letter-spacing="2">HOW TO READ</text>')
el(f'<text x="{hx}" y="{KY+26}" font-family="Cormorant" font-size="18" fill="{INK}">Each fish is one Conservation Unit,</text>')
el(f'<text x="{hx}" y="{KY+46}" font-family="Cormorant" font-size="18" fill="{INK}">swimming upstream from its tributary.</text>')
sy = KY + 82
for i, sp in enumerate(["Sockeye", "Chinook", "Coho", "Chum"]):
    el(fish(sp, hx + i * 86, sy, 50, 0, PALE))
    el(f'<text x="{hx + i*86 + 25}" y="{sy + 40}" text-anchor="middle" font-family="Space Mono" font-size="16" fill="{INK}">{sp}</text>')
# colour key under the species row
cy0 = sy + 82
for i, (t, col) in enumerate(TREND.items()):
    x0 = hx + [0, 134, 310][i]
    el(f'<rect x="{x0}" y="{cy0 - 13}" width="20" height="14" fill="{col}" stroke="{INK}" stroke-width="1"/>')
    el(f'<text x="{x0 + 27}" y="{cy0}" font-family="Space Mono" font-size="16" fill="{INK}">{t}</text>')

kx = 850
el(f'<text x="{kx}" y="{KY}" font-family="Cinzel" font-weight="700" font-size="20" fill="{RED}" letter-spacing="2">SIZE AND COLOUR</text>')
ky = KY + 40
xs = [kx, kx + 60, kx + 160]
for i, v in enumerate([100, 10_000, 1_000_000]):
    L = fish_len(v)
    el(fish("Chinook", xs[i], ky, L, 0, PAPER))
    el(f'<text x="{xs[i] + L/2:.0f}" y="{ky + 30}" text-anchor="middle" font-family="Space Mono" font-size="16" fill="{INK}">{v:,}</text>')
for i, t in enumerate(["Length: median spawners counted a", "year, 1995 to 2024 (log scale)",
                       "Colour: trend from mixed-effects", "models, adjusted for multiple", "comparisons. Branches are schematic."]):
    el(f'<text x="{kx}" y="{ky + 58 + i*20 + (8 if i >= 2 else 0)}" font-family="Cormorant" font-style="italic" font-size="17.5" fill="{INK}">{t}</text>')

# ---- colophon band (Undercurrent frame) ----------------------------------------
LOGO = open("/tmp/salmon/logo_horizontal.svg").read()
LOGO = LOGO.replace('<svg viewBox="0 0 900 220" xmlns="http://www.w3.org/2000/svg" xmlns:c2pa="http://c2pa.org/manifest">', "", 1)
LOGO = LOGO[: LOGO.rfind("</svg>")]
import re as _re
LOGO = _re.sub(r"<metadata>.*?</metadata>", "", LOGO, flags=_re.S)
BAND_INK = "#2A3590"
def colophon():
    by = BAND_Y + BAND_H / 2
    fam = "DM Mono"
    lines = ["Data: Pacific Salmon Foundation, cleaned NuSEDS v4", "(Carturan and Peacock 2026), CC BY 4.0, from DFO", "NuSEDS. Data as of 20 Feb 2026."]
    for i, t in enumerate(lines):
        el(f'<text x="{MARGIN}" y="{by - 14 + i*20:.1f}" font-family="{fam}" font-size="15.6" fill="{BAND_INK}" role="colophon">{t}</text>')
    for i, t in enumerate(["Emma Branch", f"No. {POSTER_NO} · {YEAR}", POSTER_LICENCE]):
        el(f'<text x="{W/2}" y="{by - 14 + i*20:.1f}" text-anchor="middle" font-family="{fam}" font-size="15.6" fill="{BAND_INK}">{t}</text>')
    lw = 0.12 * W; lh = lw * 220 / 900
    el(f'<svg x="{W - MARGIN - lw:.1f}" y="{by - lh/2:.1f}" width="{lw:.1f}" height="{lh:.1f}" viewBox="0 0 900 220">{LOGO}</svg>')

def footer():
    colophon()
    el(f'<rect width="{W}" height="{H}" filter="url(#grain)" style="mix-blend-mode:multiply" pointer-events="none"/>')
    el("</svg>")

def write():
    footer()
    svg = "\n".join(out)
    fonts = "".join(f"@font-face{{font-family:'{n}';src:url('fonts/{f}');{extra}}}" for n, f, extra in [
        ("Cinzel", "Cinzel.ttf", "font-weight:400 900;"), ("Cormorant", "Cormorant.ttf", "font-weight:300 700;"),
        ("Cormorant", "Cormorant-Italic.ttf", "font-style:italic;font-weight:300 700;"),
        ("Space Mono", "SpaceMono-Regular.ttf", ""), ("DM Mono", "DMMono-Regular.ttf", "")])
    js = """<script>document.fonts.ready.then(()=>{const r=[...document.querySelectorAll('text')].map(t=>{const b=t.getBBox();return [b.x,b.y,b.width,b.height,t.textContent.slice(0,40),parseFloat(t.getAttribute('font-size'))]});const p=document.createElement('pre');p.id='bbox';p.style.display='none';p.textContent=JSON.stringify(r);document.body.appendChild(p);});</script>"""
    open("/tmp/salmon/tree3.html", "w").write(f"<!doctype html><html><head><meta charset='utf-8'><style>{fonts}html,body{{margin:0;background:{PAPER}}}</style></head><body>{svg}{js}</body></html>")
    json.dump(geom, open("/tmp/salmon/geometry3.json", "w"))

if __name__ == "__main__":
    write()
    print("ok")
