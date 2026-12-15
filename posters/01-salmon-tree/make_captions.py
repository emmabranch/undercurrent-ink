"""Instagram and Reddit captions for undercurrent.ink No. 52, The salmon tree. Numbers come from the data files."""
import csv
from collections import Counter
from docx import Document
from docx.shared import Pt

cus = {int(float(r["cuid"])): r for r in csv.DictReader(open("/tmp/salmon/fraser_cus.csv"))}
roots = [(int(r["year"]), int(r["streams_counted"])) for r in csv.DictReader(open("/tmp/salmon/fraser_roots.csv"))]
n = len(cus)
cls = Counter(r["trend_class"] for r in cus.values())
first, last = roots[0], roots[-1]
peak = max(roots, key=lambda t: t[1])
THOMPSON = [317, 707, 313, 314, 708, 740, 315, 316, 738, 739, 333, 760, 761, 318, 319, 709, 752]
LOWER = [302, 303, 304, 306, 307, 701, 750]
th = Counter(cus[i]["trend_class"] for i in THOMPSON)
th_inc_species = sorted({cus[i]["species"].lower() for i in THOMPSON if cus[i]["trend_class"] == "Increasing"})
lo = Counter(cus[i]["trend_class"] for i in LOWER)

def trend(cid):
    r = cus[cid]
    p, lo_, hi = float(r["pct_change"]), float(r["pct_low"]), float(r["pct_high"])
    word = "increasing" if p > 0 else "declining"
    a, b = sorted([abs(round(lo_)), abs(round(hi))])
    return f"{word} about {abs(round(p))}% a year (95% CI {a} to {b})"

def med(cid):
    return f"{round(float(cus[cid]['med_spawners_1995_2024']), -2):,.0f}"

CREDIT = ("Data: Pacific Salmon Foundation, cleaned spawner survey data v4 (Carturan and Peacock 2026), "
          "CC BY 4.0, derived from Fisheries and Oceans Canada NuSEDS.")
CAVEAT = ("Counts cover surveyed streams only, and survey effort changed over time, so these are trends in "
          "counted spawners, not total abundance. The branches are schematic, not a map.")

ig_main = f"""No. 52 · The salmon tree

The Fraser River, drawn as a tree. Each fish is one salmon Conservation Unit: a group that spawns in its own place and time, and would be unlikely to come back on its own if lost. Shape shows the species, length shows how many spawners are counted in a typical year, and colour shows the trend from 1995 to 2024.

{cls['Declining']} of the {n} Conservation Units with enough data show a statistically significant decline. {cls['Increasing']} show an increase, and {cls['No clear trend']} show no clear trend.

The roots are the record keepers: the number of Fraser streams with a spawner count each year. That was {first[1]} in {first[0]}, a peak of {peak[1]} in {peak[0]}, and {last[1]} in {last[0]}.

{CAVEAT}

{CREDIT}

No. 52 because there are 52 Conservation Units on the tree.

Swipe for a closer look. The full poster lives at undercurrent.ink

Poster: CC BY-NC 4.0: share with credit, not for sale.

#dataart #dataviz #datavisualization #salmon #wildsalmon #fraserriver #britishcolumbia #sockeye #undercurrentink"""

slides = [
    ("Slide 1: the poster", f"The whole tree: {n} Conservation Units across 18 tributaries of the Fraser, 1995 to 2024."),
    ("Slide 2: how to read it", "Shape is the species: sockeye, chinook, coho, or chum. Length is the median number of spawners counted a year, on a log scale. Colour is the trend from mixed-effects models, adjusted for multiple comparisons."),
    ("Slide 3: Lower Fraser", f"Near the mouth. The biggest fish on the tree is Lower Fraser chum, with a median of about {med(701)} spawners counted a year, {trend(701)}. Of the {len(LOWER)} Lower Fraser units, {lo['No clear trend']} show no clear trend."),
    ("Slide 4: Thompson", f"The Thompson branch holds {len(THOMPSON)} Conservation Units: {th['Declining']} declining, {th['No clear trend']} with no clear trend, and {th['Increasing']} increasing (both {th_inc_species[0]})."),
    ("Slide 5: Harrison", f"Harrison River sockeye are {trend(745)}. Their neighbours, the Harrison downstream-migrating late sockeye, have the steepest decline on the tree, {trend(713)}."),
]

