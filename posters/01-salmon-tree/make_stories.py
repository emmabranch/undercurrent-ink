"""Instagram story frames (1080 x 1920) for undercurrent.ink No. 52, The salmon tree.
Each carousel slide sits in the middle with a kicker above and a short caption below.
Text stays inside Instagram's safe zone (about 250 px clear at top and bottom)."""
from PIL import Image, ImageDraw, ImageFont
SRC = "/mnt/project-files/undercurrent/social/52 The salmon tree/instagram/"
F = "/tmp/salmon/fonts/"
RED, INK, BLUE = (193, 0, 45), (28, 24, 20), (42, 53, 144)
W, H = 1080, 1920

# paper with grain: tile the empty top strip of the existing story
strip = Image.open(SRC + "story_1080x1920.png").convert("RGB").crop((0, 0, W, 220))
def paper():
    im = Image.new("RGB", (W, H)); y = 0; flip = False
    while y < H:
        im.paste(strip.transpose(Image.FLIP_TOP_BOTTOM) if flip else strip, (0, y)); y += 220; flip = not flip
    return im

def font(name, size): return ImageFont.truetype(F + name, size)
def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def frame(slide, kicker, caption, out, n):
    im = paper(); d = ImageDraw.Draw(im)
    s = Image.open(SRC + slide).convert("RGB"); sc = 0.82
    s = s.resize((int(1080 * sc), int(1440 * sc)), Image.LANCZOS)
    top = 320; im.paste(s, ((W - s.width) // 2, top))
    d.rectangle([(W - s.width) // 2 - 1, top - 1, (W + s.width) // 2, top + s.height], outline=(200, 190, 172), width=2)
    d.text((W // 2, 200), f"NO. 52 · THE SALMON TREE · {n}/6", font=font("DMMono-Regular.ttf", 26), fill=BLUE, anchor="mm")
    d.text((W // 2, 268), kicker, font=font("Cinzel.ttf", 58), fill=RED, anchor="mm")
    f = font("Cormorant.ttf", 44); y = top + s.height + 36
    for line in wrap(d, caption, f, 940):
        d.text((W // 2, y), line, font=f, fill=INK, anchor="mt"); y += 52
    assert y < H - 200, (out, y)
    im.save(out)

caps = [
 ("slide-1_poster.png", "THE SALMON TREE", "Each fish is one Fraser salmon Conservation Unit. 28\u00a0of\u00a052 show a statistically significant decline since 1995."),
 ("slide-2_how-to-read.png", "HOW TO READ IT", "Shape is the species. Length is the typical number of spawners counted a year. Colour is the trend since 1995."),
 ("slide-3_lower-fraser.png", "NEAR THE MOUTH", "The biggest fish is Lower Fraser chum: about 706,700 spawners counted a year, declining about 3% a year."),
 ("slide-4_thompson.png", "THE THOMPSON", "17 Conservation Units: 10 declining, 5 with no clear trend, and 2 increasing (both coho)."),
 ("slide-5_harrison.png", "THE HARRISON", "(2)\u00a0Harrison River sockeye are up about 8% a year. (3)\u00a0Their downstream-migrating neighbours are down about 17% a year, the steepest decline on the tree."),
]
for i, (sl, k, c) in enumerate(caps, 1):
    frame(sl, k, c, f"story-{i}_{sl.split('_',1)[1]}", i)

# end card: poster thumbnail, call to action, logo, room for a link sticker
im = paper(); d = ImageDraw.Draw(im)
d.text((W // 2, 200), "NO. 52 · THE SALMON TREE · 6/6", font=font("DMMono-Regular.ttf", 26), fill=BLUE, anchor="mm")
d.text((W // 2, 280), "SEE THE WHOLE TREE", font=font("Cinzel.ttf", 58), fill=RED, anchor="mm")
s = Image.open(SRC + "slide-1_poster.png").convert("RGB").resize((648, 864), Image.LANCZOS)
im.paste(s, ((W - 648) // 2, 350)); d.rectangle([(W - 648) // 2 - 1, 349, (W + 648) // 2, 350 + 864], outline=(200, 190, 172), width=2)
d.text((W // 2, 1262), "Full poster, data, and how it was made", font=font("Cormorant-Italic.ttf", 44), fill=INK, anchor="mm")
logo = Image.open("logo.png"); logo = logo.crop(logo.getbbox()); logo = logo.resize((480, int(480 * logo.height / logo.width)), Image.LANCZOS)
im.paste(logo, ((W - 480) // 2, 1320), logo)
# space left clear below the logo for an Instagram link sticker
im.save("story-6_end-card.png")
