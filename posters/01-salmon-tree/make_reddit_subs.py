"""Reddit titles and post text, one per subreddit, for undercurrent.ink No. 52, The salmon tree. Numbers come from the data."""
import csv
from collections import Counter
from docx import Document
from docx.shared import Pt
cus = {int(float(r["cuid"])): r for r in csv.DictReader(open("/tmp/salmon/fraser_cus.csv"))}
roots = [(int(r["year"]), int(r["streams_counted"])) for r in csv.DictReader(open("/tmp/salmon/fraser_roots.csv"))]
n = len(cus); cls = Counter(r["trend_class"] for r in cus.values())
dec, inc, none = cls["Declining"], cls["Increasing"], cls["No clear trend"]
first, last = roots[0], roots[-1]; peak = max(roots, key=lambda t: t[1])
sp = Counter(r["species"] for r in cus.values())
def pc(c): return abs(round(float(cus[c]["pct_change"])))
def ci(c): a, b = sorted([abs(round(float(cus[c]["pct_low"]))), abs(round(float(cus[c]["pct_high"])))]); return f"95% CI {a} to {b}"
def med(c): return f"{round(float(cus[c]['med_spawners_1995_2024']), -2):,.0f}"
TH = [317, 707, 313, 314, 708, 740, 315, 316, 738, 739, 333, 760, 761, 318, 319, 709, 752]
th = Counter(cus[i]["trend_class"] for i in TH)

READ = (f"How to read it: each fish is one salmon Conservation Unit (a group that spawns in its own place and time). "
        f"Shape = species, length = median spawners counted a year (log scale), colour = 1995 to 2024 trend "
        f"(declining, no clear trend, or increasing). The roots are the number of Fraser streams counted each year.")
RESULT = f"{dec} of {n} Conservation Units show a statistically significant decline, {inc} an increase, and {none} no clear trend."
CAVEAT = ("Caveat: counts cover surveyed streams only, and survey effort changed over time "
          f"({first[1]} streams counted in {first[0]}, {peak[1]} in {peak[0]}, {last[1]} in {last[0]}), "
          "so these are trends in counted spawners, not total abundance.")
SOURCE = ("Data: Pacific Salmon Foundation, cleaned spawner survey data v4 (Carturan and Peacock 2026), CC BY 4.0, "
          "derived from Fisheries and Oceans Canada NuSEDS. Trends from mixed-effects log-linear models, adjusted for multiple comparisons.")
TOOLS = "Tools: Python, hand-built SVG, rendered with headless Chrome. An automated check keeps every fish clear of lines and labels."
SIGN = "Made by Emma Branch. Poster licence CC BY-NC 4.0 (share with credit, not for sale). More at undercurrent.ink"

