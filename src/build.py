"""Build undercurrent.ink into docs/ (GitHub Pages serves docs/ on main).
Reads posters.json, writes the homepage and one page per live poster, and makes the poster images.
Usage (Terminal, from the repo folder):  python3 src/build.py"""
import json, html, os, pathlib
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
data = json.loads((ROOT / "posters.json").read_text())
themes = {t["id"]: t for t in data["themes"]}
SITE = data["site"]
FONT = "<link rel='preconnect' href='https://fonts.googleapis.com'><link href='https://fonts.googleapis.com/css2?family=DM+Mono&display=swap' rel='stylesheet'>"
HEAD = ("<meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<link rel='icon' href='{r}assets/favicon.svg' type='image/svg+xml'><link rel='apple-touch-icon' href='{r}assets/favicon-180.png'>")
e = html.escape

def luminance(hexs):
    """Relative luminance of a #RRGGBB colour (WCAG), to pick ink or paper logo."""
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def images(p):
    """Poster images: page WebP, river thumbnail, free download, and the link-preview card."""
    out = DOCS / "posters" / p["slug"]; out.mkdir(parents=True, exist_ok=True)
    im = Image.open(ROOT / p["image"]).convert("RGB")
    full = im.resize((1500, round(im.height * 1500 / im.width)), Image.LANCZOS)
    full.save(out / "poster.webp", quality=86, method=6)
    w, h = 360, 480                                   # 3:4 card, centre crop
    r = max(w / im.width, h / im.height); t = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, u = (t.width - w) // 2, (t.height - h) // 2
    t.crop((l, u, l + w, u + h)).save(out / "thumb.webp", quality=82, method=6)
    # free download for personal use under the poster licence: 3000 x 4000 JPEG
    im.resize((3000, 4000), Image.LANCZOS).save(out / download_name(p), quality=90, optimize=True, progressive=True)
    # link preview (1200 x 630): the poster on its page colour, with the logo beside it
    bg = p["page"]["bg"]; card = Image.new("RGB", (1200, 630), bg)
    ph = 560; pw = round(ph * im.width / im.height)
    shadow = Image.new("RGBA", (pw + 40, ph + 40), (0, 0, 0, 0))
    from PIL import ImageDraw, ImageFilter
    ImageDraw.Draw(shadow).rectangle((20, 26, pw + 20, ph + 26), fill=(0, 0, 0, 60))
    card.paste(shadow.filter(ImageFilter.GaussianBlur(12)), (70, 15), shadow.filter(ImageFilter.GaussianBlur(12)))
    card.paste(im.resize((pw, ph), Image.LANCZOS), (90, 35))
    logo = Image.open(DOCS / "assets" / ("logo_ink.png" if luminance(bg) > 0.4 else "logo_paper.png"))
    logo = logo.crop(logo.getbbox()); lw = 560; logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    x0 = 90 + pw + (1200 - 90 - pw - lw) // 2
    card.paste(logo, (x0, (630 - logo.height) // 2), logo)
    card.save(out / "share.jpg", quality=88)

def download_name(p):
    return f"{p['slug']}_no-{p['number']}_undercurrent-ink.jpg"

def og(title, desc, url, image):
    """Link-preview tags for social sites and messaging apps."""
    return (f"<meta property='og:type' content='website'><meta property='og:site_name' content='undercurrent.ink'>"
            f"<meta property='og:title' content='{e(title)}'><meta property='og:description' content='{e(desc)}'>"
            f"<meta property='og:url' content='{url}'><meta property='og:image' content='{image}'>"
            f"<meta property='og:image:width' content='1200'><meta property='og:image:height' content='630'>"
            f"<meta name='twitter:card' content='summary_large_image'><link rel='canonical' href='{url}'>")

def poster_page(p):
    th, pg = themes[p["theme"]], p["page"]
    how = "".join(f"<p>{e(x)}</p>" for x in p["how_to_read"])
    url = SITE["url"] + "posters/" + p["slug"] + "/"
    dl = DOCS / "posters" / p["slug"] / download_name(p)
    mb = f"{dl.stat().st_size / 1e6:.1f} MB" if dl.exists() else ""
    prints = (f"<p><a class='btn' href='{e(p['prints'])}'>Order a print</a></p>" if p.get("prints")
              else "<p class='sm'>Prints are not available yet.</p>")
    return f"""<!doctype html><html lang='en-CA'><head>{HEAD.format(r='../../')}
<title>{e(p['title'])} · undercurrent.ink</title><meta name='description' content='{e(p['subtitle'])}'>
{og(p['title'] + ' · No. ' + str(p['number']), p['subtitle'] + '. Data art by Emma Branch.', url, url + 'share.jpg')}
<link rel='preconnect' href='https://fonts.googleapis.com'><link href='https://fonts.googleapis.com/css2?{pg['fonts']}&family=DM+Mono&display=swap' rel='stylesheet'>
<link rel='stylesheet' href='../../css/poster.css'>
<style>:root{{--bg:{pg['bg']};--ink:{pg['ink']};--accent:{pg['accent']};--display:'{pg['display']}';--body:'{pg['body']}'}}</style></head>
<body><header><a class='back' href='../../'>&larr; back to the river</a></header>
<main>
 <a class='poster' href='poster.webp' aria-label='Open the full-size poster'><img src='poster.webp' alt='{e(p['title'])}: {e(p['subtitle'])}'></a>
 <article>
  <h1>{e(p['title'])}</h1><p class='sub'>{e(p['subtitle'])}</p>
  <p class='no'><b>No. {p['number']}</b> {e(p['number_note'])}</p>
  <h2>How to read it</h2>{how}
  <h2>Data</h2><p class='credit'>{e(p['credit'])}</p><p class='credit'>Data as of: {e(p['data_as_of'])}.</p>
  <h2>Take it home</h2>
  <p><a class='btn' href='{download_name(p)}' download>Download the poster</a> <span class='sm'>JPEG, 3000 &times; 4000 px, {mb}</span></p>
  <p class='sm'>Free to share and adapt with credit (Emma Branch, undercurrent.ink), but not for commercial use: <a href='{SITE['licence_url']}'>{SITE['licence']}</a>. The data keeps its own licence, above.</p>
  {prints}
  <p class='by'>Emma Branch</p>
 </article>
</main>
<footer><a href='../../'><img src='../../assets/logo_horizontal.svg' alt='undercurrent.ink'></a></footer>
</body></html>"""

def poster_colour(p):
    """Dominant saturated colour of a live poster (for sorting the list by colour)."""
    import colorsys
    im = Image.open(ROOT / p["image"]).convert("RGB").resize((300, 425), Image.NEAREST)
    best, score = (128, 128, 128), -1
    for c in im.getcolors(300 * 425):
        n, (r, g, b) = c
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if s < .35 or not .18 < l < .78: continue        # skip paper, ink, and greys
        sc = n * s ** 3
        if sc > score: best, score = (r, g, b), sc
    h = colorsys.rgb_to_hls(*(x / 255 for x in best))[0]
    return "#%02X%02X%02X" % best, round(h * 360)

def ink_hue(hexs):
    import colorsys
    r, g, b = (int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return round(colorsys.rgb_to_hls(r, g, b)[0] * 360)

def homepage():
    plist = []
    for p in data["posters"]:
        q = {k: p.get(k) for k in ("slug", "number", "status", "theme", "topic", "title", "keywords", "date")}
        if p["status"] == "live": q["bg"] = p["page"]["bg"]
        if p["status"] == "live": q["colour"], q["hue"] = poster_colour(p)
        else: q["colour"] = themes[p["theme"]]["inks"][0]; q["hue"] = ink_hue(q["colour"])
        plist.append(q)
    payload = json.dumps({"themes": data["themes"], "posters": plist})
    glyphs = (DOCS / "assets" / "glyphs.json").read_text()
    noscript = "".join(f"<li><a href='posters/{p['slug']}/'>{e(p['title'])}</a></li>" for p in data["posters"] if p["status"] == "live")
    return f"""<!doctype html><html lang='en-CA'><head>{HEAD.format(r='')}
<title>undercurrent.ink · data art posters by Emma Branch</title>
<meta name='description' content='Data art posters by Emma Branch, made from real open data. Explore the river to find them.'>
{og('undercurrent.ink', 'Data art posters by Emma Branch, made from real open data. Explore the river to find them.', SITE['url'], SITE['url'] + 'assets/share.jpg')}
{FONT}<link rel='stylesheet' href='css/site.css'></head>
<body><div id='stage'><canvas id='river' aria-label='A river of coloured strands. Each colour is a theme; posters are knots in the strands.'></canvas><canvas id='knots' aria-hidden='true'></canvas><div id='portal' hidden></div>
<div class='masthead'><h1><img src='assets/logo_horizontal.svg' alt='undercurrent.ink'></h1><p>data art posters by Emma Branch</p></div>
<nav class='ui top'><div id='crumbs'></div>
 <div class='tools'><div id='search'><input type='search' placeholder='search: title, topic, number' aria-label='Search posters'><ul></ul></div>
 <button id='sbtn' aria-label='Search'>&#9906;</button><button id='abtn'>about</button><button id='lbtn'>all posters</button></div></nav>
<div id='preview' hidden></div>
<div class='ui bottom'><span class='hint'>scroll or pinch to zoom · drag to wander · click a colour to dive in</span>
 <span class='zoom'><button id='zout' aria-label='Zoom out'>&minus;</button><button id='zin' aria-label='Zoom in'>+</button></span>
 <a href='https://www.instagram.com/undercurrent.ink/'>@undercurrent.ink</a></div>
<section id='about' class='ui panel' hidden><header><b>about</b><button class='close' aria-label='Close'>&times;</button></header>
<div class='body'><p>Data art posters by Emma Branch, each made from real open data.</p>
<p>The river is the collection. Every colour is a theme:</p><ul class='key'></ul>
<p>Zoom into a colour and it splits into smaller streams, one for each topic. Zoom in again and you will find knots tied in the strands. Each knot is a poster: glowing knots are finished, and hollow ones are on the way.</p>
<p>The river grows as new posters are added. Every poster page explains how to read it and credits its data.</p>
<p class='sm'>Drag to wander, scroll or pinch to zoom, and press Esc to back out. Or skip the river and open the list of all posters.</p></div></section>
<section id='list' class='ui panel' hidden><header><b>all posters</b><span class='sorts'>sort by
 <button data-sort='newest'>newest</button><button data-sort='az'>a to z</button><button data-sort='topic'>topic</button><button data-sort='colour'>colour</button></span>
 <button class='close' aria-label='Close'>&times;</button></header><ol></ol></section>
</div>
<noscript><ul>{noscript}</ul></noscript>
<script>window.UC_DATA = {payload}; window.UC_GLYPHS = {glyphs};</script>
<script src='js/write.js'></script><script src='js/river.js'></script></body></html>"""

def not_found():
    """GitHub Pages serves docs/404.html for any missing page: Em's house-front door, with a little of the river leaking out."""
    door = (DOCS / "assets" / "door_404.svg").read_text()
    return f"""<!doctype html><html lang='en-CA'><head>{HEAD.format(r='/')}
<title>wrong door · undercurrent.ink</title><meta name='robots' content='noindex'>{FONT}<link rel='stylesheet' href='/css/site.css'></head>
<body class='nf'><main><div class='door'>{door}</div><h1 id='nfh' aria-label='wrong door'></h1>
<p>This page doesn't exist, or it hasn't been drawn yet.</p><p><a href='/'>back to the river</a></p></main>
<script src='/js/write.js'></script><script>fetch('/assets/glyphs.json').then(r => r.json()).then(G => {{ document.getElementById('nfh').innerHTML = ucWrite(G, 'wrong door', {{ size: Math.min(42, innerWidth / 13), seed: 7 }}); }});</script></body></html>"""

for p in data["posters"]:
    if p["status"] == "live":
        images(p)
        (DOCS / "posters" / p["slug"] / "index.html").write_text(poster_page(p))
(DOCS / "index.html").write_text(homepage())
(DOCS / "404.html").write_text(not_found())
(DOCS / ".nojekyll").write_text("")
print("built", sum(p["status"] == "live" for p in data["posters"]), "live posters")