story = "No. 52 · The salmon tree. Each fish is a Fraser salmon Conservation Unit. Full poster at undercurrent.ink (add a link sticker)."

reddit_posts = [
    ("r/dataisbeautiful (check the rules: [OC] in the title, and OP must comment with the data source and tools) (verify)",
     f"[OC] The salmon tree: spawner trends in {n} Fraser River salmon Conservation Units, 1995 to 2024"),
    ("r/britishcolumbia (verify rules)",
     f"I drew the Fraser River as a salmon tree: {cls['Declining']} of {n} salmon Conservation Units show a significant decline since 1995"),
    ("r/salmon or r/Fishing (verify rules and whether data art is welcome)",
     f"The salmon tree: {n} Fraser salmon populations, their size, and their 1995 to 2024 trends"),
]
reddit_body = f"""Each fish is one salmon Conservation Unit in the Fraser River system, placed on a schematic tree of its tributaries.

How to read it:
- Shape = species (sockeye, chinook, coho, chum)
- Length = median spawners counted a year, 1995 to 2024 (log scale)
- Colour = trend from mixed-effects log-linear models fitted to each Conservation Unit, with p-values adjusted for multiple comparisons
- Roots = Fraser streams with a spawner count each year ({first[1]} in {first[0]}, peak of {peak[1]} in {peak[0]}, {last[1]} in {last[0]})

Results: {cls['Declining']} of {n} show a statistically significant decline, {cls['Increasing']} an increase, and {cls['No clear trend']} no clear trend. The steepest decline is Harrison downstream-migrating late sockeye, {trend(713)}. The largest of the increasing runs is Harrison River sockeye, {trend(745)}.

Caveats: {CAVEAT}

{CREDIT}
Tools: Python (svgpathtools, shapely), hand-built SVG, rendered with headless Chrome. An automated check makes sure no fish touches another fish, line, or label.

Made by Emma Branch. Poster licence: CC BY-NC 4.0 (share with credit, not for sale). More posters at undercurrent.ink"""

def doc(title, blocks, path):
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    d.add_heading(title, level=1)
    for kind, head, text in blocks:
        if head: d.add_heading(head, level=2)
        for para in text.split("\n\n"):
            d.add_paragraph(para)
    d.save(path)

base = "/mnt/project-files/undercurrent/social/52 The salmon tree"
doc("Instagram: No. 52 The salmon tree",
    [("h", "Main caption", ig_main)] + [("h", h, t) for h, t in slides] +
    [("h", "Story (story_1080x1920.png)", story),
     ("h", "Notes", "Post as a 3:4 carousel in slide order. Each slide caption goes on its own slide. Tag nobody without asking first.")],
    f"{base}/instagram/instagram_captions.docx")
doc("Reddit: No. 52 The salmon tree",
    [("h", "Image", "Upload 52_salmon-tree_reddit.png (3000 × 4000).")] +
    [("h", sub, f"Title: {t}") for sub, t in reddit_posts] +
    [("h", "Post text (or OP comment where text posts aren't allowed)", reddit_body)],
    f"{base}/reddit/reddit_post.docx")
open(f"{base}/captions_preview.md", "w").write("# Instagram\n\n" + ig_main + "\n\n" + "\n\n".join(f"**{h}**: {t}" for h, t in slides)
    + "\n\n**Story**: " + story + "\n\n# Reddit\n\n" + "\n".join(f"- {s}: {t}" for s, t in reddit_posts) + "\n\n" + reddit_body)
print(open(f"{base}/captions_preview.md").read())