posts = [
 ("r/dataisbeautiful", "[OC] tag required; OP must add a comment with source and tools; [OC] posts only on certain days? (verify)",
  f"[OC] The salmon tree: spawner trends in {n} Fraser River salmon Conservation Units, 1995 to 2024",
  [READ, RESULT, CAVEAT, SOURCE, TOOLS, SIGN]),
 ("r/dataart", "(verify rules)",
  "The salmon tree: the Fraser River drawn as a tree, with one fish for each salmon population",
  ["Each fish is a real salmon Conservation Unit, sized by how many spawners are counted in a typical year and coloured by its 1995 to 2024 trend. The roots show how many streams were surveyed each year.",
   "I wanted something that reads like a vintage natural history plate but where every mark is data. " + RESULT, SOURCE, SIGN]),
 ("r/infographics", "(verify rules)",
  f"The salmon tree: {dec} of {n} Fraser River salmon populations show a significant decline since 1995",
  [READ, RESULT, CAVEAT, SOURCE, SIGN]),
 ("r/fishingbc", "Check whether the sub allows non-fishing-report posts and whether OC/self-promo is OK (verify)",
  "Made a poster of every Fraser salmon population and how its spawner counts have changed since 1995",
  [f"One fish per Conservation Unit ({sp['Sockeye']} sockeye, {sp['Chinook']} chinook, {sp['Coho']} coho, {sp['Chum']} chum), on a schematic tree of the Fraser's tributaries.",
   f"A few that stood out: Harrison River sockeye are up about {pc(745)}% a year ({ci(745)}). Lower Fraser chum are the biggest run on the tree (median about {med(701)} counted a year) but are down about {pc(701)}% a year ({ci(701)}). On the Thompson, {th['Declining']} of {len(TH)} units are declining, and the {th['Increasing']} increasing ones are both coho.",
   CAVEAT, SOURCE, SIGN]),
 ("r/ecology", "Science-focused; keep the methods up front (verify rules)",
  f"Spawner trends in {n} Fraser River salmon Conservation Units, 1995 to 2024, drawn as a river tree",
  [f"Trends are from mixed-effects log-linear models fitted to NuSEDS spawner counts for each Conservation Unit (1995 to 2024), with p-values adjusted for multiple comparisons. {RESULT}",
   "Length encodes median counted spawners per year on a log scale; colour encodes trend class. " + CAVEAT,
   "Happy to hear from anyone who works with NuSEDS about better ways to handle the change in survey effort.", SOURCE, SIGN]),
 ("r/conservation", "(verify rules)",
  f"{dec} of {n} Fraser River salmon Conservation Units show a significant decline in spawner counts since 1995",
  [READ, RESULT, f"The steepest decline is Harrison downstream-migrating late sockeye, down about {pc(713)}% a year ({ci(713)}). Harrison River sockeye are one of the few bright spots, up about {pc(745)}% a year ({ci(745)}).", CAVEAT, SOURCE, SIGN]),
 ("r/britishcolumbia", "Check flair and self-promotion rules (verify)",
  f"I drew the Fraser River as a salmon tree: {dec} of {n} salmon populations show a significant decline since 1995",
  ["Each fish is one salmon Conservation Unit in the Fraser system, from the Lower Fraser up to the Nechako and Bowron. " + READ.split(": ", 1)[1], RESULT, CAVEAT, SOURCE, SIGN]),
 ("r/vancouver", "Local relevance needed; check self-promotion rules (verify)",
  "The salmon of the river that runs past Vancouver: every Fraser salmon population and its trend since 1995",
  [f"The Fraser meets the sea right here. This poster draws it as a tree, with one fish per salmon Conservation Unit. The biggest fish on the tree is Lower Fraser chum, with a median of about {med(701)} spawners counted a year, but it is down about {pc(701)}% a year ({ci(701)}).", RESULT, CAVEAT, SOURCE, SIGN]),
 ("r/PacificNorthwest (suggested)", "Large regional sub; check whether OC art is welcome (verify)",
  f"The salmon tree: {n} Fraser River salmon populations and how their spawner counts have changed since 1995",
  [READ, RESULT, CAVEAT, SOURCE, SIGN]),
 ("r/fisheries (suggested)", "Small professional sub; methods questions likely (verify it is active)",
  f"Visualizing NuSEDS spawner trends for {n} Fraser Conservation Units (1995 to 2024) as a river tree",
  [f"Trends from mixed-effects log-linear models per CU, multiple-comparison adjusted. {RESULT} Length = median counted spawners (log). Roots = streams with a count each year.", CAVEAT, "Feedback on the encoding very welcome.", SOURCE, SIGN]),
]
tips = ["Space the posts out: one or two subs a day, starting with r/dataisbeautiful. Reddit can flag the same image posted to many subs at once as spam.",
        "Post as an image (52_salmon-tree_reddit.png) with the caption as the post text. If a sub requires a source comment (r/dataisbeautiful), add it as a comment too.",
        "Don't link undercurrent.ink in the title. Keep it in the text or comment, and only where self-promotion is allowed."]
d = Document(); d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(11)
d.add_heading("Reddit posts: No. 52 The salmon tree", 1)
d.add_heading("Before posting", 2)
for t in tips: d.add_paragraph(t, style="List Bullet")
md = ["# Reddit posts: No. 52 The salmon tree", "", *[f"- {t}" for t in tips], ""]
for sub, note, title, body in posts:
    d.add_heading(sub, 2); d.add_paragraph(f"Rules: {note}").italic = True
    p = d.add_paragraph(); r = p.add_run("Title: "); r.bold = True; p.add_run(title)
    for b in body: d.add_paragraph(b)
    md += [f"## {sub}", f"_Rules: {note}_", f"**Title:** {title}", "", *[b + "\n" for b in body]]
base = "/mnt/project-files/undercurrent/social/52 The salmon tree/reddit/"
d.save(base + "reddit_posts_by_subreddit.docx"); open(base + "reddit_posts_by_subreddit.md", "w").write("\n".join(md))
print("\n".join(md))
